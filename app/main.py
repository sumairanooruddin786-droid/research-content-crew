import json
import logging
import os
import threading
from pathlib import Path

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from pydantic import BaseModel, Field

from .crew import STEPS, stream_run

logging.basicConfig(level=logging.INFO)
app = FastAPI(title="Research and Content Creation Crew")
WEB = Path(__file__).resolve().parent.parent / "frontend"
busy = threading.Lock()  # one crew run at a time protects the Groq rate limit


class Topic(BaseModel):
    topic: str = Field(min_length=3, max_length=200)


@app.exception_handler(RequestValidationError)
def invalid(request, exc):
    return JSONResponse({"error": "Enter a topic between 3 and 200 characters."}, status_code=422)


@app.get("/")
def home():
    return FileResponse(WEB / "index.html")


@app.get("/api/steps")
def steps():
    return [{"id": k, "label": v} for k, v in STEPS]


@app.get("/{name}.{ext}")
def asset(name: str, ext: str):
    path = WEB / f"{name}.{ext}"
    if ext not in ("css", "js") or not path.is_file():
        return JSONResponse({"error": "Not found"}, status_code=404)
    return FileResponse(path)


@app.post("/api/run")
def run(data: Topic):
    topic = " ".join(data.topic.split())
    if not os.getenv("GROQ_API_KEY"):
        return JSONResponse({"error": "GROQ_API_KEY is missing. Add it to the .env file."},
                            status_code=500)
    if not busy.acquire(blocking=False):
        return JSONResponse({"error": "A crew is already working. Please wait."}, status_code=429)

    def events():
        try:
            for event in stream_run(topic):
                yield json.dumps(event) + "\n"
        finally:
            busy.release()

    return StreamingResponse(events(), media_type="application/x-ndjson")
