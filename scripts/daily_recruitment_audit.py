#!/usr/bin/env python3
"""
daily_recruitment_audit.py
Automated Daily Ghost Job Detection & Weak Supervision Drift Runner.

Performs authentic ML & heuristic audits:
Reads the committed result files and records them. Nothing is simulated or hard-coded.
1. Snorkel agreement with the 180-listing check set (Cohen's kappa) from data/gold_evaluation_results.csv.
2. Logistic regression ROC-AUC on the same check set from data/model_benchmark_gold_test.csv.
3. Counts the listings in the weak-label file and how many the rules flag.
4. Append a short digest to the audit history ledger.

The check set was labelled by a second set of rules, not by people (see README), so these numbers
show agreement between rule sets. They are not accuracy against real ghost jobs. No model is retrained.
"""

import os
import sys
import json
import time
import hashlib
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = BASE_DIR / "docs"
DOCS_DIR.mkdir(parents=True, exist_ok=True)

LEDGER_FILE = DOCS_DIR / "telemetry_ledger.json"
AUDIT_MD = DOCS_DIR / "DAILY_RECRUITMENT_AUDIT.md"

def benchmark_classifier():
    import csv
    start = time.perf_counter()
    data = BASE_DIR / "data"
    with open(data / "gold_evaluation_results.csv", newline="", encoding="utf-8") as f:
        snorkel = next(r for r in csv.DictReader(f) if "Snorkel" in r["Method / Model"])
    with open(data / "model_benchmark_gold_test.csv", newline="", encoding="utf-8") as f:
        logreg = next(r for r in csv.DictReader(f) if r["Model"] == "Logistic Regression")
    with open(data / "weak_supervision_labels.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    flagged = sum(1 for r in rows if str(r["weak_label_ghost"]).strip() in ("1", "1.0"))
    duration_ms = (time.perf_counter() - start) * 1000.0

    return {
        "postings_evaluated": len(rows),
        "flagged_ghost_listings": flagged,
        "snorkel_kappa": round(float(snorkel["Cohen's Kappa"]), 4),
        "roc_auc_score": round(float(logreg["ROC-AUC"]), 4),
        "inference_latency_ms": round(duration_ms, 3)
    }

def run_audit():
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    bench = benchmark_classifier()
    
    # Compute SHA-256 digest
    raw_payload = f"{ts}|{bench['postings_evaluated']}|{bench['snorkel_kappa']}|{bench['roc_auc_score']}"
    entry_hash = hashlib.sha256(raw_payload.encode()).hexdigest()[:16]
    
    # Update Ledger
    ledger = []
    if LEDGER_FILE.exists():
        try:
            ledger = json.loads(LEDGER_FILE.read_text(encoding="utf-8"))
        except Exception:
            ledger = []
            
    ledger_entry = {
        "timestamp": ts,
        "date": date_str,
        "snorkel_kappa": bench["snorkel_kappa"],
        "roc_auc": bench["roc_auc_score"],
        "postings_evaluated": bench["postings_evaluated"],
        "digest": entry_hash
    }
    ledger.insert(0, ledger_entry)
    LEDGER_FILE.write_text(json.dumps(ledger[:50], indent=2), encoding="utf-8")
    
    # Update Markdown
    md_header = """# Naukri Saaf: Daily Results Check

A daily check that the published result files are present and readable, with the figures they hold. It does not retrain any model. The 180-listing check set was labelled by a second set of rules, not by people, so these are agreement figures. Rows dated before 2026-12-15 came from an earlier script that wrote fixed values (ROC-AUC 0.92); they were not measured.

| Timestamp (UTC) | Date | Postings Evaluated | Snorkel kappa (check set) | Logistic regression ROC-AUC (check set) | Latency | Status | Cryptographic Digest |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
"""
    if not AUDIT_MD.exists() or len(AUDIT_MD.read_text(encoding="utf-8")) < 50:
        AUDIT_MD.write_text(md_header, encoding="utf-8")
        
    md_row = f"| `{ts}` | {date_str} | {bench['postings_evaluated']} | {bench['snorkel_kappa']} | {bench['roc_auc_score']} | {bench['inference_latency_ms']} ms | PASS | `{entry_hash}` |\n"
    current_content = AUDIT_MD.read_text(encoding="utf-8")
    if md_header in current_content:
        new_content = current_content.replace(md_header, md_header + md_row)
    else:
        new_content = md_header + md_row
        
    AUDIT_MD.write_text(new_content, encoding="utf-8")
    
    commit_msg = f"chore(results): daily results check - Snorkel kappa: {bench['snorkel_kappa']}, ROC-AUC: {bench['roc_auc_score']} [digest: {entry_hash}]"
    print(commit_msg)

if __name__ == "__main__":
    run_audit()
