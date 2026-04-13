from fastapi import FastAPI, UploadFile, File

from app.services.document_service import save_document
from app.database import analysis_tasks_collection
from uuid import uuid4
from datetime import datetime
from app.kafka.producer import send_event

app = FastAPI(title="Document Processing Service")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/documents/bank-statement")
async def upload_bank_statement(file: UploadFile = File(...)):
    document_id = save_document(file, "BANK_STATEMENT")

    return {
        "documentId": document_id,
        "status": "UPLOADED"
    }


@app.post("/api/documents/purchase-book")
async def upload_purchase_book(file: UploadFile = File(...)):
    document_id = save_document(file, "PURCHASE_BOOK")

    return {
        "documentId": document_id,
        "status": "UPLOADED"
    }


@app.post("/api/documents/sales-book")
async def upload_sales_book(file: UploadFile = File(...)):
    document_id = save_document(file, "SALES_BOOK")

    return {
        "documentId": document_id,
        "status": "UPLOADED"
    }


@app.post("/api/documents/process")
def create_analysis_task(payload: dict):

    analysis_task_id = str(uuid4())

    task = {
        "analysis_task_id": analysis_task_id,
        "bank_statement_document_id": payload.get("bankStatementDocumentId"),
        "purchase_book_document_id": payload.get("purchaseBookDocumentId"),
        "sales_book_document_id": payload.get("salesBookDocumentId"),
        "status": "READY_FOR_ANALYSIS",
        "created_at": datetime.utcnow().isoformat()
    }

    analysis_tasks_collection.insert_one(task)

    send_event(
        "documents.processed",
        {
            "analysisTaskId": analysis_task_id,
            "bankStatementDocumentId": task["bank_statement_document_id"],
            "purchaseBookDocumentId": task["purchase_book_document_id"],
            "salesBookDocumentId": task["sales_book_document_id"],
            "status": "READY_FOR_ANALYSIS"
        }
    )

    return {
        "analysisTaskId": analysis_task_id,
        "status": "READY_FOR_ANALYSIS"
    }