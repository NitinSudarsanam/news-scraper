# Bloomberg Scraping Guide

Bloomberg has aggressive bot detection and paywalls. Here are the best strategies:

## Recommended Approach (in order of success rate)

### 1. Google Cache (Best for Bloomberg)
The scraper now automatically tries Google Cache first. This often works for Bloomberg articles.

### 2. Archive Services
- archive.is often has Bloomberg articles
- Wayback Machine is a good fallback

### 3. 12ft.io
The scraper tries this automatically as well.

## Manual Alternatives

If automated scraping fails for Bloomberg:

### Option 1: Manual Archive Creation
1. Go to https://archive.is
2. Paste the Bloomberg URL
3. Wait for archive to be created
4. Use the archive URL in your sources.csv instead

### Option 2: Google Cache Manual
1. Search Google for: `cache:https://www.bloomberg.com/news/articles/...`
2. Copy the cached URL
3. Use that in your sources.csv

### Option 3: Playwright with Stealth
If you need real-time Bloomberg access:
1. Install playwright-stealth: `pip install playwright-stealth`
2. Enable `USE_JS_RENDERING = True` in config.py
3. The scraper will use browser automation

## Why Bloomberg is Difficult

- **Aggressive bot detection**: Cloudflare + custom detection
- **Hard paywall**: Requires subscription
- **CAPTCHA challenges**: Frequent for automated access
- **Rate limiting**: Very strict

## Best Practices

1. **Use archive services first** - Most reliable for Bloomberg
2. **Increase delays** - Set `RATE_LIMIT_DELAY = 3` or higher
3. **Reduce threads** - Use `max_workers=2` in main.py
4. **Check manually** - Some Bloomberg articles may require manual intervention
5. **Consider alternatives** - If you need many Bloomberg articles, consider their API or RSS feeds

## Current Scraper Behavior

When Bloomberg shows "Are you a robot?":
- ✅ Scraper detects this as bot detection page
- ✅ Automatically tries Google Cache
- ✅ Falls back to 12ft.io
- ✅ Falls back to archive services
- ✅ Skips saving the CAPTCHA page

## Example: Successful Bloomberg Scraping

```csv
source,url
Bloomberg (Archive),https://archive.is/[archive-id]
Bloomberg (Cache),https://webcache.googleusercontent.com/search?q=cache:https://www.bloomberg.com/...
```

## Legal Note

Bloomberg content is copyrighted. Use for research/educational purposes only and respect their terms of service.
