# Fix: Django DisallowedHost Error

## Problem
You're seeing a Django error when trying to access `0.0.0.0:8000`, but you want to run the **FastAPI chatbot** instead.

## Solution 1: Stop Django and Run FastAPI (Recommended)

### Step 1: Stop the Django Server
Press `Ctrl+C` in the terminal where Django is running, or find and kill the process:

```bash
# Find Django process
lsof -ti:8000

# Kill it
kill -9 $(lsof -ti:8000)
```

### Step 2: Navigate to Your FastAPI Project
```bash
cd /Users/parth/Ai_Chatbord
```

### Step 3: Activate Virtual Environment
```bash
source venv/bin/activate
```

### Step 4: Run FastAPI Server
```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Step 5: Open Browser
Use `localhost` instead of `0.0.0.0`:
```
http://localhost:8000
```

---

## Solution 2: If You Want to Fix Django Instead

If you actually want to run the Django project (`ecommerce-master`), you need to fix `ALLOWED_HOSTS`:

### Step 1: Navigate to Django Project
```bash
cd /Users/parth/Downloads/ecommerce-master
```

### Step 2: Find settings.py
Usually in: `ecom/settings.py` or `project_name/settings.py`

### Step 3: Update ALLOWED_HOSTS
Open `settings.py` and find `ALLOWED_HOSTS`, then change it to:

```python
ALLOWED_HOSTS = ['0.0.0.0', 'localhost', '127.0.0.1', '*']
```

Or for development only:
```python
ALLOWED_HOSTS = ['*']  # Allows all hosts (only for development!)
```

### Step 4: Restart Django Server
```bash
python manage.py runserver 0.0.0.0:8000
```

---

## Quick Check: Which Server is Running?

Check what's running on port 8000:
```bash
lsof -i :8000
```

This will show you which process is using port 8000.

---

## Recommendation

Since you're in the `Ai_Chatbord` directory, you probably want to run the **FastAPI chatbot**. Use Solution 1 above.


