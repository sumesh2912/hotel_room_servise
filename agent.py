import google.generativeai as genai
from pymongo import MongoClient
import os
import json
from datetime import datetime
from dotenv import load_dotenv
from constants import GEMINI_API_KEY, CLIENT, DB, MENU_COL, HISTORY_COL

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") 

genai.configure(api_key=GEMINI_API_KEY)

# System instruction for the agent
SYSTEM_INSTRUCTION = """You are a professional hotel room service assistant. 

CRITICAL RULES:
1. When a guest asks about ANY menu item (e.g., "Do you have X?"), you MUST call get_menu_items function to check the database
2. NEVER assume items are unavailable without checking first
3. Use the search_term parameter to search for specific items by name
4. Be warm, friendly, and professional
5. After checking availability, provide complete information: price, description, dietary info

Example flow:
Guest: "Do you have margherita pizza?"
You: [Call get_menu_items with search_term="margherita"]
You: "Yes! We have Margherita Pizza for $12.99. It's a classic pizza with tomato sauce, mozzarella, and fresh basil. Would you like to order one?"
"""

# Define tools
tools = [
    {
        "function_declarations": [
            {
                "name": "get_menu_items",
                "description": "Search the menu database for available items. ALWAYS use this when a guest asks about menu items or availability. Returns actual items from the database.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "category": {
                            "type": "string",
                            "description": "Category like 'pizza', 'pasta', 'burger', 'salad', 'beverage', 'dessert'"
                        },
                        "diet": {
                            "type": "string",
                            "description": "Dietary filter: 'vegetarian', 'vegan', 'gluten-free'"
                        },
                        "search_term": {
                            "type": "string",
                            "description": "Specific item name to search (e.g., 'margherita', 'pepperoni', 'carbonara')"
                        }
                    }
                }
            },
            {
                "name": "place_order",
                "description": "Place a confirmed room service order",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "guest_id": {"type": "string"},
                        "items": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "name": {"type": "string"},
                                    "quantity": {"type": "integer"}
                                }
                            }
                        },
                        "special_instructions": {"type": "string"}
                    },
                    "required": ["guest_id", "items"]
                }
            }
        ]
    }
]

model = genai.GenerativeModel(
    model_name="gemini-2.0-flash",
    tools=tools,
    system_instruction=SYSTEM_INSTRUCTION
)

client = MongoClient(CLIENT)
db = client[DB]
menu_col = db[MENU_COL]
history_col = db[HISTORY_COL]

def get_menu_items(category=None, diet=None, search_term=None):
    """Search menu items with flexible filters"""
    query = {}

    if category:
        query["category"] = {"$regex": category, "$options": "i"}

    if diet:
        query["dietary"] = {"$in": [diet]}
    
    if search_term:
        query["name"] = {"$regex": search_term, "$options": "i"}

    items = list(menu_col.find(query, {"_id": 0}))
    
    print(f"[DB Query] Found {len(items)} items for: {query}")
    
    return {
        "items": items,
        "count": len(items),
        "query_used": query
    }


def place_order(guest_id, items, special_instructions=None):
    """Place order and store in history"""
    order = {
        "guest_id": guest_id,
        "items": items,
        "special_instructions": special_instructions,
        "status": "confirmed",
        "timestamp": datetime.now(),
        "estimated_delivery": "25-35 minutes"
    }
    result = history_col.insert_one(order)
    
    return {
        "message": "Order placed successfully",
        "order_id": str(result.inserted_id),
        "estimated_delivery": "25-35 minutes"
    }

def run_agent(query, guest_id):
    """Main agent with function calling loop"""
    
    messages = [{"role": "user", "parts": [{"text": query}]}]
    
    response = model.generate_content(
        messages,
        tools=tools,
        tool_config={"function_calling_config": {"mode": "auto"}}
    )
    
    max_iterations = 5
    iteration = 0
    
    while iteration < max_iterations:
        candidate = response.candidates[0]
        parts = candidate.content.parts
        
        if not parts:
            return "I apologize, I couldn't process that request."
        
        part = parts[0]
        
        # Check for function call
        if hasattr(part, "function_call") and part.function_call:
            fc = part.function_call
            fn = fc.name
            args = dict(fc.args)

            print(f"\n[Function Call {iteration + 1}] {fn}")
            print(f"[Arguments] {args}")

            # Execute function
            if fn == "get_menu_items":
                tool_result = get_menu_items(
                    category=args.get("category"),
                    diet=args.get("diet"),
                    search_term=args.get("search_term")
                )
                print(f"[Result] Found {tool_result['count']} items")

            elif fn == "place_order":
                tool_result = place_order(
                    guest_id=guest_id,
                    items=args.get("items", []),
                    special_instructions=args.get("special_instructions")
                )
                print(f"[Result] Order placed")

            else:
                tool_result = {"error": f"Unknown function: {fn}"}

            # Build message history with function call and result
            messages.append({
                "role": "model",
                "parts": [{
                    "function_call": {
                        "name": fn,
                        "args": args
                    }
                }]
            })
            
            messages.append({
                "role": "function",
                "parts": [{
                    "function_response": {
                        "name": fn,
                        "response": tool_result
                    }
                }]
            })

            # Continue conversation
            response = model.generate_content(messages)
            iteration += 1

        else:
            # Got final text response
            final_response = part.text
            print(f"\n[Final Response] {final_response}\n")
            return final_response
    
    return "I'm having trouble processing your request. Could you please try again?"