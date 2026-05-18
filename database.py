from pymongo import MongoClient
from models import Incident
from algorithms.compression import huffman_encoding, huffman_decoding
from typing import List
import json
import os

# Use environment variable if running in Docker, otherwise fallback to local Compass install
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")

def get_db_collection():
    client = MongoClient(MONGO_URI)
    # Database: emergency_db, Collection: incidents
    db = client.emergency_db
    return db.incidents

def save_incidents_to_db(incidents: List[Incident]) -> int:
    collection = get_db_collection()
    
    saved_count = 0
    for inc in incidents:
        # Compress description before saving to save Mongo storage!
        encoded, codes = huffman_encoding(inc.description)
        codes_json = json.dumps(codes) if codes else "{}"
        
        doc = {
            "_id": inc.id,
            "type": inc.type,
            "zone": inc.zone,
            "priority": inc.priority,
            "encoded_desc": encoded,
            "huffman_codes": codes_json
        }
        
        # Upsert: Update if exists, insert if it doesn't
        collection.update_one({"_id": inc.id}, {"$set": doc}, upsert=True)
        saved_count += 1
        
    return saved_count

def load_incidents_from_db() -> List[Incident]:
    collection = get_db_collection()
    
    incidents = []
    for doc in collection.find():
        codes = json.loads(doc.get("huffman_codes", "{}"))
        # Decompress description from the MongoDB Document
        description = huffman_decoding(doc.get("encoded_desc", ""), codes)
        
        inc = Incident(
            doc["_id"], 
            doc["type"], 
            doc["zone"], 
            0, 1, 
            doc["priority"], 
            description
        )
        incidents.append(inc)
        
    return incidents
