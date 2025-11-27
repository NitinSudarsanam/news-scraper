import os
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from config import CSV_INPUT_PATH, OUTPUT_DIR, RATE_LIMIT_DELAY
from reader.csv_reader import read_sources
from pipeline.scrape_pipeline import extract_article
from utils.helpers import default_serializer

# ---------------------------
# Helper: write JSONL per article
# ---------------------------
def write_jsonl(path, item):
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(item, ensure_ascii=False, default=default_serializer) + "\n")

# ---------------------------
# Helper: load existing URLs to avoid duplicates
# ---------------------------
def load_existing_urls(jsonl_path):
    if not os.path.exists(jsonl_path):
        return set()
    urls = set()
    with open(jsonl_path, "r", encoding="utf-8") as f:
        for line in f:
            try:
                item = json.loads(line)
                if "url" in item:
                    urls.add(item["url"])
            except json.JSONDecodeError:
                continue
    return urls

# ---------------------------
# Scrape single article function for threads
# ---------------------------
def scrape_single(entry, existing_urls, output_path):
    source_name = entry["source"]
    url = entry["url"]

    if url in existing_urls:
        print(f"Skipping (already scraped): {url}")
        return None

    # Rate limiting
    time.sleep(RATE_LIMIT_DELAY)

    print(f"Scraping: {source_name} → {url}")
    article_data = extract_article(url)
    if article_data is None:
        print(f"  ❌ Failed to extract: {url}")
        return None

    row_to_write = {
        "source": source_name,
        "url": url,
        **article_data
    }

    # Write immediately and update existing URLs set
    write_jsonl(output_path, row_to_write)
    existing_urls.add(url)
    print(f"  ✅ Saved: {url}")
    return row_to_write

# ---------------------------
# Main function
# ---------------------------
def main(max_workers=5):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    output_path = os.path.join(OUTPUT_DIR, "articles.jsonl")

    sources = read_sources(CSV_INPUT_PATH)
    existing_urls = load_existing_urls(output_path)

    # Use ThreadPoolExecutor for concurrent scraping
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [
            executor.submit(scrape_single, entry, existing_urls, output_path)
            for entry in sources
        ]
        for future in as_completed(futures):
            # Ensures exceptions are raised if a thread fails
            try:
                future.result()
            except Exception as e:
                print(f"Thread error: {e}")

if __name__ == "__main__":
    main(max_workers=10)  # adjust threads as needed
