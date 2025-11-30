# preprocessing/batch_prepare.py
"""
Process all GDELT CSV files in batch
Filters for US-focused articles and converts to scraper format
Usage: python -m preprocessing.batch_prepare
"""
import os
from pathlib import Path
from preprocessing.filter_gdelt import filter_us_articles

def batch_process_all_files(input_dir="articles_datasets_files", output_dir="filtered_sources"):
    """
    Process all CSV files in input_dir and save filtered versions to output_dir
    """
    os.makedirs(output_dir, exist_ok=True)
    
    csv_files = sorted(Path(input_dir).glob('articles_data_*.csv'))
    total_articles = 0
    
    print(f"Found {len(csv_files)} GDELT CSV files to process")
    
    for i, csv_file in enumerate(csv_files):
        output_file = Path(output_dir) / f"sources_{i:03d}.csv"
        print(f"\n[{i+1}/{len(csv_files)}] Processing {csv_file.name}...")
        count = filter_us_articles(csv_file, output_file)
        total_articles += count
    
    print(f"\nTotal: {total_articles:,} US-focused articles across {len(csv_files)} files")
    print(f"    Output saved to: {output_dir}/")

if __name__ == "__main__":
    batch_process_all_files()