
import os
from pymongo import MongoClient

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "taskdb")

_client = MongoClient(MONGODB_URI)
db = _client[MONGO_DB]

tasks_col = db["tasks"]
models_col = db["models"]
logs_col = db["logs"]
