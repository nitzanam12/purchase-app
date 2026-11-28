import os

from pymongo import MongoClient


def create_client():
    return MongoClient(
        os.environ["MONGODB_URI"],
        serverSelectionTimeoutMS=5000,
        tz_aware=True,
    )


def get_collection(client):
    database = client["shop"]
    return database["purchases"]
