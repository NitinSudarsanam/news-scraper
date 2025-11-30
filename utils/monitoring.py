# monitor_progress.py
from pathlib import Path
import json

def monitor_progress(output_dir="output"):
    """Check scraping progress"""
    jsonl_files = Path(output_dir).glob("articles_*.jsonl")
    
    total_articles = 0
    total_files = 0
    
    for file in jsonl_files:
        with open(file) as f:
            count = sum(1 for _ in f)
            total_articles += count
            total_files += 1
            print(f"{file.name}: {count:,} articles")
    
    print(f"\nTotal: {total_articles:,} articles across {total_files} files")

if __name__ == "__main__":
    monitor_progress()