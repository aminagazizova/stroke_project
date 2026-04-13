from datetime import datetime

from app.database import (
    analysis_tasks_collection,
    analysis_results_collection
)

from app.services.risk_engine import calculate_risk_score
from app.kafka.producer import send_event


def run_analysis(event):

    analysis_task_id = event["analysisTaskId"]

    score, level, findings = calculate_risk_score(
        bank_operations,
        purchase_book_operations,
        sales_book_operations
    )

    analysis_results_collection.insert_one({

        "analysis_task_id": analysis_task_id,
        "riskScore": score,
        "riskLevel": level,
        "findings": findings,
        "createdAt": datetime.utcnow().isoformat()
    })

    analysis_tasks_collection.update_one(
        {"analysis_task_id": analysis_task_id},
        {"$set": {"status": "COMPLETED"}}
    )

    send_event(
        "analysis.completed",
        {
            "analysisTaskId": analysis_task_id,
            "riskScore": score
        }
    )