from pydantic import BaseModel, HttpUrl
from typing import Optional

class AnalyzePRRequest(BaseModel):
    repo_url: HttpUrl
    pr_number: int
    github_token: Optional[str] = None

class AnalyzeResponse(BaseModel):
    task_id: str

class StatusResponse(BaseModel):
    status: str

class PRAnalysisResult(BaseModel):
    task_id: str
    status: str
    results: Optional[dict]
