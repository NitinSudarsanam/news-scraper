import requests
import time
from bs4 import BeautifulSoup

def extract_from_archive_is(url, timeout=15):
    """
    Try to fetch article from archive.is
    Returns HTML content if found, None otherwise
    """
    try:
        # Search for existing archive
        search_url = f"https://archive.is/{url}"
        response = requests.get(search_url, timeout=timeout, allow_redirects=True)
        
        if response.status_code == 200 and "archive.is" in response.url:
            print(f"  📦 Found archive.is version")
            return response.text
        
        # If not found, try to create new archive (may take time)
        submit_url = "https://archive.is/submit/"
        data = {"url": url}
        response = requests.post(submit_url, data=data, timeout=timeout, allow_redirects=True)
        
        if response.status_code == 200:
            print(f"  📦 Created new archive.is version")
            return response.text
            
    except Exception as e:
        print(f"  Archive.is error: {e}")
    
    return None

def extract_from_wayback(url, timeout=15):
    """
    Try to fetch article from Wayback Machine (archive.org)
    Returns HTML content if found, None otherwise
    """
    try:
        # Get latest snapshot
        api_url = f"https://archive.org/wayback/available?url={url}"
        response = requests.get(api_url, timeout=timeout)
        
        if response.status_code == 200:
            data = response.json()
            if data.get("archived_snapshots", {}).get("closest", {}).get("available"):
                snapshot_url = data["archived_snapshots"]["closest"]["url"]
                print(f"  📦 Found Wayback Machine version")
                
                snapshot_response = requests.get(snapshot_url, timeout=timeout)
                if snapshot_response.status_code == 200:
                    return snapshot_response.text
                    
    except Exception as e:
        print(f"  Wayback Machine error: {e}")
    
    return None

def extract_with_archive_services(url):
    """
    Try both archive services and extract text
    Returns dict with title and text if successful
    """
    # Try archive.is first (usually faster)
    html = extract_from_archive_is(url)
    
    # Fallback to Wayback Machine
    if not html:
        html = extract_from_wayback(url)
    
    if html:
        try:
            soup = BeautifulSoup(html, "html.parser")
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            # Get title
            title = soup.find("title")
            title = title.get_text() if title else None
            
            # Get main content (try common article tags)
            article = soup.find("article") or soup.find("main") or soup.find("body")
            text = article.get_text(" ", strip=True) if article else soup.get_text(" ", strip=True)
            
            return {
                "title": title,
                "text": text
            }
        except Exception as e:
            print(f"  Archive parsing error: {e}")
    
    return None
