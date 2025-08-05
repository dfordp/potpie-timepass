# app/github_utils.py

import requests
import base64
from urllib.parse import urlparse

def extract_owner_repo(repo_url: str) -> tuple[str, str]:
    """
    Extract the owner and repository name from a GitHub URL.
    Example: https://github.com/user/repo.git → ("user", "repo")
    """
    path = urlparse(repo_url).path.strip("/")
    if path.endswith(".git"):
        path = path[:-4]
    owner, repo = path.split("/")[-2:]
    return owner, repo


def get_changed_files(repo_url: str, pr_number: int, github_token: str = None) -> list[str]:
    """
    Get the list of changed file paths in a pull request.
    """
    owner, repo = extract_owner_repo(repo_url)
    url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}/files"
    headers = {"Authorization": f"token {github_token}"} if github_token else {}

    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return [file_info["filename"] for file_info in response.json()]


def get_file_content(repo_url: str, file_path: str, pr_number: int, github_token: str = None) -> str:
    """
    Get the base64-decoded content of a file from the head of a pull request.
    """
    owner, repo = extract_owner_repo(repo_url)
    headers = {"Authorization": f"token {github_token}"} if github_token else {}

    # Fetch the PR to get the head SHA
    pr_url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}"
    pr_response = requests.get(pr_url, headers=headers)
    pr_response.raise_for_status()
    head_sha = pr_response.json()["head"]["sha"]

    # Get the file contents from the head of the PR
    raw_url = f"https://api.github.com/repos/{owner}/{repo}/contents/{file_path}?ref={head_sha}"
    content_response = requests.get(raw_url, headers=headers)
    content_response.raise_for_status()

    content_data = content_response.json()
    return base64.b64decode(content_data["content"]).decode("utf-8")

