from pymongo import MongoClient
from django.conf import settings

_client = None


def get_mongo_client():
    global _client
    if _client is None:
        _client = MongoClient(settings.MONGO_URI)
    return _client


def get_mongo_db():
    return get_mongo_client()[settings.MONGO_DB_NAME]


def get_collection(name):
    return get_mongo_db()[name]


def crimes_collection():
    return get_collection("crimes")

def hotspots_collection():
    return get_collection("hotspots")

def predictions_collection():
    return get_collection("predictions")

def raw_logs_collection():
    return get_collection("raw_logs")