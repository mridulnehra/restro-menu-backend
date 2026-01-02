"""
Sagar Menu Backend - FastAPI + Telegram Integration
Receives orders from the menu frontend and sends notifications to Telegram
"""

import os
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file (for local development)
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Sagar Menu API",
    description="Backend API for Sagar Cafe digital menu - sends order notifications to Telegram",
    version="1.0.0"
)

# CORS - Allow frontend to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Environment variables (set these in Render dashboard)
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# Pydantic models for request validation
class OrderItem(BaseModel):
    name: str
    quantity: int
    price: float
    total: float

class OrderRequest(BaseModel):
    tableNumber: str
    items: List[OrderItem]
    total: float
    timestamp: Optional[str] = None

# Telegram message formatter
def format_telegram_message(order: OrderRequest) -> str:
    """Format order data into a nice Telegram message"""
    
    # Format timestamp
    if order.timestamp:
        try:
            dt = datetime.fromisoformat(order.timestamp.replace('Z', '+00:00'))
            time_str = dt.strftime('%I:%M %p')
        except:
            time_str = datetime.now().strftime('%I:%M %p')
    else:
        time_str = datetime.now().strftime('%I:%M %p')
    
    # Build items list
    items_text = "\n".join([
        f"• {item.name} × {item.quantity}  ₹{item.total:.0f}"
        for item in order.items
    ])
    
    message = f"""🍽️ *NEW ORDER RECEIVED!*

📍 *Table:* {order.tableNumber}
🕐 *Time:* {time_str}

━━━━━━━━━━━━━━━━━━
📋 *ORDER DETAILS:*
━━━━━━━━━━━━━━━━━━
{items_text}

━━━━━━━━━━━━━━━━━━
💰 *TOTAL:* ₹{order.total:.0f}
━━━━━━━━━━━━━━━━━━

✅ Please prepare this order!"""
    
    return message

# Send message to Telegram
async def send_telegram_message(message: str) -> bool:
    """Send a message to the Telegram kitchen group"""
    
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("⚠️ Telegram credentials not configured!")
        return False
    
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "Markdown"
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, json=payload)
            if response.status_code == 200:
                print("✅ Telegram message sent successfully!")
                return True
            else:
                print(f"❌ Telegram API error: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            print(f"❌ Error sending Telegram message: {e}")
            return False

# API Routes
@app.get("/")
async def root():
    """Root endpoint - API info"""
    return {
        "name": "Sagar Menu API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "health": "/health",
            "order": "POST /webhook/order",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint for Render"""
    return {
        "status": "healthy",
        "telegram_configured": bool(TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID)
    }

@app.post("/webhook/order")
async def receive_order(order: OrderRequest):
    """
    Receive order from frontend and send notification to Telegram
    """
    print(f"📥 Order received for Table {order.tableNumber}")
    print(f"   Items: {len(order.items)}, Total: ₹{order.total}")
    
    # Format and send Telegram message
    message = format_telegram_message(order)
    success = await send_telegram_message(message)
    
    if success:
        return {
            "success": True,
            "message": "Order received and notification sent!",
            "tableNumber": order.tableNumber,
            "total": order.total
        }
    else:
        # Still return success to customer - order is valid
        # Just log the Telegram failure
        return {
            "success": True,
            "message": "Order received!",
            "warning": "Notification service temporarily unavailable",
            "tableNumber": order.tableNumber,
            "total": order.total
        }

# Run with: uvicorn main:app --reload
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
