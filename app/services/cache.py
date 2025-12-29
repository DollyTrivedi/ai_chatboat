"""
Caching module for Wikipedia searches and frequently asked questions.
Reduces API calls and improves response time.
"""
import json
import hashlib
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional

CACHE_DIR = Path(__file__).parent.parent.parent / "cache"
CACHE_DIR.mkdir(exist_ok=True)

CACHE_FILE = CACHE_DIR / "wikipedia_cache.json"
CACHE_EXPIRY_HOURS = 24 * 7  # 7 days

def _get_cache_key(query: str) -> str:
    """Generate a cache key from query."""
    return hashlib.md5(query.lower().strip().encode()).hexdigest()

def load_cache() -> dict:
    """Load cache from file."""
    if not CACHE_FILE.exists():
        return {}
    
    try:
        with open(CACHE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return {}

def save_cache(cache: dict):
    """Save cache to file."""
    try:
        with open(CACHE_FILE, 'w', encoding='utf-8') as f:
            json.dump(cache, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Cache save error: {e}")

def get_cached_answer(query: str) -> Optional[str]:
    """
    Get cached answer if it exists and hasn't expired.
    Returns None if not found or expired.
    """
    cache = load_cache()
    cache_key = _get_cache_key(query)
    
    if cache_key not in cache:
        return None
    
    cached_item = cache[cache_key]
    cached_time = datetime.fromisoformat(cached_item['timestamp'])
    
    # Check if cache is expired
    if datetime.now() - cached_time > timedelta(hours=CACHE_EXPIRY_HOURS):
        # Remove expired entry
        del cache[cache_key]
        save_cache(cache)
        return None
    
    return cached_item['answer']

def cache_answer(query: str, answer: str):
    """Cache an answer with timestamp."""
    cache = load_cache()
    cache_key = _get_cache_key(query)
    
    cache[cache_key] = {
        'query': query,
        'answer': answer,
        'timestamp': datetime.now().isoformat()
    }
    
    # Limit cache size (keep last 1000 entries)
    if len(cache) > 1000:
        # Remove oldest entries
        sorted_items = sorted(cache.items(), key=lambda x: x[1]['timestamp'])
        for key, _ in sorted_items[:-1000]:
            del cache[key]
    
    save_cache(cache)

def clear_cache():
    """Clear all cached entries."""
    if CACHE_FILE.exists():
        CACHE_FILE.unlink()


