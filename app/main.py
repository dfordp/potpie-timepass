import os
import logging
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from celery.result import AsyncResult
from fastapi.responses import JSONResponse


from app.models import AnalyzePRRequest, AnalyzeResponse, StatusResponse, PRAnalysisResult
from app.tasks import analyze_pr_task
from app.celery_app import celery_app

# Setup logger
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# Load the .env file
load_dotenv()
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

app = FastAPI()


@app.get("/")
def root():
    return {"message": "Auto Code Reviewer is running 🚀"}


@app.post("/analyze-pr", response_model=AnalyzeResponse)
def analyze_pr(payload: AnalyzePRRequest):
    logger.info(f"Received PR: {payload.repo_url} #{payload.pr_number}")
    token = payload.github_token or GITHUB_TOKEN
    task = analyze_pr_task.delay(str(payload.repo_url), payload.pr_number, token)
    logger.info(f"Task {task.id} dispatched to Celery")
    return AnalyzeResponse(task_id=task.id)


@app.get("/status/{task_id}", response_model=StatusResponse)
def get_status(task_id: str):
    result = AsyncResult(task_id, app=celery_app)
    return StatusResponse(status=result.status)


@app.get("/results/{task_id}", response_model=PRAnalysisResult)
def get_result(task_id: str):
    task_id = task_id.strip()
    result = AsyncResult(task_id, app=celery_app)

    if result.state == "PENDING":
        return JSONResponse(
            status_code=202,  # 202 Accepted: request is valid, still processing
            content=PRAnalysisResult(task_id=task_id, status=result.state, results=None).dict()
        )

    if result.state != "SUCCESS":
        return PRAnalysisResult(task_id=task_id, status=result.state, results=None)

    return PRAnalysisResult(task_id=task_id, status=result.state, results=result.result)