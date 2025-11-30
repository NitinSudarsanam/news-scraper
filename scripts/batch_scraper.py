# src/scripts/batch_scraper.py
import subprocess
import argparse
from pathlib import Path
import os
import sys

def run_batch_scraping(source_dir, output_dir, start_file=0, end_file=None, workers=5):
    """
    Run scraper on multiple source files
    """
    # Get the project root directory (2 levels up from this script)
    project_root = Path(__file__).parent.parent.parent
    os.chdir(project_root)
    
    os.makedirs(output_dir, exist_ok=True)
    
    source_files = sorted(Path(source_dir).glob('sources_*.csv'))
    
    if end_file is None:
        end_file = len(source_files)
    
    source_files = source_files[start_file:end_file]
    
    print(f"Starting batch scraping for files {start_file} to {end_file-1}")
    print(f"{len(source_files)} files to process")
    print(f"Working directory: {project_root}")
    
    for i, source_file in enumerate(source_files):
        file_num = int(source_file.stem.split('_')[-1])
        output_file = f"articles_{file_num:03d}.jsonl"
        
        print(f"Processing file {i+1}/{len(source_files)}: {source_file.name}")
        
        cmd = [
            sys.executable,  # Use the current Python interpreter
            'main.py',
            '--input', str(source_file),
            '--output', output_file,
            '--workers', str(workers)
        ]
        
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as e:
            print(f"Error processing {source_file.name}: {e}")
            continue
    
    print(f"\nBatch scraping complete!")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Batch scrape multiple source files')
    parser.add_argument('--source-dir', '-s',
                       default='filtered_sources',
                       help='Directory containing source CSV files')
    parser.add_argument('--output-dir', '-o',
                       default='output',
                       help='Output directory for JSONL files')
    parser.add_argument('--start', type=int, default=0,
                       help='Start file index')
    parser.add_argument('--end', type=int, default=None,
                       help='End file index (exclusive)')
    parser.add_argument('--workers', '-w', type=int, default=5,
                       help='Number of concurrent workers per file')
    
    args = parser.parse_args()
    run_batch_scraping(args.source_dir, args.output_dir, 
                      args.start, args.end, args.workers)