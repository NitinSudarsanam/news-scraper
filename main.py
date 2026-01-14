#!/usr/bin/env python3
# main.py
import os
import json
import time
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from config import OUTPUT_DIR, RATE_LIMIT_DELAY
from reader.csv_reader import read_sources
from pipeline.scrape_pipeline import extract_article
from utils.helpers import default_serializer

def write_jsonl(path, item):
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(item, ensure_ascii=False, default=default_serializer) + "\n")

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

def scrape_single(entry, existing_urls, output_path):
    source_name = entry["source"]
    url = entry["url"]

    if url in existing_urls:
        print(f"Skipping (already scraped): {url}")
        return {"status": "skipped"}

    time.sleep(RATE_LIMIT_DELAY)

    print(f"Scraping: {source_name} → {url}")
    article_data = extract_article(url)
    if article_data is None:
        print(f"  Failed to extract: {url}")
        failed_path = output_path.replace('.jsonl', '.failed')
        write_jsonl(failed_path, {
            "source": source_name,
            "url": url,
            "timestamp": time.time()
        })
        return {"status": "failed"}

    row_to_write = {
        "source": source_name,
        "url": url,
        **article_data
    }

    write_jsonl(output_path, row_to_write)
    existing_urls.add(url)
    print(f"  Saved: {url}")
    return {"status": "success"}

def main(csv_input_path, output_file, max_workers=5):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    output_path = os.path.join(OUTPUT_DIR, output_file)

    sources = read_sources(csv_input_path)
    existing_urls = load_existing_urls(output_path)

    print(f"Processing {len(sources)} articles from {csv_input_path}")
    print(f"Output: {output_path}")
    print(f"Skipping {len(existing_urls)} already scraped URLs")
    
    stats = {"success": 0, "failed": 0, "skipped": 0}

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [
            executor.submit(scrape_single, entry, existing_urls, output_path)
            for entry in sources
        ]
        for future in as_completed(futures):
            try:
                result = future.result()
                if result:
                    stats[result["status"]] += 1
            except Exception as e:
                print(f"Thread error: {e}")
                stats["failed"] += 1
                
    print(f"\n{'='*50}")
    print(f"summary for {output_file}")
    print(f"{'='*50}")
    print(f"Success:  {stats['success']:,}")
    print(f"Failed:   {stats['failed']:,}")
    print(f"Skipped:  {stats['skipped']:,}")
    print(f"Success rate: {stats['success']/(stats['success']+stats['failed'])*100:.1f}%")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Scrape news articles from CSV')
    parser.add_argument('--input', '-i', 
                       default='./sources.csv',
                       help='Input CSV file path')
    parser.add_argument('--output', '-o',
                       default='articles.jsonl',
                       help='Output JSONL filename')
    parser.add_argument('--workers', '-w',
                       type=int, default=5,
                       help='Number of concurrent workers')
    
    args = parser.parse_args()
    main(args.input, args.output, args.workers)