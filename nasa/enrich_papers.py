import os
import time
import json
import re
import pandas as pd
import requests
import xml.etree.ElementTree as ET
from tqdm import tqdm
from typing import Optional, Dict, List

# ---------------------------------
# Helper functions
# ---------------------------------

def extract_pmcid(link: str) -> Optional[str]:
    """Extract PMCID from a PubMed Central link or text containing 'PMC<digits>'."""
    if not isinstance(link, str):
        return None
    match = re.search(r"PMC\d+", link)
    return match.group(0) if match else None


def _text_from_element(el: Optional[ET.Element]) -> str:
    if el is None:
        return ""
    return "".join(el.itertext()).strip()


def _first_year(root: ET.Element) -> Optional[int]:
    """Try to find a reasonable publication year from several possible locations."""
    # Prefer specific pub types if present
    for pub_type in ("ppub", "epub", "epub-ppub"):
        el = root.find(f".//pub-date[@pub-type='{pub_type}']/year")
        if el is not None and el.text and el.text.isdigit():
            return int(el.text)
    # Fallback: any year under pub-date
    for el in root.findall(".//pub-date/year"):
        if el is not None and el.text and el.text.isdigit():
            return int(el.text)
    return None

def sanitize_text(s: str) -> str:
    """Normalize text to avoid unusual line terminators and invisible marks.

    - Replace U+2028 (Line Separator) and U+2029 (Paragraph Separator) with '\n'.
    - Normalize CRLF/CR to LF.
    - Replace non-breaking space with regular space.
    - Strip BiDi marks (U+200E/U+200F/U+202A–U+202E).
    - Collapse excessive blank lines.
    """
    if not s:
        return ""
    # Ensure string type
    if not isinstance(s, str):
        s = str(s)
    s = s.replace("\u2028", "\n").replace("\u2029", "\n")
    s = s.replace("\r\n", "\n").replace("\r", "\n")
    s = s.replace("\u00A0", " ")
    # Remove BiDi/invisible direction marks
    s = re.sub(r"[\u200E\u200F\u202A-\u202E]", "", s)
    # Trim trailing spaces before newlines
    s = re.sub(r"[ \t]+\n", "\n", s)
    # Collapse 3+ newlines to max 2
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()

def fetch_metadata(pmcid: str, api_key: Optional[str] = None, session: Optional[requests.Session] = None) -> Dict:
    """Fetch metadata from NCBI Entrez E-utilities using PMCID via efetch (db=pmc)."""
    if not pmcid:
        return {}

    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
    params = {
        "db": "pmc",
        "id": pmcid,
        "retmode": "xml",
    }
    if api_key:
        params["api_key"] = api_key

    sess = session or requests.Session()

    # Simple retry with backoff
    backoff = 1.0
    for attempt in range(4):
        try:
            resp = sess.get(url, params=params, timeout=20)
            # Handle rate or transient errors
            if resp.status_code in (429, 500, 502, 503, 504):
                raise requests.HTTPError(f"HTTP {resp.status_code}")
            resp.raise_for_status()

            root = ET.fromstring(resp.text)

            article_meta = root.find(".//article-meta")
            if article_meta is None:
                return {}

            # Title
            title_el = article_meta.find(".//title-group/article-title")
            title = sanitize_text(_text_from_element(title_el))

            # Abstract (sometimes multiple sections)
            abstract_texts: List[str] = []
            for abs_el in article_meta.findall(".//abstract"):
                abstract_texts.append(_text_from_element(abs_el))
            abstract = sanitize_text("\n\n".join([t for t in abstract_texts if t]))

            # Year
            year = _first_year(article_meta) or _first_year(root)

            # Journal
            journal_el = root.find(".//journal-title")
            journal = sanitize_text(_text_from_element(journal_el))

            # Authors
            authors: List[str] = []
            for contrib in article_meta.findall(".//contrib[@contrib-type='author']"):
                surname = contrib.findtext("name/surname")
                given = contrib.findtext("name/given-names")
                collab = contrib.findtext("collab")
                if surname and given:
                    authors.append(f"{given} {surname}")
                elif collab:
                    authors.append(collab)
            authors = [sanitize_text(a) for a in authors]

            return {
                "pmcid": pmcid,
                "title": title,
                "abstract": abstract,
                "year": year,
                "journal": journal,
                "authors": authors,
            }
        except Exception:
            if attempt == 3:
                return {}
            time.sleep(backoff)
            backoff *= 2
    return {}


