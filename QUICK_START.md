# Quick Start Guide

## Step 1: Install Dependencies

First, make sure you have the required packages installed:

```bash
# Update pip first
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

**Note:** If you encounter errors with Python 3.13, use Python 3.12 instead:
```bash
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Step 2: Run the Application

You have **3 ways** to run the application:

### Method 1: Using Python directly (Easiest)
```bash
python app/main.py
```

### Method 2: Using uvicorn directly
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Method 3: Using the run script
```bash
chmod +x run.sh
./run.sh
```

## Step 3: Open in Browser

Once the server is running, you'll see output like:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**Open your browser and go to:**
```
http://localhost:8000
```

## That's it! 🎉

You should now see the ChatGPT-like interface. Start chatting and your conversations will be automatically saved!

## Troubleshooting

### Port already in use?
If port 8000 is busy, use a different port:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```
Then open: `http://localhost:8001`

### Database file
The database (`chat_history.db`) will be created automatically in the project root when you first run the application.

### Stop the server
Press `CTRL+C` in the terminal to stop the server.

