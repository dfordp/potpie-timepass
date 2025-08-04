from fastapi import FastAPI, HTTPException
from celery.result import AsyncResult
from app.models import AnalyzePRRequest, AnalyzeResponse, StatusResponse, PRAnalysisResult
from app.tasks import analyze_pr_task
from app.celery_app import celery_app

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Auto Code Reviewer is running 🚀"}

@app.post("/analyze-pr", response_model=AnalyzeResponse)
def analyze_pr(payload: AnalyzePRRequest):
    task = analyze_pr_task.delay(str(payload.repo_url), payload.pr_number, payload.github_token)
    return AnalyzeResponse(task_id=task.id)


@app.get("/status/{task_id}", response_model=StatusResponse)
def get_status(task_id: str):
    result = AsyncResult(task_id, app=celery_app)
    return StatusResponse(status=result.status)


@app.get("/results/{task_id}", response_model=PRAnalysisResult)
def get_result(task_id: str):
    result = AsyncResult(task_id, app=celery_app)

    if result.state == "PENDING":
        raise HTTPException(status_code=404, detail="Task not found")

    if result.state != "SUCCESS":
        return PRAnalysisResult(task_id=task_id, status=result.state, results=None)

    return PRAnalysisResult(task_id=task_id, status=result.state, results=result.result)