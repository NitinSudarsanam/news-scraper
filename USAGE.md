# News Scraper Usage Guide

Guide for scraping immigration articles from GDELT data.

## Quick Start

```bash
# 1. Setup
cd ~/Projects/news-scraper
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Filter GDELT data for US articles
python -m preprocessing.batch_prepare

# 3. Test on small sample
head -n 21 filtered_sources/sources_000.csv > test_sources.csv
python main.py --input test_sources.csv --output test.jsonl --workers 2

# 4. Run on full data
python main.py --input filtered_sources/sources_000.csv --output articles_000.jsonl --workers 10
```

---

## Workflow

```
GDELT CSVs → Filter US articles → Scrape → JSONL output
(raw data)    (preprocessing)      (main)   (structured)
```

**Key directories:**
- `articles_datasets_files/` - Raw GDELT CSV files (input)
- `filtered_sources/` - Filtered CSVs ready for scraping (intermediate)
- `output/` - Scraped article JSONL files (output)

---

## Step 1: Prepare Data

Place GDELT CSV exports in `articles_datasets_files/`:
```bash
ls articles_datasets_files/
# Should show: articles_data_000000000000.csv, articles_data_000000000001.csv, etc.
```

Run filtering:
```bash
python -m preprocessing.batch_prepare
```

This filters for US-focused articles (`#US#` in LocationsWithOffsets) and converts to scraper format.

Output: `filtered_sources/sources_XXX.csv` files

---

## Step 2: Scrape Articles

### Single File
```bash
python main.py \
  --input filtered_sources/sources_000.csv \
  --output articles_000.jsonl \
  --workers 10
```

Parameters:
- `--input` - CSV file to scrape
- `--output` - Output filename (saved to `output/`)
- `--workers` - Concurrent threads (recommended: 5-15)

### Batch Processing
```bash
# Process files 0-5
python scripts/batch_scraper.py --start 0 --end 5 --workers 10
```

Parameters:
- `--start` - First file index (inclusive)
- `--end` - Last file index (exclusive)
- `--workers` - Threads per file

---

## Distributed Scraping

Split work across multiple lab machines for faster processing.

### Setup Each Machine

```bash
# 1. SSH to machine
ssh username@lab-machine-1

# 2. Navigate and activate
cd ~/Projects/news-scraper
source venv/bin/activate

# 3. Sync filtered_sources/ directory (first time only)
# Option A: From Box/shared storage
cp -r /path/to/box/shared/filtered_sources/ ./

# Option B: From another machine via rsync
rsync -avz username@main-machine:~/Projects/news-scraper/filtered_sources/ ./filtered_sources/
```

### Run on Each Machine

Configure file ranges in `scripts/distributed/machineX.env`:
```bash
# scripts/distributed/machine1.env
MACHINE_ID="lab-machine-1"
START_FILE=0
END_FILE=25
WORKERS=10
```

Run scraper:
```bash
# Machine 1
./scripts/run_scraper.sh machine1

# Machine 2
./scripts/run_scraper.sh machine2

# etc.
```

### Collect Results

```bash
# On main machine, collect from others
rsync -avz username@machine-2:~/Projects/news-scraper/output/ ./output/
rsync -avz username@machine-3:~/Projects/news-scraper/output/ ./output/
rsync -avz username@machine-4:~/Projects/news-scraper/output/ ./output/
```

---

## Monitoring

```bash
# Check progress
python -m utils.monitoring

# Real-time monitoring (updates every 10 seconds)
watch -n 10 'python -m utils.monitoring'

# Count articles in one file
wc -l output/articles_000.jsonl

# View one article
head -n 1 output/articles_000.jsonl | python -m json.tool
```

---

## Output Format

Each line in JSONL files is one article:

```json
{
  "source": "huffpost.com",
  "url": "https://www.huffpost.com/entry/...",
  "title": "Article Title",
  "header": "Article subtitle",
  "text": "Full article text...",
  "authors": ["Author Name"],
  "publish_date": "2023-05-04T09:12:04+00:00"
}
```

---

## Troubleshooting

### Missing modules
```bash
source venv/bin/activate
pip install pandas
pip install -r requirements.txt
```

### Python 2.7 syntax errors
```bash
# Always use Python 3
python3 -m venv venv
source venv/bin/activate
```

### Rate limiting
Edit `config.py`:
```python
RATE_LIMIT_DELAY = 3  # Increase delay
```
Reduce workers:
```bash
python main.py --input ... --output ... --workers 5
```

### Resume after interruption
Re-run same command - scraper skips already-scraped URLs automatically.

### Extraction failures
Some sites (Bloomberg, WSJ) have strong anti-scraping. Expected behavior:
- Scraper tries multiple methods (Trafilatura, Google Cache, archive.is)
- Skips if all fail
- Errors like "Document is empty" are non-fatal

---


## Common Commands

```bash
# Activate environment
source venv/bin/activate

# Filter GDELT data
python -m preprocessing.batch_prepare

# Test scraper
head -n 21 filtered_sources/sources_000.csv > test.csv
python main.py --input test.csv --output test.jsonl --workers 2

# Scrape single file
python main.py --input filtered_sources/sources_000.csv --output articles_000.jsonl --workers 10

# Batch scrape multiple files
python scripts/batch_scraper.py --start 0 --end 5 --workers 10

# Monitor progress
python -m utils.monitoring

# Count results
wc -l output/*.jsonl
```

---

## File Organization

```
news-scraper/
├── config.py                  # Configuration settings
├── main.py                    # Main scraper script
├── requirements.txt           # Python dependencies
├── preprocessing/             # GDELT filtering scripts
│   ├── filter_gdelt.py
│   └── batch_prepare.py
├── scripts/                   # Automation scripts
│   ├── batch_scraper.py
│   ├── run_scraper.sh
│   └── distributed/           # Machine configs
├── extractors/                # Article extraction methods
├── articles_datasets_files/   # Raw GDELT CSVs (input)
├── filtered_sources/          # Filtered CSVs (intermediate)
└── output/                    # Scraped JSONL files (output)
```