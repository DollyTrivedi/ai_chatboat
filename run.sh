#!/bin/bash

# Run the AI Chatbot application
echo "Starting AI Chatbot..."
echo "Open http://localhost:8000 in your browser"

# Method 1: Using uvicorn (recommended)
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Alternative: If above doesn't work, try:
# cd /Users/parth/Ai_Chatbord && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

