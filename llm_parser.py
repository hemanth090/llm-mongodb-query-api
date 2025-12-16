"""
LLM Parser - Uses Gemini to convert natural language to MongoDB queries.
SECURITY: Blocks all destructive operations.
"""

import os
import json
import re
import google.generativeai as genai
from typing import Dict, Any, Tuple
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# Blocked destructive keywords
DESTRUCTIVE_KEYWORDS = [
    "delete", "remove", "drop", "truncate", "destroy", "wipe", "clear",
    "update", "modify", "change", "edit", "alter", "set",
    "insert", "add", "create", "write", "push",
    "replace", "overwrite", "reset"
]

SCHEMA = """
You are a READ-ONLY MongoDB query generator. 

⚠️ CRITICAL SECURITY RULES:
- ONLY generate find() queries (SELECT operations)
- NEVER generate $set, $unset, $push, $pull, $inc, or any update operators
- NEVER generate delete, remove, drop, insert, update, or modify operations
- If user asks to delete/update/insert/modify anything, respond with: {"error": "Nice Try!"}

DATABASE: finhub
COLLECTIONS:
- holdings: fundName, category (Small Cap/Mid Cap/Large Cap/Index/Debt/Technology/International), 
  amc (Axis/ICICI/SBI/Nippon/Motilal Oswal/Quant), totalCost, marketValue, unrealizedGain
- transactions: fundName, date, action (BUY/SELL), cost, units
- clients: clientId, name, riskCategory

Return ONLY JSON: {"collection": "name", "query": {find_query_only}}
"""


def is_destructive_query(text: str) -> bool:
    """Check if query contains destructive intent."""
    text_lower = text.lower()
    for keyword in DESTRUCTIVE_KEYWORDS:
        if keyword in text_lower:
            return True
    return False


def contains_destructive_operators(query: Dict) -> bool:
    """Check if MongoDB query contains destructive operators."""
    query_str = json.dumps(query).lower()
    dangerous_ops = ["$set", "$unset", "$push", "$pull", "$inc", "$rename", 
                     "$mul", "$min", "$max", "$currentdate", "$addtoset",
                     "$pop", "$pullall", "$bit"]
    for op in dangerous_ops:
        if op in query_str:
            return True
    return False


def parse_query(natural_query: str, collection: str = None) -> Tuple[str, Dict[str, Any]]:
    """Convert natural language to MongoDB query using Gemini."""
    
    # First check: Block destructive queries before even calling LLM
    if is_destructive_query(natural_query):
        raise ValueError("Nice Try! 🛡️")
    
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY not set in .env")
    
    model = genai.GenerativeModel("gemini-2.5-flash")
    
    prompt = f"""{SCHEMA}
Question: {natural_query}
JSON:"""
    
    response = model.generate_content(prompt)
    text = response.text.strip()
    
    # Clean markdown if present
    if text.startswith("```"):
        text = "\n".join(text.split("\n")[1:-1])
    
    result = json.loads(text)
    
    # Check if LLM detected destructive intent
    if "error" in result:
        raise ValueError(result["error"])
    
    coll = collection or result.get("collection", "holdings")
    query = result.get("query", {})
    
    # Second check: Validate the generated query has no destructive operators
    if contains_destructive_operators(query):
        raise ValueError("Nice Try! 🛡️ Destructive operations are not allowed.")
    
    # Validate collection
    valid_collections = ["holdings", "transactions", "clients", "advice"]
    if coll not in valid_collections:
        coll = "holdings"
    
    return coll, query


def get_supported_queries() -> Dict[str, Any]:
    """Example queries."""
    return {
        "note": "🛡️ READ-ONLY system - destructive queries are blocked",
        "examples": [
            "show all holdings",
            "find ICICI funds",
            "show small cap funds",
            "market value greater than 100000",
            "show funds with profit",
            "which funds am I losing money on?",
            "show Axis funds",
            "find index funds",
        ]
    }
