"""
Order management routes for placing new orders.
"""
from fastapi import APIRouter, HTTPException
from ..models import Orders
from ..database import order_collection

router = APIRouter("/order", tags = ["Orders"])

@router.post("")
def place_order(order: Orders):
    order_data = order.model_dump() if hasattr(order, "model_dump") else order.model_dump()
    order_collection.insert_one(order_data)
    return {"message": "Order placed successfully"}
