#!/bin/bash

# Stop any process on port 8000
echo "Stopping processes on port 8000..."
lsof -ti:8000 | xargs kill -9 2>/dev/null || echo "No processes to kill"

# Wait a moment
sleep 1

# Navigate to project directory
cd /Users/parth/Ai_Chatbord

# Activate virtual environment
source venv/bin/activate

# Run FastAPI server
echo "Starting FastAPI Chatbot..."
echo "Open http://localhost:8000 in your browser"
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000


