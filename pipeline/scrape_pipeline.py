import json
import time
import random
from extractors.trafilatura_extractor import extract_with_trafilatura
from extractors.newspaper_extractor import extract_with_newspaper
from extractors.readability_extractor import extract_with_readability
from extractors.archive_extractor import extract_with_archive_services
from extractors.google_cache_extractor import extract_from_google_cache, extract_from_12ft_ladder
from utils.helpers import clean_text, is_bot_detection_page
from config import (
    USE_ARCHIVE_FALLBACK, 
    USE_JS_RENDERING, 
    MAX_RETRIES, 
    RETRY_DELAY,
    USER_AGENTS
)

def extract_with_retry(extractor_func, url, max_retries=MAX_RETRIES):
    """
    Retry extraction with exponential backoff and user agent rotation
    """
    for attempt in range(max_retries):
        try:
            # Rotate user agent on each retry
            user_agent = random.choice(USER_AGENTS)
            result = extractor_func(url, user_agent=user_agent)
            if result:
                return result
        except Exception as e:
            print(f"  Attempt {attempt + 1}/{max_retries} failed: {e}")
        
        if attempt < max_retries - 1:
            delay = RETRY_DELAY * (2 ** attempt)  # Exponential backoff
            time.sleep(delay)
    
    return None

def extract_article(url):
    """
    Extracts article from a news URL using multiple extractors with fallbacks.
    
    Extraction strategy:
      1. Try standard extractors (Trafilatura, Readability, Newspaper3k) with retry logic
      2. If failed and USE_ARCHIVE_FALLBACK: try archive.is and Wayback Machine
      3. If failed and USE_JS_RENDERING: try Playwright for JavaScript rendering
    
    Returns dict with: title, header, text, authors, publish_date
    Returns None if no text could be extracted.
    """
    title, header, text, authors, publish_date = None, None, None, None, None

    # ---------------------------
    # 1️⃣ Trafilatura (with retry)
    # ---------------------------
    data_str = extract_with_retry(extract_with_trafilatura, url)
    if data_str:
        try:
            data = json.loads(data_str)  # Trafilatura returns JSON string
        except json.JSONDecodeError:
            data = None

        if data:
            text = clean_text(data.get("text"))
            title = clean_text(data.get("title")) or None
            header = clean_text(data.get("description")) or None
            authors = data.get("author")
            publish_date = data.get("date")

    # ---------------------------
    # 2️⃣ Readability (title/header fallback with retry)
    # ---------------------------
    if not title or not header or not text:
        rd = extract_with_retry(extract_with_readability, url)
        if rd:
            text = text or clean_text(rd.get("text"))
            title = title or clean_text(rd.get("title"))
            header = header or title  # fallback: header = title

    # ---------------------------
    # 3️⃣ Newspaper3k (metadata fallback with retry)
    # ---------------------------
    if not authors or not publish_date or not title or not text:
        np_data = extract_with_retry(extract_with_newspaper, url)
        if np_data:
            authors = authors or np_data.get("authors")
            publish_date = publish_date or np_data.get("publish_date")
            title = title or clean_text(np_data.get("title"))
            text = text or clean_text(np_data.get("text"))

    # ---------------------------
    # 4️⃣ Google Cache & 12ft.io (try first for paywalled sites)
    # ---------------------------
    if not text:
        print(f"  🔄 Trying Google Cache...")
        cache_data = extract_from_google_cache(url)
        if cache_data:
            text = text or clean_text(cache_data.get("text"))
            title = title or clean_text(cache_data.get("title"))
            header = header or title
    
    if not text:
        print(f"  🔄 Trying 12ft.io...")
        ladder_data = extract_from_12ft_ladder(url)
        if ladder_data:
            text = text or clean_text(ladder_data.get("text"))
            title = title or clean_text(ladder_data.get("title"))
            header = header or title

    # ---------------------------
    # 5️⃣ Archive Services Fallback (if enabled and still no text)
    # ---------------------------
    if not text and USE_ARCHIVE_FALLBACK:
        print(f"  🔄 Trying archive services...")
        archive_data = extract_with_archive_services(url)
        if archive_data:
            text = text or clean_text(archive_data.get("text"))
            title = title or clean_text(archive_data.get("title"))
            header = header or title

    # ---------------------------
    # 6️⃣ JavaScript Rendering Fallback (if enabled and still no text)
    # ---------------------------
    if not text and USE_JS_RENDERING:
        print(f"  🔄 Trying JavaScript rendering...")
        try:
            from extractors.playwright_extractor import extract_with_playwright
            playwright_data = extract_with_playwright(url)
            if playwright_data:
                text = text or clean_text(playwright_data.get("text"))
                title = title or clean_text(playwright_data.get("title"))
                header = header or title
        except ImportError:
            print(f"  ⚠️ Playwright not available")

    # ---------------------------
    # Return if at least text exists and it's not a bot detection page
    # ---------------------------
    if text:
        # Check if this is a bot detection/CAPTCHA page
        if is_bot_detection_page(title, text):
            print(f"  ⚠️ Bot detection page detected - skipping")
            return None
        
        return {
            "title": title,
            "header": header,
            "text": text,
            "authors": authors,
            "publish_date": publish_date
        }

    return None
