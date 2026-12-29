"""
Order management routes for placing new orders.
"""
from fastapi import APIRouter, HTTPException
from ..models import Orders
from ..database import orders_collection

router = APIRouter(prefix="/orders", tags = ["Orders"])

@router.post("")
def place_order(order: Orders):
    order_data = order.model_dump() if hasattr(order, "model_dump") else order.model_dump()
    orders_collection.insert_one(order_data)
    return {"message": "Order placed successfully"}
