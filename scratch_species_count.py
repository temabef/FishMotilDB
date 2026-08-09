import json
from collections import Counter

with open('web/database.json', 'r', encoding='utf-8') as f:
    db = json.load(f)

species = [c.get('species_common', 'Unknown') for c in db]
species_counts = Counter(species)

print("--- SPECIES COUNTS ---")
for sp, count in species_counts.most_common():
    print(f"{sp}: {count}")
