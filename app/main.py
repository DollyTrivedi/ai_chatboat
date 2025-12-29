from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import sqlite3
from pathlib import Path
import uuid
import sys
import os

# Add parent directory to path to allow imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.knowledge_base import find_best_answer, save_new_qa
from app.services.web_search import search_web

app = FastAPI(title="AI Chatbot", version="1.0.0")

# -------------------- CORS --------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------- DATABASE --------------------
DB_PATH = "chat_history.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id TEXT PRIMARY KEY,
            title TEXT,
            created_at TEXT,
            updated_at TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id TEXT PRIMARY KEY,
            conversation_id TEXT,
            role TEXT,
            content TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()

init_db()

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def generate_id():
    return str(uuid.uuid4())

# -------------------- MODELS --------------------
class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    conversation_id: str
    message_id: str

# -------------------- ROUTES --------------------
@app.get("/", response_class=HTMLResponse)
async def root():
    html = Path("static/index.html")
    if html.exists():
        return FileResponse(html)
    return HTMLResponse("<h1>Chatbot API Running</h1>")

@app.post("/api/v1/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        conversation_id = request.conversation_id or generate_id()

        if not request.conversation_id:
            cursor.execute(
                """
                INSERT INTO conversations (id, title, created_at, updated_at)
                VALUES (?, ?, ?, ?)
                """,
                (conversation_id, request.message[:50], datetime.now().isoformat(), datetime.now().isoformat())
            )

        cursor.execute(
            """
            INSERT INTO messages (id, conversation_id, role, content, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (generate_id(), conversation_id, "user", request.message, datetime.now().isoformat())
        )

        # ---------------- CHATBOT LOGIC ----------------
        user_text = request.message.lower().strip()

        # 1️⃣ SMALL TALK (OPTIONAL)
        small_talk = {
            "hi": "Hello! 😊",
            "hello": "Hello! 😊",
            "hii": "Hello! 😊",
            "bye": "Goodbye 👋",
            "thanks": "You're welcome 😊"
        }

        if user_text in small_talk:
            bot_response = small_talk[user_text]

        else:
            # 2️⃣ DYNAMIC HANDLERS (Time, Date, Day)
            if "time" in user_text and "what" in user_text:
                bot_response = f"The current time is {datetime.now().strftime('%I:%M %p')}."
            
            elif "date" in user_text and "what" in user_text:
                bot_response = f"Today's date is {datetime.now().strftime('%B %d, %Y')}."

            elif "day" in user_text and "what" in user_text:
                bot_response = f"Today is {datetime.now().strftime('%A')}."

            else:
                # 3️⃣ CHECK qa.json (STRICT MATCH)
                answer, score = find_best_answer(user_text)

                if answer:
                    bot_response = answer

                else:
                    # 4️⃣ SEARCH WIKIPEDIA (with caching and timeout)
                    try:
                        wiki_answer = search_web(user_text)

                        if wiki_answer:
                            bot_response = wiki_answer

                            # 5️⃣ SAVE TO qa.json (SELF-LEARNING) - STRICT CHECK
                            # Only save if answer is valid and not an error message
                            if "request timed out" not in wiki_answer.lower() and len(wiki_answer) > 5:
                                save_new_qa(user_text, wiki_answer)

                        else:
                            bot_response = "I'm having trouble finding that information. Please try again later."

                    except Exception as e:
                        print(f"Search error: {e}")
                        bot_response = "I'm having trouble finding that information. Please try again."
        # ------------------------------------------------

        cursor.execute(
            """
            INSERT INTO messages (id, conversation_id, role, content, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (generate_id(), conversation_id, "assistant", bot_response, datetime.now().isoformat())
        )

        cursor.execute(
            "UPDATE conversations SET updated_at=? WHERE id=?",
            (datetime.now().isoformat(), conversation_id)
        )

        conn.commit()

        return ChatResponse(
            response=bot_response,
            conversation_id=conversation_id,
            message_id=generate_id()
        )

    except Exception as e:
        conn.rollback()
        print("CHAT ERROR:", e)
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        conn.close()

@app.get("/api/v1/conversations")
async def get_conversations():
    return []

# -------------------- STATIC --------------------
static_path = Path("static")
if static_path.exists():
    app.mount("/static", StaticFiles(directory="static"), name="static")
