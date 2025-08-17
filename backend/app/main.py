
from fastapi import FastAPI, HTTPException, Request, UploadFile, File, Depends, Query
from .schemas import TaskIn, TaskOut, PredictIn, TrainOut
from .db import tasks_col, logs_col
from .model import train_model, predict as model_predict
from .validation import validate_training_df
from .monitoring import metrics_response, track_request
import pandas as pd
from bson import ObjectId
from time import time
from typing import List, Optional

app = FastAPI(title="Intelligent Task Assignment API")

def to_task_out(doc) -> TaskOut:
    return TaskOut(
        id=str(doc["_id"]),
        title=doc["title"],
        description=doc.get("description"),
        estimated_hours=doc["estimated_hours"],
        complexity=doc["complexity"],
        urgency=doc["urgency"],
        owner=doc.get("owner"),
        priority=doc.get("priority")
    )

@app.middleware("http")
async def add_metrics(request: Request, call_next):
    start = time()
    try:
        response = await call_next(request)
        return response
    finally:
        try:
            track_request(request.url.path, request.method, getattr(response, "status_code", 500), start)
        except Exception:
            pass

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/metrics")
def metrics():
    return metrics_response()

# ---- Tasks CRUD + iterative queries ----
@app.post("/tasks", response_model=TaskOut)
def create_task(payload: TaskIn):
    doc = payload.model_dump()
    res = tasks_col.insert_one(doc)
    doc["_id"] = res.inserted_id
    logs_col.insert_one({"event": "task_created"})
    return to_task_out(doc)

@app.get("/tasks/{task_id}", response_model=TaskOut)
def get_task(task_id: str):
    doc = tasks_col.find_one({"_id": ObjectId(task_id)})
    if not doc:
        raise HTTPException(404, "Task not found")
    return to_task_out(doc)

@app.get("/tasks/query", response_model=List[TaskOut])
def query_tasks(
    owner: Optional[str] = None,
    min_priority: Optional[int] = Query(None, ge=1, le=5),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100)
):
    q = {}
    if owner:
        q["owner"] = owner
    if min_priority is not None:
        q["priority"] = {"$gte": min_priority}
    cursor = tasks_col.find(q).skip((page-1)*page_size).limit(page_size)
    return [to_task_out(d) for d in cursor]

@app.delete("/tasks/{task_id}")
def delete_task(task_id: str):
    tasks_col.delete_one({"_id": ObjectId(task_id)})
    return {"status": "deleted"}

# ---- ML: train + predict ----
@app.post("/train", response_model=TrainOut)
async def train(file: UploadFile = File(...)):
    if not file.filename.endswith((".csv", ".parquet")):
        raise HTTPException(400, "Upload a CSV or Parquet file")

    if file.filename.endswith(".csv"):
        df = pd.read_csv(file.file)
    else:
        df = pd.read_parquet(file.file)

    df = validate_training_df(df)
    res = train_model(df)
    logs_col.insert_one({"event": "model_trained", "metrics": res["metrics"]})
    return {"status": "trained", "metrics": res["metrics"]}

@app.post("/predict")
def predict(payload: PredictIn):
    result = model_predict(payload.model_dump())
    logs_col.insert_one({"event": "predicted", "payload": payload.model_dump(), "result": result})
    # also optionally update/insert a task with prediction
    return result
