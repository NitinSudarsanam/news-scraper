import os

OUTPUT_DIR = "./output"
CSV_INPUT_PATH = os.getenv("CSV_INPUT", "./sources.csv")  # Allow env override
USE_JSONL = True  # set to False for a .json file

# Paywall bypass settings
USE_ARCHIVE_FALLBACK = True  # Try archive.is and Wayback Machine
USE_JS_RENDERING = True  # Set to True to use Playwright (requires: pip install playwright && playwright install)
MAX_RETRIES = 3
RETRY_DELAY = 2  # seconds
RATE_LIMIT_DELAY = 1  # seconds between requests

# User agents for rotation (includes crawler bots that bypass some paywalls)
USER_AGENTS = [
    # Google bot (some sites allow crawler access)
    "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
    # Facebook bot
    "facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)",
    # Chrome
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    # Firefox
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    # Safari
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_1) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
]