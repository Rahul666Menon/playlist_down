from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.responses import FileResponse
import uuid
import os
from models import PlaylistRequest, JobResponse, JobStatus
from downloader import process_playlist

app = FastAPI()

jobs = {}


@app.post("/download", response_model=JobResponse)
async def start_download(request: PlaylistRequest, background_tasks: BackgroundTasks):
    task_id = str(uuid.uuid4())
    jobs[task_id] = {
        "task_id": task_id,
        "status": "queued",
        "progress": 0,
        "total": 0,
        "current_song": None,
        "zip_path": None,
        "error": None
    }

    background_tasks.add_task(process_playlist, task_id, request.url, jobs)
    return JobResponse(task_id=task_id)


@app.get("/status/{task_id}", response_model=JobStatus)
async def get_status(task_id: str):
    if task_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")

    job = jobs[task_id]
    download_link = None
    if job["status"] == "completed":
        download_link = f"http://127.0.0.1:8000/file/{task_id}"

    return JobStatus(
        task_id=task_id,
        status=job["status"],
        progress=job["progress"],
        total=job["total"],
        current_song=job["current_song"],
        download_url=download_link,
        error = job.get("error")
    )


@app.get("/file/{task_id}")
async def get_file(task_id: str):
    if task_id not in jobs or jobs[task_id]["status"] != "completed":
        raise HTTPException(status_code=404, detail="File not ready")

    return FileResponse(
        path=jobs[task_id]["zip_path"],
        filename="playlist.zip",
        media_type="application/zip"
    )