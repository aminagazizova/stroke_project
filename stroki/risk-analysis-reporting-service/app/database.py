from pymongo import MongoClient
from app.config import MONGO_URL

client = MongoClient(MONGO_URL)

db = client["stroki"]

analysis_tasks_collection = db["analysis_tasks"]
analysis_results_collection = db["analysis_results"]