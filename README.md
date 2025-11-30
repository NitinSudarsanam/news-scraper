# News Scraper with Paywall Bypass

A robust news scraping pipeline with multiple extraction strategies and paywall bypass capabilities.

## Features

### Paywall Bypass Techniques
- **User-agent rotation**: Mimics different browsers and crawler bots (Google, Facebook)
- **Google Cache**: Fetches cached versions from Google
- **12ft.io**: Uses paywall bypass service
- **Archive services**: Falls back to archive.is and Wayback Machine
- **JavaScript rendering**: Optional Playwright support for dynamic content
- **Bot detection filtering**: Automatically detects and skips CAPTCHA pages
- **Retry logic**: Exponential backoff with user-agent rotation
- **Rate limiting**: Prevents IP blocks

### Extraction Methods (in order)
1. **Trafilatura** - Primary extractor for clean article text
2. **Readability** - Fallback for title/header extraction
3. **Newspaper3k** - Metadata extraction (authors, publish date)
4. **Google Cache** - Cached version from Google
5. **12ft.io** - Paywall bypass service
6. **Archive services** - archive.is and Wayback Machine
7. **Playwright** - JavaScript rendering (optional)

## Installation

```bash
# Basic dependencies
pip install trafilatura newspaper3k readability-lxml beautifulsoup4 requests

# Optional: For JavaScript rendering (recommended for paywalled sites)
pip install playwright
playwright install
```

## Configuration

Edit `config.py` to customize:

```python
# Enable/disable archive fallback
USE_ARCHIVE_FALLBACK = True

# Enable JavaScript rendering (requires Playwright)
USE_JS_RENDERING = False

# Retry settings
MAX_RETRIES = 3
RETRY_DELAY = 2  # seconds

# Rate limiting (seconds between requests)
RATE_LIMIT_DELAY = 1
```

## Usage

1. Add URLs to `sources.csv`:
```csv
source,url
CNN,https://www.cnn.com/article-url
NYTimes,https://www.nytimes.com/article-url
```

2. Run the scraper:
```bash
python main.py
```

3. Results are saved to `output/articles.jsonl`

## How It Works

### Extraction Pipeline
1. Tries standard extractors (Trafilatura, Readability, Newspaper3k) with retry logic and user-agent rotation
2. If extraction fails or bot detection detected, tries Google Cache
3. If still failing, tries 12ft.io paywall bypass service
4. If still failing, tries archive.is and Wayback Machine
5. If still failing and enabled, uses Playwright for JavaScript rendering
6. Filters out bot detection/CAPTCHA pages automatically
7. Combines results from multiple extractors for best coverage

### Paywall Bypass Strategy
- **Google/Facebook bot user-agents**: Some sites allow crawler access
- **Google Cache**: Often has full articles without paywalls
- **12ft.io**: Dedicated paywall bypass service
- **Archive services**: Often have cached versions without paywalls
- **JavaScript rendering**: Bypasses client-side paywalls
- **Retry with different user-agents**: Increases success rate
- **Bot detection filtering**: Skips CAPTCHA pages and retries with alternative methods

## Output Format

Each article is saved as a JSON line with:
```json
{
  "source": "CNN",
  "url": "https://...",
  "title": "Article Title",
  "header": "Article description/subtitle",
  "text": "Full article text...",
  "authors": ["Author Name"],
  "publish_date": "2025-11-18T10:00:00"
}
```

## Tips for Better Results

1. **Enable archive fallback** for paywalled sites (already enabled by default)
2. **Use Playwright** for JavaScript-heavy sites (set `USE_JS_RENDERING = True`)
3. **Adjust rate limiting** if getting blocked (increase `RATE_LIMIT_DELAY`)
4. **Lower thread count** if experiencing issues (change `max_workers` in `main.py`)
5. **Check output regularly** - some sites may require manual intervention

## Troubleshooting

### Getting blocked?
- Increase `RATE_LIMIT_DELAY` in config.py
- Reduce `max_workers` in main.py
- Enable `USE_ARCHIVE_FALLBACK` (already on by default)

### Extraction failing?
- Enable `USE_JS_RENDERING` for JavaScript-heavy sites
- Check if site requires login (not supported)
- Try adding the URL to archive.is manually first

### Playwright errors?
```bash
pip install playwright
playwright install chromium
```

## Legal Notice

This tool is for research and educational purposes. Always:
- Respect robots.txt
- Follow website terms of service
- Use rate limiting to avoid overloading servers
- Consider the legal implications of bypassing paywalls in your jurisdiction

---

## Directory Structure

- `extractors/` - Article extraction methods (Trafilatura, Newspaper3k, etc.)
- `pipeline/` - Main scraping pipeline logic
- `reader/` - CSV file reading utilities
- `utils/` - Helper functions and monitoring tools
- `preprocessing/` - GDELT data filtering and preparation
- `scripts/` - Automation scripts for batch processing and distribution
- `articles_datasets_files/` - Raw GDELT CSV exports (not in git)
- `filtered_sources/` - Filtered US-focused articles ready for scraping
- `output/` - Scraped article JSONL files

## Workflow

1. **Prepare data**: `python -m preprocessing.batch_prepare`
2. **Run scraper**: `python main.py --input filtered_sources/sources_000.csv`
3. **Batch scraping**: `python scripts/batch_scraper.py --start 0 --end 25`
4. **Monitor progress**: `python -m utils.monitoring`