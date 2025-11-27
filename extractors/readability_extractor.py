from readability import Document
import requests
from bs4 import BeautifulSoup
import random
from config import USER_AGENTS

def extract_with_readability(url, user_agent=None):
    """
    Extract with readability using custom user agent and headers
    """
    try:
        if user_agent is None:
            user_agent = random.choice(USER_AGENTS)
        
        headers = {
            "User-Agent": user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate",
            "DNT": "1",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1"
        }
        
        html = requests.get(url, timeout=15, headers=headers).text
        doc = Document(html)
        content_html = doc.summary()
        soup = BeautifulSoup(content_html, "html.parser")
        return {
            "title": doc.title(),
            "text": soup.get_text(" ", strip=True)
        }
    except Exception as e:
        print(f"  Readability error: {e}")
        return None