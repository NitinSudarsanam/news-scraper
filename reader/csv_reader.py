import csv

def read_sources(csv_path):
    sources = []
    with open(csv_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Strip whitespace around keys and values
            cleaned = {k.strip(): (v.strip() if isinstance(v, str) else v)
                       for k, v in row.items()}
            sources.append({
                "source": cleaned.get("source"),
                "url": cleaned.get("url")
            })
    return sources