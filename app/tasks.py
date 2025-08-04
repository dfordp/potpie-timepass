from time import sleep
from app.celery_app import celery_app
from app.github_utils import get_changed_files, get_file_content

@celery_app.task(bind=True)
def analyze_pr_task(self, repo_url: str, pr_number: int, github_token: str = None):
    self.update_state(state="PROCESSING")

    try:
        # 1. Get list of changed files
        changed_files = get_changed_files(repo_url, pr_number, github_token)

        # 2. Fetch content for each file
        files_results = []
        for file in changed_files:
            content = get_file_content(repo_url, file, pr_number, github_token)

            # TODO: Replace this with AI agent call
            issues = [
                {
                    "type": "style",
                    "line": 10,
                    "description": "Line too long",
                    "suggestion": "Break into multiple lines"
                }
            ] if "def" in content else []  # Dummy condition

            files_results.append({
                "name": file,
                "issues": issues
            })

        # 3. Prepare and return result
        return {
            "task_id": self.request.id,
            "status": "completed",
            "results": {
                "files": files_results,
                "summary": {
                    "total_files": len(files_results),
                    "total_issues": sum(len(f["issues"]) for f in files_results),
                    "critical_issues": 0  # Placeholder
                }
            }
        }

    except Exception as e:
        self.update_state(state="FAILURE", meta={"exc": str(e)})
        raise
