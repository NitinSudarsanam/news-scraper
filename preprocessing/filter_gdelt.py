# filter_and_prepare.py
import pandas as pd
import os
from pathlib import Path

def filter_us_articles(input_csv, output_csv):
    """
    Filter GDELT CSV for US-focused articles and convert to scraper format
    """
    print(f"Processing {input_csv}...")
    
    # Read the GDELT CSV
    df = pd.read_csv(input_csv)
    
    # Filter for US-focused articles (checking LocationsWithOffsets for '#US#')
    if 'LocationsWithOffsets' in df.columns:
        us_mask = df['LocationsWithOffsets'].str.contains('#US#', na=False, regex=False)
        df_us = df[us_mask]
    else:
        print(f"Warning: LocationsWithOffsets column not found in {input_csv}")
        df_us = df
    
    # Convert to scraper format (source, url)
    scraper_df = pd.DataFrame({
        'source': df_us['NewsOutlet'] if 'NewsOutlet' in df_us.columns else df_us['SourceCommonName'],
        'url': df_us['ArticleURL'] if 'ArticleURL' in df_us.columns else df_us['DocumentIdentifier']
    })
    
    # Remove duplicates and invalid URLs
    scraper_df = scraper_df.drop_duplicates(subset=['url'])
    scraper_df = scraper_df[scraper_df['url'].notna()]
    scraper_df = scraper_df[scraper_df['url'].str.startswith('http')]
    
    # Save to output
    scraper_df.to_csv(output_csv, index=False)
    print(f"Saved {len(scraper_df)} US-focused articles to {output_csv}")
    return len(scraper_df)

def batch_process_files(input_dir, output_dir):
    """
    Process all CSV files in input_dir and save filtered versions to output_dir
    """
    os.makedirs(output_dir, exist_ok=True)
    
    csv_files = sorted(Path(input_dir).glob('articles_data_*.csv'))
    total_articles = 0
    
    for i, csv_file in enumerate(csv_files):
        output_file = Path(output_dir) / f"sources_{i:03d}.csv"
        count = filter_us_articles(csv_file, output_file)
        total_articles += count
    
    print(f"\nTotal: {total_articles} US-focused articles across {len(csv_files)} files")

if __name__ == "__main__":
    batch_process_files(
        input_dir="articles_datasets_files",
        output_dir="filtered_sources"
    )