from pymongo import MongoClient
from app.config import MONGO_URL

client = MongoClient(MONGO_URL)

db = client["stroki"]

documents_collection = db["documents"]
analysis_tasks_collection = db["analysis_tasks"]