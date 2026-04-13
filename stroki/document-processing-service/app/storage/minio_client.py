from minio import Minio
from app.config import *

client = Minio(
    MINIO_ENDPOINT,
    access_key=MINIO_ACCESS_KEY,
    secret_key=MINIO_SECRET_KEY,
    secure=False
)

BUCKET_NAME = "documents"


def upload_file(file, object_name):
    client.put_object(
        BUCKET_NAME,
        object_name,
        file.file,
        length=-1,
        part_size=10 * 1024 * 1024
    )