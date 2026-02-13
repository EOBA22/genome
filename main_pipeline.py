"""
main_pipeline.py

Orchestrates sequential queries to UniProt, AlphaFold, STRING, and AmiGO2 (GO) APIs
for a list of UniProt accessions and returns aggregated results.

Usage:
    python main_pipeline.py P12345 Q9H0A0

Notes:
    - Requires `requests` (pip install requests)
    - Keep network usage within each service's rate limits
"""

import sys
import time
import urllib.parse
import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
import argparse

import requests

DEFAULT_SLEEP = 0.5  # seconds between API calls to be polite


def fetch_uniprot(accession: str, sleep: float = DEFAULT_SLEEP) -> Optional[Dict[str, Any]]:
    """Fetch UniProtKB entry JSON for a given accession using UniProt REST API."""
    url = f"https://rest.uniprot.org/uniprotkb/{urllib.parse.quote(accession)}.json"
    try:
        r = requests.get(url, timeout=15)
        r.raise_for_status()
        return r.json()
    except requests.RequestException:
        return None
    finally:
        time.sleep(sleep)


def fetch_alphafold(accession: str, sleep: float = DEFAULT_SLEEP) -> Optional[Dict[str, Any]]:
    """Fetch AlphaFold prediction metadata for a UniProt accession."""
    url = f"https://alphafold.ebi.ac.uk/api/prediction/{urllib.parse.quote(accession)}"
    try:
        r = requests.get(url, timeout=15)
        r.raise_for_status()
        # AlphaFold API returns a JSON list of predictions (or 404)
        return r.json()
    except requests.RequestException:
        return None
    finally:
        time.sleep(sleep)


def fetch_string(accession: str, species: int = 9606, sleep: float = DEFAULT_SLEEP) -> Optional[List[Dict[str, Any]]]:
    """
    Query STRING to get interaction partners for a given UniProt accession.
    Uses the 'network' endpoint which accepts one or more identifiers.
    """
    base = "https://string-db.org/api/json/network"
    params = {"identifiers": accession, "species": species}
    try:
        r = requests.get(base, params=params, timeout=15)
        r.raise_for_status()
        return r.json()
    except requests.RequestException:
        return None
    finally:
        time.sleep(sleep)


def fetch_amigo2_go(accession: str, sleep: float = DEFAULT_SLEEP) -> Optional[Dict[str, Any]]:
    """
    Query Gene Ontology / AmiGO2 via geneontology.org API for annotations related to a UniProt accession.
    Tries the bioentities search endpoint with a UniProtKB curie.
    """
    curie = f"UniProtKB:{accession}"
    base = "https://api.geneontology.org/api/bioentities/search"
    params = {"curie": curie, "rows": 50}
    try:
        r = requests.get(base, params=params, timeout=15)
        r.raise_for_status()
        return r.json()
    except requests.RequestException:
        return None
    finally:
        time.sleep(sleep)


def run_pipeline(accessions: List[str], species: int = 9606) -> Dict[str, Dict[str, Any]]:
    """
    Run the four APIs sequentially for each accession and aggregate results.
    Returns a dict keyed by accession with subkeys: uniprot, alphafold, string, amigo2.
    """
    results: Dict[str, Dict[str, Any]] = {}
    for acc in accessions:
        acc_key = acc.strip()
        if not acc_key:
            continue

        results[acc_key] = {"uniprot": None, "alphafold": None, "string": None, "amigo2": None}

        # 1) UniProt
        results[acc_key]["uniprot"] = fetch_uniprot(acc_key)

        # 2) AlphaFold
        results[acc_key]["alphafold"] = fetch_alphafold(acc_key)

        # 3) STRING
        results[acc_key]["string"] = fetch_string(acc_key, species=species)

        # 4) AmiGO2 / Gene Ontology
        results[acc_key]["amigo2"] = fetch_amigo2_go(acc_key)

    return results


def _print_summary(results: Dict[str, Dict[str, Any]]) -> None:
    """Simple console summary of what was retrieved."""
    for acc, data in results.items():
        print(f"=== {acc} ===")
        print("UniProt:", "OK" if data.get("uniprot") else "missing")
        print("AlphaFold:", "OK" if data.get("alphafold") else "missing")
        print("STRING:", "OK" if data.get("string") else "missing")
        print("AmiGO2:", "OK" if data.get("amigo2") else "missing")
        print()


def _save_results(output_path: str, inputs: List[str], results: Dict[str, Dict[str, Any]]) -> bool:
    try:
        out_dir = os.path.dirname(output_path) or "."
        if not os.path.exists(out_dir):
            os.makedirs(out_dir, exist_ok=True)

        payload = {
            "generated_at": datetime.utcnow().isoformat() + "Z",
            "inputs": inputs,
            "results": results,
        }
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"[ERROR] Could not write results to {output_path}: {e}")
        return False


def parse_args():
    p = argparse.ArgumentParser(description="Run UniProt/AlphaFold/STRING/AmiGO2 pipeline for UniProt accessions")
    p.add_argument("accessions", nargs="+", help="One or more UniProt accessions")
    p.add_argument("-o", "--out", default="results/final_summary.json", help="Output JSON path")
    p.add_argument("--species", type=int, default=9606, help="NCBI taxonomy id for STRING (default: 9606)")
    return p.parse_args()


def main():
    args = parse_args()
    ids = args.accessions

    aggregated = run_pipeline(ids, species=args.species)
    _print_summary(aggregated)

    ok = _save_results(args.out, ids, aggregated)
    if ok:
        print(f"\n[+] Results written to {args.out}")
        sys.exit(0)
    else:
        sys.exit(2)


if __name__ == "__main__":
    main()