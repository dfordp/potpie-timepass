import asyncio
from app.github_utils import get_changed_files, get_file_content
from app.ai_agent import analyze_code_file
from app.celery_app import celery_app
import logging

logger = logging.getLogger(__name__)

@celery_app.task(bind=True)
def analyze_pr_task(self, repo_url: str, pr_number: int, github_token: str = None):
    """
    Celery task to analyze a GitHub pull request via Gemini AI.
    Fetches changed files, their content, and uses the AI agent wrapper.
    """
    logger.info(f"[TASK STARTED] Analyzing PR {repo_url} #{pr_number}")
    try:
        # 1. Get list of changed files
        changed_files = get_changed_files(repo_url, pr_number, github_token)
        logger.info(f"Found {len(changed_files)} changed file(s): {changed_files}")

        all_issues = []
        # 2. Process each file
        for filename in changed_files:
            try:
                content = get_file_content(repo_url, filename, pr_number, github_token)
                logger.debug(f"Loaded content for {filename}, length={len(content)} chars")
            except Exception as e:
                logger.warning(f"Skipping {filename} due to fetch error: {e}")
                continue

            # 3. Run AI analysis synchronously
            try:
                file_issues = asyncio.run(analyze_code_file(filename, content))
            except Exception as ai_exc:
                logger.error(f"AI analysis failed for {filename}: {ai_exc}")
                continue

            if not file_issues:
                logger.debug(f"No issues for {filename}")
                continue

            # 4. Attach filename and collect issues
            for issue in file_issues:
                issue_record = {"file": filename, **issue}
                all_issues.append(issue_record)

        logger.info(f"[TASK COMPLETED] Found total {len(all_issues)} issues")
        return {"summary": f"Analyzed {len(changed_files)} files, found {len(all_issues)} issues.",
                "issues": all_issues}

    except Exception as e:
        logger.error(f"[TASK ERROR] Failed to analyze PR: {e}")
        self.update_state(state="FAILURE", meta={"error": str(e)})
        raise
