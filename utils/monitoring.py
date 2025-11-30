# utils/monitoring.py
"""
Monitor scraping progress across output files
Usage: python -m utils.monitoring
"""
from pathlib import Path
import json
from collections import defaultdict


def monitor_progress(output_dir="output"):
    """Check scraping progress"""
    jsonl_files = sorted(Path(output_dir).glob("articles_*.jsonl"))

    if not jsonl_files:
        print(f"    No output files found in {output_dir}/")
        return

    total_articles = 0
    total_files = 0
    source_counts = defaultdict(int)

    for file in jsonl_files:
        with open(file) as f:
            count = 0
            for line in f:
                count += 1
                try:
                    item = json.loads(line)
                    source = item.get("source", "Unknown")
                    source_counts[source] += 1
                except json.JSONDecodeError:
                    continue

            total_articles += count
            total_files += 1
            print(f"    {file.name}: {count:,} articles")

    print(f"    Total: {total_articles:,} articles across {total_files} files")

    print(f"\n  Top sources:")
    for source, count in sorted(
        source_counts.items(), key=lambda x: x[1], reverse=True
    )[:10]:
        print(f"  {source}: {count:,}")


if __name__ == "__main__":
    monitor_progress()
