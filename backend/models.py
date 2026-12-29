"""
Pydantic models for data validation and serialization.
"""    
from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum
from datetime import datetime

class Products(BaseModel):
    name : str
    desctiption : str
    price : float
    category : str
    size : List[str]
    color : List[str]
    image : str

class Orders(BaseModel):
    email : str
    product_name : str
    quantity : int

class CartItem(BaseModel):
    email : str
    product_name : str
    quantity : int

