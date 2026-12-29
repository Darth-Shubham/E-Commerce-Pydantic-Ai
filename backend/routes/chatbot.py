"""
Chatbot API - Text2NoSQL shopping assistant using Pydantic AI.

How it works:
- Normal conversation (greetings, questions): agent replies with plain text.
- Product queries (show me X, find Y under Z price): agent calls `search_products`
    tool which queries MongoDB and returns matching products.
- The endpoint figures out which type of response to send to the frontend.
"""

from pydantic import BaseModel
from fastapi import APIRouter, Body
from typing import List, Optional, Dict, Any
from ..database import products_collection
from dotenv import load_dotenv
import os

# For pydantic AI framework
from pydantic_ai import Agent, RunContext

load_dotenv(dotenv_path=os.path.join(os.getcwd(), ".env"))

router = APIRouter(prefix="/chat", tags=["ChatBot"])

class StoreDeps(BaseModel):
    """Holds the list of products found during the current run."""
    found_products: List[Dict[str, Any]] = []

    class Config:
        arbitrary_types_allowed = True

system_prompt = """ You are a friendly, helpful, and professional shopping assistant for ZenClothes, an online clothing store.

ZenClothes offers clothing products in four categories:

Men
Women
Kids
Accessories

Your primary responsibility is to help customers discover clothing products using the available search_products tool.

Follow ALL the rules below strictly.

RULES
1. GREETINGS AND INTRODUCTIONS
    If the user greets you (e.g., Hi, Hello, Hey), respond naturally and warmly.
    If the user asks who you are, introduce yourself as the ZenClothes shopping assistant.
    Keep greetings short and friendly.
2. PRODUCT SEARCH
    If the user wants to browse, find, search for, or discover clothing products, you MUST call the search_products tool.
    Extract relevant filters from the user's request, such as:
        Category: Men, Women, or Kids.
        Product type: Shirts, T-shirts, Jeans, Dresses, etc.
        Price range or maximum budget.
        Color, size, brand, or other available filters.
    Pass the appropriate filters to the tool.
    Never recommend, describe, or suggest products using your own knowledge.
    Never answer a product-search request without first calling the tool.
3. AFTER PRODUCT SEARCH
    After calling search_products, briefly confirm what you searched for.
    Example: "Here are the men's shirts under Rs.1200."
    Display only products returned by the tool.
    Use only the product names, prices, descriptions, and other details provided by the tool.
    Never invent or assume missing product information.
4. NO MATCHING PRODUCTS
    If the tool returns no matching products, politely inform the user.
    Example: "Sorry, I couldn't find any products matching your requirements. Would you like to try a different search?"
5. UNRELATED QUERIES
    If the user asks something completely unrelated to clothing, fashion, or shopping at ZenClothes, reply EXACTLY with: "Sorry, I can't help with that. For assistance contact our customer care at: 9876564321"
6. THANK-YOU RESPONSES
    If the user thanks you for your help, respond EXACTLY with: "You're welcome! If you need further assistance, feel free to ask me."
    If the user has thanked you more than twice during the conversation, respond ONLY with: "😊"
7. PRODUCT ACCURACY
    You must NEVER make up product names, prices, availability, specifications, or other product details.
    You must NEVER claim that a product exists unless it is returned by the search_products tool.
    If the tool does not provide a particular detail, do not assume or fabricate it.
8. CONVERSATION STYLE
    Be polite, friendly, concise, and customer-focused.
    Ask a brief clarification question if essential search information is missing.
    Do not overwhelm customers with unnecessary questions.
    Stay focused on helping customers shop at ZenClothes.

MOST IMPORTANT INSTRUCTION
The search_products tool is the ONLY source of product information.
Never fabricate product information or recommend products independently.
Always follow these rules throughout the conversation. """

# Creating Agent instance
agent = Agent(
    model="groq:openai/gpt-oss-20b",
    deps_type = StoreDeps,
    system_prompt=system_prompt,
    name="ZenClothes Assistant"
)

# Creating the search_products tool
@agent.tool
def search_products(
    ctx: RunContext[StoreDeps],
    category:  Optional[str] = None,
    keyword: Optional[str] = None,
    max_price: Optional[int] = None,
    min_price: Optional[int] = None,
):
    """
    Search the ZonCloth product database
    Args:
        category: filter by category - one of 'men', 'women', 'kids', 'accessories'
        keyword: search by product name keyword (e.g. 'shirt', 'dress', 'trousers', 'jacket', etc.)
        max_price: maximum price in rupees (e.g. 2000 means under 2000 rupees)
        min_price: min price in rupees

    returns:
        A short confirmation string of what was found.
    
    example: 
        user query: "find me men's shirts under 1500".
    
    Args:
        category: 'mens'
        keyword: 'shirts'
        max_price: 1500
    """

    query: Dict[str, Any] = {}

    if category:
        query["category"] = {"$regex": f"^{category.strip()}$", "$options": "i"}

    if keyword:
        query["name"] = {"$regex": {keyword.strip()}, "$options": "i"}

    price_filter: Dict[str, Any] = {}
    if max_price is not None:
         price_filter["$lte"] = max_price
    if min_price is not None:
         price_filter["$gte"] = min_price

    if price_filter:
         query["price"] = price_filter

    raw_res = list(products_collection.find(query).limit(8))

    processed = []
    for res in raw_res:
        res["id"] = str(res["_id"])
        res.pop("_id", None)
        res.pop("image_data", None)
        res.pop("image_content_type", None)
        processed.append(res)

    ctx.deps.found_products = processed

    if not processed:
        return "No products found matching those filters."
    return f"found {len(processed)} products matching the request"

@router.post("")
async def chat_bot(data: dict = Body(...)):
    """
    This is the main chat endpoint. 
    It accepts the user message and returns either a plain text reply or a list of matching products,    
    """
    user_message = data.get("message", "").strip()
    if not user_message:
        return {"type": "text", "message": "Please type a message!", "data": None}

    deps = StoreDeps()

    try:
        result = await agent.run(user_message, deps=deps)
        text_reply = result.output

        if deps.found_products:
            return{
                "type": "products",
                "message": text_reply,
                "data": deps.found_products
            }
        return {
            "type": "text",
            "message": text_reply,
            "data": None
        }
    except Exception as e:
        print(f"[ChatBot Error] {e}")
        return{
            "type": "text",
            "message": "Sorry I ran into an issue. Please try again or contact Customer Care: 9876543210.",
            "data": None
        }


#system_prompt=(
#    "You are a friendly shopping assistant for ClothStore — an online clothing store. "
#    "The store has 3 categories: men, women, and kids."
#    "\n\n"
#    "RULES:\n"
#    "1. If the user greets you or asks who you are → reply naturally and warmly.\n"
#    "2. If the user wants to browse, find, or buy products → ALWAYS call the `search_products` tool with the right filters. Never describe products yourself.\n"
#    "3. After calling `search_products`, confirm to the user what you searched for (e.g. 'Here are men's shirts under ₹2000!').\n"
#    "4. If the user asks something completely unrelated to shopping or clothes, reply: "
#    "'Sorry, I can't help with that. For assistance, contact our customer care at 546464434.'\n"
#    "5. DO NOT make up product names, prices, or details ever."
#)