"""
Database configuration and MongoDB connection setup.
"""

import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv(dotenv_path = os.path.join(os.getcwd(), ".env"))

client = MongoClient(os.getenv("MONGO_URI"))
try:
    client.admin.command("ping")
    print("MongoDB connected successfully!")

except Exception as e:
    print(f"MongoDB connection error: {e}")
db = client["E-Comm-DB"]

# Collections
users_collection = db["Users"]
products_collection = db["Products"]
orders_collection = db["Orders"]
cart_collection = db["Cart"]