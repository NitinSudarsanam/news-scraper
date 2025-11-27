import trafilatura
import random
from config import USER_AGENTS

def extract_with_trafilatura(url, user_agent=None):
    """
    Extract with trafilatura using custom user agent
    """
    if user_agent is None:
        user_agent = random.choice(USER_AGENTS)
    
    config = trafilatura.settings.use_config()
    config.set("DEFAULT", "USER_AGENTS", user_agent)
    
    downloaded = trafilatura.fetch_url(url, config=config)
    if downloaded is None:
        return None

    data = trafilatura.extract(downloaded,
                               include_comments=False,
                               include_links=False,
                               no_fallback=True,
                               output_format="json")
    return data  # dict with 'title', 'text', 'author', 'date', etc.