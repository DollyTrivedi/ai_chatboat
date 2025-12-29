# Installation Guide

## Python 3.13 Compatibility Issue

If you're using Python 3.13 and encountering build errors with `pydantic-core`, you have two options:

### Option 1: Use Python 3.11 or 3.12 (Recommended)

Python 3.13 is very new and some packages may not have full support yet. We recommend using Python 3.11 or 3.12:

1. **Check your Python version:**
   ```bash
   python3 --version
   ```

2. **If you have Python 3.13, install Python 3.12:**
   ```bash
   # Using Homebrew (macOS)
   brew install python@3.12
   
   # Or download from python.org
   ```

3. **Create a virtual environment with Python 3.12:**
   ```bash
   python3.12 -m venv venv
   source venv/bin/activate  # On macOS/Linux
   # or
   venv\Scripts\activate  # On Windows
   ```

4. **Install dependencies:**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

### Option 2: Install Rust (For Python 3.13)

If you want to stick with Python 3.13, you'll need to install Rust to build `pydantic-core` from source:

1. **Install Rust:**
   ```bash
   curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
   source $HOME/.cargo/env
   ```

2. **Verify Rust installation:**
   ```bash
   rustc --version
   ```

3. **Update pip and install dependencies:**
   ```bash
   pip install --upgrade pip setuptools wheel
   pip install -r requirements.txt
   ```

### Option 3: Use Pre-built Wheels (Easiest)

Try installing with pre-built wheels first:

```bash
pip install --upgrade pip setuptools wheel
pip install --only-binary :all: -r requirements.txt
```

If that doesn't work, fall back to Option 1 (using Python 3.11/3.12).

## Quick Start (After Installation)

1. **Start the server:**
   ```bash
   python app/main.py
   ```
   
   Or:
   ```bash
   ./run.sh
   ```

2. **Open your browser:**
   ```
   http://localhost:8000
   ```

## Troubleshooting

### Issue: "Failed building wheel for pydantic-core"
**Solution:** Use Python 3.11 or 3.12 (Option 1 above)

### Issue: "Rust not found"
**Solution:** Install Rust (Option 2 above) or use Python 3.11/3.12

### Issue: "Module not found"
**Solution:** Make sure your virtual environment is activated and dependencies are installed:
```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

