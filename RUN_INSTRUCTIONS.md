# How to Run the Application

## ✅ Recommended Method (Using uvicorn)

From the project root directory (`Ai_Chatbord/`):

```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Or use the run script:
```bash
./run.sh
```

## ✅ Alternative Method 1 (Direct Python)

From the project root directory:

```bash
python app/main.py
```

This should now work with the fixed imports.

## ✅ Alternative Method 2 (Using uvicorn directly)

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## ⚠️ Common Errors and Solutions

### Error: `ModuleNotFoundError: No module named 'app'`

**Solution 1:** Make sure you're in the project root directory:
```bash
cd /Users/parth/Ai_Chatbord
python -m uvicorn app.main:app --reload
```

**Solution 2:** Use the module syntax:
```bash
python -m uvicorn app.main:app --reload
```

**Solution 3:** If using virtual environment, make sure it's activated:
```bash
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate     # On Windows
```

### Error: `No module named 'fastapi'`

**Solution:** Install dependencies:
```bash
pip install -r requirements.txt
```

## 📝 Quick Start

1. **Activate virtual environment:**
   ```bash
   source venv/bin/activate
   ```

2. **Install dependencies (if not already installed):**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the server:**
   ```bash
   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

4. **Open browser:**
   ```
   http://localhost:8000
   ```

## 🔧 Troubleshooting

- **Port already in use?** Change port: `--port 8001`
- **Module not found?** Make sure you're in the project root
- **Import errors?** Check that `app/__init__.py` and `app/services/__init__.py` exist


