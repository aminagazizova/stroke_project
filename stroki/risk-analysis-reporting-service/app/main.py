import os
import threading

from fastapi import FastAPI

from app.kafka.consumer import consumer
from app.services.analysis_service import run_analysis

from app.database import analysis_tasks_collection
from pymongo import MongoClient

app = FastAPI(title="Risk Analysis & Reporting Service")

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
mongo_client = MongoClient(MONGO_URL)
db = mongo_client["stroki"]
analysis_tasks_collection = db["analysis_tasks"]


@app.get("/health")
def health():
    return {"status": "ok", "service": "risk-analysis-reporting-service"}


@app.get("/api/analyses")
def get_analyses():
    items = []
    for item in analysis_tasks_collection.find():
        items.append({
            "analysisTaskId": item["analysis_task_id"],
            "status": item.get("status", "UNKNOWN"),
            "riskScore": 0,
            "createdAt": item.get("created_at")
        })
    return {"items": items}


@app.get("/api/analyses/{analysis_task_id}/status")
def get_status(analysis_task_id: str):
    item = analysis_tasks_collection.find_one({"analysis_task_id": analysis_task_id})
    if not item:
        return {"analysisTaskId": analysis_task_id, "status": "NOT_FOUND"}

    return {
        "analysisTaskId": analysis_task_id,
        "status": item.get("status", "PROCESSING")
    }


@app.get("/api/analyses/{analysis_task_id}/result")
def get_result(analysis_task_id: str):

    item = analysis_results_collection.find_one(
        {"analysis_task_id": analysis_task_id}
    )

    if not item:
        return {"detail": "Analysis not completed yet"}

    return item


@app.get("/api/reports/{analysis_task_id}")
def get_report(analysis_task_id: str):
    return {
        "reportId": f"report-{analysis_task_id}",
        "status": "READY",
        "downloadUrl": f"/files/reports/{analysis_task_id}.json"
    }

@app.on_event("startup")
def start_kafka_listener():

    def listen():

        for message in consumer:
            run_analysis(message.value)

    thread = threading.Thread(target=listen)

    thread.start()