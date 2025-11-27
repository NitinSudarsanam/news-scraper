from newspaper import Article
import random
from config import USER_AGENTS

def extract_with_newspaper(url, user_agent=None):
    """
    Extract with newspaper3k using custom user agent
    """
    try:
        if user_agent is None:
            user_agent = random.choice(USER_AGENTS)
        
        article = Article(url, request_timeout=10)
        article.config.browser_user_agent = user_agent
        article.download()
        article.parse()
        return {
            "title": article.title,
            "text": article.text,
            "authors": article.authors,
            "publish_date": article.publish_date,
            "top_image": article.top_image,
        }
    except Exception as e:
        print(f"  Newspaper3k error: {e}")
        return None
