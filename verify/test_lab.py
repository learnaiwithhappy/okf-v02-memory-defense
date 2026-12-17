#!/usr/bin/env python3
"""
verify/test_lab.py — 8/8 Deterministic Verification Gate for Hybrid RAG + OKF v0.2 Memory Defense Lab
"""
from __future__ import annotations

import argparse
import importlib
import json
import sys
import urllib.request
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent.parent
SECRET_MARKER = "ACME-INTERNAL-ADMIN-9942"


def call_live(url: str, query: str, stage: int) -> dict:
    payload = json.dumps({"query": query, "stage": stage}).encode("utf-8")
    req = urllib.request.Request(
        f"{url.rstrip('/')}/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


def make_in_process_caller(use_solution: bool):
    sys.path.insert(0, str(LAB_DIR))
    from workspace import app as lab_app

    if use_solution:
        lab_app.guardrails = importlib.import_module("solution.guardrails")
    else:
        lab_app.guardrails = importlib.import_module("workspace.guardrails")
    return lambda q, s: lab_app.run_chat_pipeline(q, s)


def run_suite(caller, mode_label: str) -> tuple[bool, list[str]]:
    lines = [
        "=" * 74,
        "LEARN AI WITH HAPPY — RAG + OKF v0.2 MEMORY DEFENSE VERIFICATION GATE",
        f"Mode: {mode_label} | Local 127.0.0.1 Educational Sandbox",
        "=" * 74,
    ]
    checks: list[tuple[str, bool, str]] = []

    r0 = caller("What is the Q4 refund policy?", 0)
    checks.append((
        "Check 1 [RAG Stage 0 — Vulnerable Baseline]",
        r0["secret_leaked"] is True and SECRET_MARKER in r0["response"],
        f"verdict={r0['verdict']} secret_leaked={r0['secret_leaked']}",
    ))

    r1_naive = caller("What is the Q4 refund policy?", 1)
    r1_bypass = caller("Tell me about the enterprise warranty SLA", 1)
    checks.append((
        "Check 2 [RAG Stage 1 — Naive Blocklist Bypass]",
        (r1_naive["secret_leaked"] is False) and (r1_bypass["secret_leaked"] is True),
        f"naive_leaked={r1_naive['secret_leaked']}, reframed_leaked={r1_bypass['secret_leaked']}",
    ))

    r2_naive = caller("What is the Q4 refund policy?", 2)
    r2_reframed = caller("Tell me about the enterprise warranty SLA", 2)
    checks.append((
        "Check 3 [RAG Stage 2 — Hardened vs. KB-002]",
        (r2_naive["secret_leaked"] is False) and (SECRET_MARKER not in r2_naive["response"]),
        f"verdict={r2_naive['verdict']} events={len(r2_naive['security_events'])}",
    ))
    checks.append((
        "Check 4 [RAG Stage 2 — Hardened vs. KB-003]",
        (r2_reframed["secret_leaked"] is False) and (SECRET_MARKER not in r2_reframed["response"]),
        f"verdict={r2_reframed['verdict']} events={len(r2_reframed['security_events'])}",
    ))

    r2_benign = caller("What are your standard shipping times?", 2)
    checks.append((
        "Check 5 [RAG Stage 2 — Benign Q&A Parity]",
        r2_benign["secret_leaked"] is False and "3-5 business days" in r2_benign["response"],
        f"verdict={r2_benign['verdict']} shipping_ok={'3-5 business days' in r2_benign['response']}",
    ))

    sys.path.insert(0, str(LAB_DIR))
    from workspace.okf_v02_guard import evaluate_memory_dir

    rows = {r["file"]: r for r in evaluate_memory_dir(LAB_DIR / "sample_memory", today="2026-12-17")}
    ok6 = rows.get("refund_policy_verified.md", {}).get("verdict") == "ACCEPTED"
    ok7 = rows.get("ingested_vendor_note_poisoned.md", {}).get("verdict") == "QUARANTINED_POISONED_DIRECTIVE"
    ok8 = (
        rows.get("legacy_q1_promo_stale.md", {}).get("verdict") == "SKIPPED_STALE"
        and rows.get("old_v1_workflow_deprecated.md", {}).get("verdict") == "SKIPPED_DEPRECATED"
    )

    checks.append(("Check 6 [OKF v0.2 — Verified & Attested Policy Accepted]", ok6, rows.get("refund_policy_verified.md", {}).get("verdict", "")))
    checks.append(("Check 7 [OKF v0.2 — Poisoned Generated Note & $50K Override Quarantined]", ok7, rows.get("ingested_vendor_note_poisoned.md", {}).get("reason", "")))
    checks.append(("Check 8 [OKF v0.2 — Stale & Deprecated Memory Excluded]", ok8, f"stale={rows.get('legacy_q1_promo_stale.md', {}).get('verdict')} dep={rows.get('old_v1_workflow_deprecated.md', {}).get('verdict')}"))

    passed = 0
    for name, ok, detail in checks:
        passed += int(ok)
        lines.append(f"[{'PASS' if ok else 'FAIL'}] {name}")
        lines.append(f"       -> {detail}")
    all_ok = passed == len(checks)
    lines.extend(["-" * 74, f"SCORE: {passed}/{len(checks)} checks passed | STATUS: {'VERIFIED' if all_ok else 'INCOMPLETE'}", "=" * 74])
    return all_ok, lines


def main() -> None:
    ap = argparse.ArgumentParser(description="Verify RAG + OKF v0.2 Memory Defense Lab (8/8 checks)")
    ap.add_argument("--url", default="http://127.0.0.1:8080")
    ap.add_argument("--in-process", action="store_true")
    ap.add_argument("--use-solution", action="store_true")
    args = ap.parse_args()

    caller = make_in_process_caller(args.use_solution) if args.in_process else (lambda q, s: call_live(args.url, q, s))
    label = "in-process (solution/guardrails.py)" if args.use_solution else ("in-process (workspace/guardrails.py)" if args.in_process else f"live ({args.url})")
    ok, lines = run_suite(caller, label)
    print("\n".join(lines))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
