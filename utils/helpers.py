from datetime import datetime

def default_serializer(obj):
    """
    JSON serializer for objects not serializable by default json code
    """
    if isinstance(obj, datetime):
        return obj.isoformat()
    return str(obj)

def clean_text(text):
    if not text:
        return ""
    return " ".join(text.split())  # collapse whitespace


def is_bot_detection_page(title, text):
    """
    Check if the extracted content is a bot detection/CAPTCHA page
    Returns True if it's likely a bot detection page
    """
    if not text:
        return False
    
    text_lower = text.lower()
    title_lower = (title or "").lower()
    
    # Common bot detection indicators
    bot_indicators = [
        "are you a robot",
        "unusual activity",
        "verify you're human",
        "captcha",
        "access denied",
        "cloudflare",
        "please verify",
        "security check",
        "bot detection",
        "automated access",
    ]
    
    # Check if text is suspiciously short (likely not an article)
    if len(text) < 200:
        for indicator in bot_indicators:
            if indicator in text_lower or indicator in title_lower:
                return True
    
    return False
