import os
import json
import sys
from typing import List, Dict

import firebase_admin
from firebase_admin import credentials, firestore
from tqdm import tqdm


def load_service_account(path: str = "serviceAccountKey.json") -> None:
    if not os.path.exists(path):
        print(f"Missing Firebase service account key: {path}")
        print("Download from Firebase Console → Project Settings → Service Accounts, and save here as 'serviceAccountKey.json'.")
        sys.exit(1)
    cred = credentials.Certificate(path)
    firebase_admin.initialize_app(cred)


def load_papers(json_path: str = "enriched_papers.json") -> List[Dict]:
    if not os.path.exists(json_path):
        print(f"Missing enriched dataset: {json_path}")
        print("Run 'python enrich_papers.py' first to generate it.")
        sys.exit(1)
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        print("Invalid JSON format: expected a list of papers")
        sys.exit(1)
    return data


def get_firestore_client() -> object:
    """Return Firestore client using Firebase Admin SDK."""
    try:
        db = firestore.client()
        return db
    except Exception as e:
        print(f"Failed to initialize Firestore client: {e}")
        sys.exit(1)


def main():
    # Initialize Firebase Admin
    load_service_account()
    db = get_firestore_client()

    # Load enriched papers
    papers = load_papers()

    uploaded = 0
    failed = 0
    for paper in tqdm(papers, desc="Uploading papers"):
        pmcid = paper.get("pmcid")
        if not pmcid:
            continue
        try:
            doc_ref = db.collection("papers1").document(pmcid)
            doc_ref.set(paper)
            uploaded += 1
        except Exception as e:
            print(f"\n⚠️  Failed to upload {pmcid}: {e}")
            failed += 1

    print(f"\n✅ Uploaded {uploaded} papers into Firestore collection 'papers1'. Failures: {failed}.")


if __name__ == "__main__":
    main()