def classify_organism(text: str) -> str:
    """Rule-based organism classifier from title+abstract."""
    t = (text or "").lower()
    # mouse
    if any(k in t for k in ["mouse", "mice", "murine"]):
        return "mouse"
    # human
    if any(k in t for k in ["human", "patient", "patients", "astronaut", "astronauts"]):
        return "human"
    # plant
    if any(k in t for k in [
        "arabidopsis", "plant", "seedling", "leaf", "leaves", "root", "roots",
        "zea mays", "maize", "corn", "oryza sativa", "rice", "wheat", "soybean",
        "populus", "poplar", "glycine max"
    ]):
        return "plant"
    # microbe
    if any(k in t for k in [
        "bacteria", "bacterium", "e.coli", "e coli", "yeast", "microbe", "microbial",
        "candida", "bacillus", "lactobacillus", "saccharomyces", "fungi", "fungus",
        "staphylococcus", "pseudomonas", "escherichia coli"
    ]):
        return "microbe"
    return "other"


def find_csv_path(candidates: List[str]) -> str:
    for name in candidates:
        if os.path.exists(name):
            return name
    # Try case-insensitive search within CWD
    files = {f.lower(): f for f in os.listdir('.') if os.path.isfile(f)}
    for name in candidates:
        if name.lower() in files:
            return files[name.lower()]
    raise FileNotFoundError(
        "Could not find CSV. Expected one of: " + ", ".join(candidates)
    )


# ---------------------------------
# Main process
# ---------------------------------

def main():
    # Identify CSV path (support both plural and singular filename variants)
    csv_candidates = [
        "SB_publications_PMC.csv",  # plural
        "SB_publication_PMC.csv",   # singular (found in your folder)
    ]

    try:
        csv_path = find_csv_path(csv_candidates)
    except FileNotFoundError as e:
        print(str(e))
        return

    # Load CSV with a fallback encoding
    try:
        df = pd.read_csv(csv_path)
    except UnicodeDecodeError:
        df = pd.read_csv(csv_path, encoding="latin-1")

    # Optional NCBI API key for higher rate limits (10 req/s vs 3 req/s)
    api_key = os.environ.get("NCBI_API_KEY")
    polite_delay = 0.12 if api_key else 0.34  # ~10/s with key, ~3/s without

    # Ensure required columns exist
    for col in ("Title", "Link"):
        if col not in df.columns:
            raise ValueError(f"CSV is missing required column: {col}")

    # Drop duplicated links to avoid redundant fetches
    df = df.drop_duplicates(subset=["Link"]).reset_index(drop=True)

    sess = requests.Session()

    enriched: List[Dict] = []
    failures = 0

    for _, row in tqdm(df.iterrows(), total=len(df), desc="Enriching"):
        title = str(row.get("Title", "") or "").strip()
        link = str(row.get("Link", "") or "").strip()
        pmcid = extract_pmcid(link)

        if not pmcid:
            # Skip rows without a valid PMCID
            failures += 1
            continue

        meta = fetch_metadata(pmcid, api_key=api_key, session=sess)
        time.sleep(polite_delay)  # Be nice to NCBI

        if not meta:
            failures += 1
            continue

        organism = classify_organism(f"{meta.get('title', '')} {meta.get('abstract', '')}")

        enriched.append({
            "pmcid": pmcid,
            "title": sanitize_text(meta.get("title", title)),
            "abstract": sanitize_text(meta.get("abstract", "")),
            "year": meta.get("year"),
            "journal": sanitize_text(meta.get("journal", "")),
            "authors": [sanitize_text(a) for a in meta.get("authors", [])],
            "organism": organism,
            "link": link,
        })

    # Save to JSON
    out_path = "enriched_papers.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(enriched, f, indent=2, ensure_ascii=False)

    print(f"Saved {len(enriched)} enriched papers to {out_path}. Failures: {failures}.")


if __name__ == "__main__":
    main()
