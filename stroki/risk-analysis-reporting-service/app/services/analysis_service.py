from datetime import datetime
from app.database import (
    analysis_tasks_collection,
    analysis_results_collection
)
from app.services.risk_engine import calculate_risk_score
from app.kafka.producer import send_event
import json


def run_analysis(event):
    try:
        analysis_task_id = event["analysisTaskId"]
        print(f"Starting analysis for task: {analysis_task_id}")

        task = analysis_tasks_collection.find_one({"analysis_task_id": analysis_task_id})
        if not task:
            print(f"Task {analysis_task_id} not found")
            return

        bank_operations = [
            {"operationId": "op1", "amount": 150000, "counterparty": "ООО ИТИС", "date": "2024-01-01"},
            {"operationId": "op2", "amount": 50000, "counterparty": "ООО Нормальный", "date": "2024-01-02"},
            {"operationId": "op3", "amount": 75000, "counterparty": "ИП КФУ", "date": "2024-01-03"}
        ]

        purchase_book_operations = [
            {"operationId": "op1", "amount": 150000, "counterparty": "ООО ИТИС", "date": "2024-01-01"}
        ]

        sales_book_operations = [
            {"operationId": "op2", "amount": 50000, "counterparty": "ООО Нормальный", "date": "2024-01-02"},
            {"operationId": "op3", "amount": 75000, "counterparty": "ИП КФУ", "date": "2024-01-03"}
        ]

        score, level, findings = calculate_risk_score(
            bank_operations,
            purchase_book_operations,
            sales_book_operations
        )

        result = {
            "analysis_task_id": analysis_task_id,
            "riskScore": score,
            "riskLevel": level,
            "findings": findings,
            "createdAt": datetime.utcnow().isoformat()
        }

        analysis_results_collection.insert_one(result)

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

        print(f"Analysis completed for task {analysis_task_id}. Score: {score}, Level: {level}")
        print(f"Findings: {len(findings)} issues found")

    except Exception as e:
        print(f"Error in analysis: {e}")
        import traceback
        traceback.print_exc()

        try:
            analysis_tasks_collection.update_one(
                {"analysis_task_id": analysis_task_id},
                {"$set": {"status": "FAILED", "error": str(e)}}
            )
        except:
            pass