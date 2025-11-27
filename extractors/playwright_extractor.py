"""
JavaScript rendering extractor using Playwright
Requires: pip install playwright && playwright install
"""

def extract_with_playwright(url, timeout=30000):
    """
    Extract article using Playwright for JavaScript-heavy sites
    Returns dict with title and text if successful
    """
    try:
        from playwright.sync_api import sync_playwright
        from bs4 import BeautifulSoup
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            page = context.new_page()
            
            # Navigate and wait for content
            page.goto(url, timeout=timeout, wait_until="networkidle")
            
            # Wait a bit for dynamic content
            page.wait_for_timeout(2000)
            
            # Get rendered HTML
            html = page.content()
            
            browser.close()
            
            # Parse with BeautifulSoup
            soup = BeautifulSoup(html, "html.parser")
            
            # Remove unwanted elements
            for element in soup(["script", "style", "nav", "footer", "header", "aside"]):
                element.decompose()
            
            # Get title
            title = soup.find("title")
            title = title.get_text() if title else None
            
            # Get main content
            article = soup.find("article") or soup.find("main") or soup.find("body")
            text = article.get_text(" ", strip=True) if article else soup.get_text(" ", strip=True)
            
            print(f"  🎭 Playwright extraction successful")
            return {
                "title": title,
                "text": text
            }
            
    except ImportError:
        print(f"  ⚠️ Playwright not installed. Run: pip install playwright && playwright install")
        return None
    except Exception as e:
        print(f"  Playwright error: {e}")
        return None
