import json

with open('web/database.json', 'r', encoding='utf-8') as f:
    db = json.load(f)

tilapia_curves = [c for c in db if 'tilapia' in c.get('species_common', '').lower()]
tilapia_papers = set(c.get('source_doi', '') for c in tilapia_curves)

print(f"Total Tilapia curves: {len(tilapia_curves)}")
print(f"Unique Tilapia papers: {len(tilapia_papers)}")
