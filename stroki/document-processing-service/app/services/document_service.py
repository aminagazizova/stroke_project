from uuid import uuid4
from datetime import datetime

from app.database import documents_collection
from app.storage.minio_client import upload_file
from app.kafka.producer import send_event


def save_document(file, document_type):
    document_id = str(uuid4())

    object_name = f"{document_type}/{document_id}_{file.filename}"

    upload_file(file, object_name)

    documents_collection.insert_one({
        "document_id": document_id,
        "document_type": document_type,
        "file_path": object_name,
        "uploaded_at": datetime.utcnow().isoformat(),
        "status": "UPLOADED"
    })

    send_event("document.uploaded", {
        "documentId": document_id,
        "documentType": document_type
    })

    return document_id