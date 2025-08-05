from app.github_utils import get_changed_files, get_file_content
from app.agents.gemini_agent import analyze_code_file
from app.celery_app import celery_app
import logging

logger = logging.getLogger(__name__)

@celery_app.task
def analyze_pr_task(repo_url: str, pr_number: int, github_token: str):
    logger.warning(f"[TASK STARTED] 🔍 Analyzing PR {repo_url} #{pr_number}")
    
    try:
        changed_files = get_changed_files(repo_url, pr_number, github_token)
        logger.warning(f"Found {len(changed_files)} changed file(s): {changed_files}")
        
        issues = []

        for file in changed_files:
            try:
                content = get_file_content(repo_url, file, pr_number, github_token)
                logger.warning(f"[FILE CONTENT] {file[:20]}: {content[:100]}...")
            except Exception as e:
                logger.warning(f"Skipping {file}: {e}")
                continue

            # 🔍 Analyze with Gemini
            file_issues = analyze_code_file(file, content)

            for issue in file_issues:
                issues.append({
                    "file": file,
                    **issue
                })

        logger.warning(f"[TASK DONE] Issues found: {issues}")
        return {
            "summary": "Code review completed by Gemini AI.",
            "issues": issues
        }

    except Exception as e:
        logger.error(f"[TASK ERROR] Failed to analyze PR: {e}")
        raise
