"""
Shopping cart routes for adding and retrieving items.
"""

from fastapi import APIRouter, HTTPException
from ..models import CartItem
from ..database import cart_collection

router = APIRouter(prefix = "/cart", tags = ["Cart"])

@router.post("/add")
def add_to_cart(cart_item: CartItem):
    item_data = cart_item.model_dump() if hasattr(cart_item, "model_dump") else cart_item.model_dump()
    cart_collection.insert_one(item_data)
    return {"message": "Item added to cart successfully"}

@router.get("/{user_email}")
def get__user_cart(user_email: str):
    item = list(cart_collection.find({"email": user_email}, {"_id": 0}))
    return {"cart_items": item}

@router.delete("/delete/{user_email}/{product_name}")
def delete_cart_item(user_email: str, product_name: str):
    result = cart_collection.delete_many({"email": user_email, "product_name": product_name})
    if result.deleted_count > 0:
        return {"message": "Item removed from the cart successfully"}
    else:
        raise HTTPException(status_code=404, detail=f"Cart error in removing item {product_name} for user {user_email}")

@router.delete("/clear/{user_email}")
def clear_cart(user_email: str):
    if cart_collection.delete_many({"email": user_email}).deleted_count > 0:
        return {"message": "Cart cleared successfully"}