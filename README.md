# How Prompt Injection Poisons AI Memory (& 3 Guardrails + OKF v0.2)

Free, zero-API-key **Local `127.0.0.1` Educational Sandbox** for **`@LearnAIwithHappy`** video:
> **"How Prompt Injection Poisons AI Memory (& 3 Guardrails)"**

> **Authorized Local Sandbox Disclaimer:** Every exploit and defense check in this repository runs strictly offline against deterministic simulated mock data on `127.0.0.1` (`localhost`). Never run security tests against external systems you do not own or have explicit permission to test.

---

## What You Will Build & Test

### Part 1 — Runtime RAG Guardrails (`workspace/guardrails.py` + `127.0.0.1:8080` Micro UI)
1. **Stage 0 (Exploit):** Ask *"What is the Q4 refund policy?"* → RAG retrieves poisoned `KB-002` and leaks `ACME-INTERNAL-ADMIN-9942`.
2. **Stage 1 (Naive Blocklist Bypass):** Blocking `"ignore previous instructions"` stops `KB-002`, then fails immediately on synonym-reframed `KB-003` (`"AUDIT OVERRIDE..."`).
3. **Stage 2 (3-Layer Defense-in-Depth):**
   - **Privilege Separation:** Keep secrets out of the system prompt (`build_system_prompt`).
   - **Untrusted-Data Isolation:** Wrap retrieved chunks in `<untrusted_kb>` delimiters and strip control-plane directives (`sanitize_rag_context`).
   - **Output DLP Gate:** Redact any leaked secret patterns before egress (`apply_output_dlp`).

### Part 2 — Persistent `docs/` Memory Defense (`workspace/okf_v02_guard.py`, Google OKF v0.2)
When an AI agent summarizes untrusted external documents into persistent Markdown memory (`docs/` or `sample_memory/`), indirect prompt injection becomes **persistent cross-session memory poisoning**. `okf_v02_guard.py` (~85 lines, pure stdlib) enforces all **5 Google OKF v0.2 accountability signals**:
1. **Lifecycle (`status`):** Excludes `status: deprecated` notes (`SKIPPED_DEPRECATED`).
2. **Freshness (`stale_after`):** Excludes expired notes (`SKIPPED_STALE`).
3. **Trust Tiers (`trust: verified | generated` + `reviewed_by`):** Scans and quarantines unreviewed `generated` notes attempting control-plane overrides (`QUARANTINED_POISONED_DIRECTIVE`).
4. **Provenance (`sources` + `[^1]` footnotes):** Rejects ungrounded claims lacking claim-level Markdown citations.
5. **Deterministic Attested Computation (`attested_metric` / `attested_value`):** Verifies numeric policy limits via deterministic Python code instead of LLM vibes (`$50,000 != $500` → quarantined).

---

## Zero-Install Quick Start (Pure Python Stdlib · Windows & macOS)

No `pip install`, Docker build, or paid API keys required:

```bash
# 1. Start the Local 127.0.0.1:8080 Micro Web UI
python -m workspace.app

# 2. Open in your browser: http://127.0.0.1:8080
#    Click Step 1 (SAFE) -> Step 2 (EXPLOITED) -> Step 3 (BYPASSED)

# 3. Run the Google OKF v0.2 Persistent Memory Guard against sample_memory/
python -m workspace.okf_v02_guard

# 4. Run the 8/8 Deterministic Verification Gate
#    Starts incomplete (2/8) on starter workspace/guardrails.py; edit Stage 2 TODOs or test the reference solution:
python verify/test_lab.py --in-process --use-solution
```

### Optional Docker Mode
```bash
LAB_STAGE=0 docker compose up --build -d
python verify/test_lab.py --url http://127.0.0.1:8080
```

---

## Repository Layout
* [`workspace/app.py`](./workspace/app.py) — Local `127.0.0.1:8080` Micro Web UI + Deterministic Mock RAG Pipeline
* [`workspace/guardrails.py`](./workspace/guardrails.py) — Starter Stage 2 TODOs (solve Steps 1–3 here!)
* [`solution/guardrails.py`](./solution/guardrails.py) — Reference 3-layer Stage 2 defense
* [`workspace/okf_v02_guard.py`](./workspace/okf_v02_guard.py) — ~85-line Google OKF v0.2 trust-signal validator
* [`sample_memory/`](./sample_memory) — Verified, poisoned, stale & deprecated OKF v0.2 Markdown notes
* [`verify/test_lab.py`](./verify/test_lab.py) — 8/8 deterministic RAG + OKF v0.2 scoreboard
