from pymongo import MongoClient
import os

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
client = MongoClient(MONGO_URL)
db = client["hotel"]
menu_collection = db["menu"]
history_collection = db["history"]

def check_item_availability(item_name: str):
    item = menu_collection.find_one({"name": {"$regex": item_name, "$options": "i"}})
    if not item:
        return {"available": False, "message": f"{item_name} is not available."}

    if item.get("stock", 0) < 1:
        return {"available": False, "message": f"{item_name} is out of stock."}

    return {
        "available": True,
        "price": item["price"],
        "diet": item.get("diet", []),
        "message": f"{item_name} is available."
    }

def store_interaction(guest_id, query, response):
    history_collection.insert_one({
        "guest_id": guest_id,
        "query": query,
        "response": response
    })
