import requests
from bs4 import BeautifulSoup
import urllib.parse

def extract_from_google_cache(url, timeout=15):
    """
    Try to fetch article from Google Cache
    Returns dict with title and text if found, None otherwise
    """
    try:
        # Google Cache URL format
        cache_url = f"https://webcache.googleusercontent.com/search?q=cache:{urllib.parse.quote(url)}"
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }
        
        response = requests.get(cache_url, headers=headers, timeout=timeout)
        
        if response.status_code == 200:
            print(f"  📦 Found Google Cache version")
            soup = BeautifulSoup(response.text, "html.parser")
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            # Get title
            title = soup.find("title")
            title = title.get_text() if title else None
            
            # Get main content
            article = soup.find("article") or soup.find("main") or soup.find("body")
            text = article.get_text(" ", strip=True) if article else soup.get_text(" ", strip=True)
            
            return {
                "title": title,
                "text": text
            }
            
    except Exception as e:
        print(f"  Google Cache error: {e}")
    
    return None

def extract_from_12ft_ladder(url, timeout=15):
    """
    Try to fetch article using 12ft.io (paywall bypass service)
    Returns dict with title and text if found, None otherwise
    """
    try:
        # 12ft.io URL format
        bypass_url = f"https://12ft.io/{url}"
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }
        
        response = requests.get(bypass_url, headers=headers, timeout=timeout)
        
        if response.status_code == 200:
            print(f"  📦 12ft.io bypass successful")
            soup = BeautifulSoup(response.text, "html.parser")
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            # Get title
            title = soup.find("title")
            title = title.get_text() if title else None
            
            # Get main content
            article = soup.find("article") or soup.find("main") or soup.find("body")
            text = article.get_text(" ", strip=True) if article else soup.get_text(" ", strip=True)
            
            return {
                "title": title,
                "text": text
            }
            
    except Exception as e:
        print(f"  12ft.io error: {e}")
    
    return None
