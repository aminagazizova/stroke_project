# risk-analysis-reporting-service/app/main.py
import os
import threading
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from pymongo import MongoClient
from app.kafka.consumer import consumer
from app.services.analysis_service import run_analysis
from app.database import analysis_tasks_collection, analysis_results_collection

app = FastAPI(title="Risk Analysis & Reporting Service")

MONGO_URL = os.getenv("MONGO_URL", "mongodb://mongo:27017")
mongo_client = MongoClient(MONGO_URL)
db = mongo_client["stroki"]
analysis_tasks_collection = db["analysis_tasks"]
analysis_results_collection = db["analysis_results"]


class AnalysisResponse(BaseModel):
    analysisTaskId: str
    status: str
    riskScore: Optional[int] = 0
    createdAt: Optional[str] = None


@app.get("/health")
def health():
    return {"status": "ok", "service": "risk-analysis-reporting-service"}


@app.get("/api/analyses")
def get_analyses():
    items = []
    for item in analysis_tasks_collection.find().sort("created_at", -1):
        # Получаем результат для каждого анализа
        result = analysis_results_collection.find_one({"analysis_task_id": item["analysis_task_id"]})
        items.append({
            "analysisTaskId": item["analysis_task_id"],
            "status": item.get("status", "UNKNOWN"),
            "riskScore": result.get("riskScore", 0) if result else 0,
            "createdAt": item.get("created_at")
        })
    return {"items": items}


@app.get("/api/analyses/{analysis_task_id}/status")
def get_status(analysis_task_id: str):
    try:
        item = analysis_tasks_collection.find_one({"analysis_task_id": analysis_task_id})
        if not item:
            return {"analysisTaskId": analysis_task_id, "status": "NOT_FOUND"}

        result = analysis_results_collection.find_one({"analysis_task_id": analysis_task_id})

        return {
            "analysisTaskId": analysis_task_id,
            "status": item.get("status", "PROCESSING"),
            "riskScore": result.get("riskScore", 0) if result else 0
        }
    except Exception as e:
        print(f"Error in get_status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/analyses/{analysis_task_id}/result")
def get_result(analysis_task_id: str):
    try:
        item = analysis_results_collection.find_one({"analysis_task_id": analysis_task_id})
        if not item:
            raise HTTPException(status_code=404, detail="Analysis not completed yet")

        item["_id"] = str(item["_id"])
        return item
    except Exception as e:
        print(f"Error in get_result: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/reports/{analysis_task_id}")
def get_report(analysis_task_id: str):
    return {
        "reportId": f"report-{analysis_task_id}",
        "status": "READY",
        "downloadUrl": f"/api/reports/{analysis_task_id}/download"
    }


@app.on_event("startup")
def start_kafka_listener():
    def listen():
        for message in consumer:
            try:
                print(f"Received message: {message.value}")
                run_analysis(message.value)
            except Exception as e:
                print(f"Error processing message: {e}")

    thread = threading.Thread(target=listen, daemon=True)
    thread.start()
    print("Kafka listener started")