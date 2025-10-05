import json

# Load enriched papers
with open('enriched_papers.json', 'r', encoding='utf-8') as f:
    papers = json.load(f)

# Find papers without abstracts
no_abstract = [p for p in papers if not p.get('abstract', '').strip()]

print(f"Total papers: {len(papers)}")
print(f"Papers without abstract: {len(no_abstract)}\n")

if no_abstract:
    print("Papers missing abstracts:")
    for p in no_abstract:
        pmcid = p.get('pmcid', 'Unknown')
        title = p.get('title', 'No title')[:80]
        print(f"  - {pmcid}: {title}...")
else:
    print("✅ All papers have abstracts!")
