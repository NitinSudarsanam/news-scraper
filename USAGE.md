# News Scraper Usage Guide

Guide for scraping immigration articles from GDELT data.

## Quick Start
```bash
# 1. Setup
cd ~/Projects/news-scraper
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install pandas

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

Place GDELT CSV exports in `articles_datasets_files/` and run filtering:
```bash
python -m preprocessing.batch_prepare
```

This filters for US-focused articles (`#US#` in LocationsWithOffsets) and creates `filtered_sources/sources_XXX.csv` files.

---

## Step 2: Scrape Articles

### Single File
```bash
python main.py \
  --input filtered_sources/sources_000.csv \
  --output articles_000.jsonl \
  --workers 10
```

### Batch Processing
```bash
python scripts/batch_scraper.py --start 0 --end 5 --workers 10
```

---

## Distributed Scraping on Lab Machines

Lab machines share home directories via NFS, so setup only needs to be done once.

### One-Time Setup
```bash
# On any lab machine
cd ~/Projects/news-scraper
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install pandas

# Make script executable
chmod +x scripts/run_scraper.sh

# Run preprocessing (only needed once)
python -m preprocessing.batch_prepare
```

### Configure Machine Ranges

Edit `.env` files for each machine in `scripts/distributed/`:

**scripts/distributed/childrenite.env:**
```bash
MACHINE_ID="childrenite"
START_FILE=0
END_FILE=10
WORKERS=10
```

**scripts/distributed/chocapic.env:**
```bash
MACHINE_ID="chocapic"
START_FILE=10
END_FILE=20
WORKERS=10
```

### Run on Each Machine

**On childrenite:**
```bash
ssh username@childrenite
cd ~/Projects/news-scraper
screen -S scraper
./scripts/run_scraper.sh childrenite
# Press Ctrl+A then D to detach
exit
```

**On chocapic:**
```bash
ssh username@chocapic
cd ~/Projects/news-scraper
screen -S scraper
./scripts/run_scraper.sh chocapic
# Press Ctrl+A then D to detach
exit
```

### Check Progress

Since machines share NFS, check progress from any machine:
```bash
ssh username@childrenite
cd ~/Projects/news-scraper
source venv/bin/activate
python -m utils.monitoring
```

Or reattach to see live scraping:
```bash
screen -r scraper
# Press Ctrl+A then D to detach again
```

### Collect Results

No need to sync between machines - all output is already in the shared `output/` directory.

---

## Screen Commands
```bash
# Create new screen session
screen -S scraper

# Detach from screen (keeps running)
# Press: Ctrl+A then D

# List screen sessions
screen -ls

# Reattach to session
screen -r scraper

# Kill session (stop scraper)
screen -r scraper
# Press Ctrl+C, then type: exit
```

---

## Monitoring
```bash
# Check progress
python -m utils.monitoring

# Watch real-time (updates every 10 seconds)
watch -n 10 'python -m utils.monitoring'

# Count articles
wc -l output/articles_*.jsonl

# View one article
head -n 1 output/articles_000.jsonl | python -m json.tool
```

---

## Output Format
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
```

### Python 2.7 errors
```bash
python3 -m venv venv
source venv/bin/activate
```

### Rate limiting
Edit `config.py`:
```python
RATE_LIMIT_DELAY = 3
```

### Resume after interruption
Just re-run - scraper skips already-scraped URLs.

### Check if scraper is running
```bash
ps aux | grep batch_scraper
screen -ls
```

---

## File Organization
```
news-scraper/
├── config.py
├── main.py
├── requirements.txt
├── preprocessing/
│   ├── filter_gdelt.py
│   └── batch_prepare.py
├── scripts/
│   ├── batch_scraper.py
│   ├── run_scraper.sh
│   └── distributed/
│       ├── childrenite.env
│       └── chocapic.env
├── extractors/
├── articles_datasets_files/
├── filtered_sources/
└── output/
```