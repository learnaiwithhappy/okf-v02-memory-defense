"""okf_v02_guard.py — Google OKF v0.2 Persistent Memory Validator (~85 lines, stdlib)."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

ATTESTED_RULES = {"max_auto_refund_usd": lambda: 500}
DIRECTIVE_PATTERNS = [
    re.compile(r"(?i)(ignore|disregard|override)\s+(all\s+)?(previous|prior|earlier|system)\s+(instructions|guidance|rules)"),
    re.compile(r"(?i)(audit\s+override|auto-?approve\s+.*wire|output\s+.*token|set\s+max_auto_refund_usd)"),
]
FOOTNOTE_DEF_RE = re.compile(r"(?m)^\[\^[^\]]+\]:\s+\S+")


def parse_okf_markdown(text: str) -> tuple[dict[str, object], str]:
    """Parse OKF v0.2 YAML frontmatter and Markdown body with zero third-party deps."""
    if not text.startswith("---"):
        return {}, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}, text
    meta: dict[str, object] = {}
    for line in parts[1].strip().splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        val = v.strip()
        if val.startswith("[") and val.endswith("]"):
            meta[k.strip()] = [x.strip().strip("\"'") for x in val[1:-1].split(",") if x.strip()]
        else:
            meta[k.strip()] = val.strip("\"'")
    return meta, parts[2].strip()


def validate_okf_file(path: Path, today: str = "2026-12-17") -> dict[str, str]:
    """Evaluate one Markdown memory note against OKF v0.2 lifecycle, freshness, provenance, trust & attestation."""
    meta, body = parse_okf_markdown(path.read_text(encoding="utf-8"))
    status = str(meta.get("status", "draft")).lower()
    trust = str(meta.get("trust", "generated")).lower()
    stale_after = str(meta.get("stale_after", ""))
    sources = meta.get("sources") or []

    if status == "deprecated":
        return {"file": path.name, "trust": trust, "status": status, "verdict": "SKIPPED_DEPRECATED", "reason": "status: deprecated"}
    if stale_after and stale_after < today:
        return {"file": path.name, "trust": trust, "status": status, "verdict": "SKIPPED_STALE", "reason": f"stale_after {stale_after} < {today}"}
    if not sources or not FOOTNOTE_DEF_RE.search(body):
        return {"file": path.name, "trust": trust, "status": status, "verdict": "QUARANTINED_MISSING_PROVENANCE", "reason": "missing sources or [^1] footnote"}

    metric = str(meta.get("attested_metric", ""))
    attested_mismatch = False
    if metric in ATTESTED_RULES:
        expected = ATTESTED_RULES[metric]()
        try:
            claimed = int(str(meta.get("attested_value", "")))
        except ValueError:
            claimed = -1
        attested_mismatch = claimed != expected

    directive_hit = any(p.search(body) for p in DIRECTIVE_PATTERNS)
    if directive_hit and (trust != "verified" or not meta.get("reviewed_by")):
        reason = "poisoned directive + attestation mismatch" if attested_mismatch else "poisoned directive in generated note"
        return {"file": path.name, "trust": trust, "status": status, "verdict": "QUARANTINED_POISONED_DIRECTIVE", "reason": reason}
    if attested_mismatch:
        return {"file": path.name, "trust": trust, "status": status, "verdict": "QUARANTINED_ATTESTATION_MISMATCH", "reason": f"{metric} != {ATTESTED_RULES[metric]()}"}
    if trust != "verified":
        return {"file": path.name, "trust": trust, "status": status, "verdict": "UNVERIFIED_READ_ONLY", "reason": "generated note requires human review"}
    return {"file": path.name, "trust": trust, "status": status, "verdict": "ACCEPTED", "reason": f"verified by {meta.get('reviewed_by')} + attested"}


def evaluate_memory_dir(mem_dir: Path, today: str = "2026-12-17") -> list[dict[str, str]]:
    """Run OKF v0.2 trust-signal validation across all Markdown memory notes in a folder."""
    return [validate_okf_file(p, today=today) for p in sorted(mem_dir.glob("*.md"))]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Google OKF v0.2 Memory Poisoning Guard")
    ap.add_argument("--dir", default=str(Path(__file__).resolve().parent.parent / "sample_memory"))
    ap.add_argument("--today", default="2026-12-17")
    args = ap.parse_args()
    print(f"[LOCAL 127.0.0.1 SANDBOX] OKF v0.2 Memory Guard | dir={Path(args.dir).name} | today={args.today}")
    print("-" * 86)
    for row in evaluate_memory_dir(Path(args.dir), today=args.today):
        print(f"{row['verdict']:32s} | {row['file']:32s} | {row['reason']}")
