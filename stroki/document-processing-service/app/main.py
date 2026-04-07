import os
from datetime import datetime
from uuid import uuid4

from fastapi import FastAPI, UploadFile, File
from pymongo import MongoClient

app = FastAPI(title="Document Processing Service")

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
mongo_client = MongoClient(MONGO_URL)
db = mongo_client["stroki"]
documents_collection = db["documents"]
analysis_tasks_collection = db["analysis_tasks"]


@app.get("/health")
def health():
    return {"status": "ok", "service": "document-processing-service"}


@app.post("/api/documents/bank-statement")
async def upload_bank_statement(file: UploadFile = File(...)):
    document_id = str(uuid4())

    documents_collection.insert_one({
        "document_id": document_id,
        "document_type": "BANK_STATEMENT",
        "file_name": file.filename,
        "uploaded_at": datetime.utcnow().isoformat(),
        "status": "UPLOADED"
    })

    return {
        "documentId": document_id,
        "documentType": "BANK_STATEMENT",
        "status": "UPLOADED"
    }


@app.post("/api/documents/purchase-book")
async def upload_purchase_book(file: UploadFile = File(...)):
    document_id = str(uuid4())

    documents_collection.insert_one({
        "document_id": document_id,
        "document_type": "PURCHASE_BOOK",
        "file_name": file.filename,
        "uploaded_at": datetime.utcnow().isoformat(),
        "status": "UPLOADED"
    })

    return {
        "documentId": document_id,
        "documentType": "PURCHASE_BOOK",
        "status": "UPLOADED"
    }


@app.post("/api/documents/sales-book")
async def upload_sales_book(file: UploadFile = File(...)):
    document_id = str(uuid4())

    documents_collection.insert_one({
        "document_id": document_id,
        "document_type": "SALES_BOOK",
        "file_name": file.filename,
        "uploaded_at": datetime.utcnow().isoformat(),
        "status": "UPLOADED"
    })

    return {
        "documentId": document_id,
        "documentType": "SALES_BOOK",
        "status": "UPLOADED"
    }


@app.post("/api/documents/process")
def create_analysis_task(payload: dict):
    analysis_task_id = str(uuid4())

    analysis_tasks_collection.insert_one({
        "analysis_task_id": analysis_task_id,
        "bank_statement_document_id": payload.get("bankStatementDocumentId"),
        "purchase_book_document_id": payload.get("purchaseBookDocumentId"),
        "sales_book_document_id": payload.get("salesBookDocumentId"),
        "status": "PROCESSING",
        "created_at": datetime.utcnow().isoformat()
    })

    return {
        "analysisTaskId": analysis_task_id,
        "status": "PROCESSING"
    }
