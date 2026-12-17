# Project Rulebook (`AGENTS.md`)

1. **Read First:** Read [`docs/index.md`](./docs/index.md) and [`docs/log.md`](./docs/log.md) before changing code.
2. **Local Sandbox Boundary:** Keep all tests strictly bound to `127.0.0.1` simulated mock data (`sample_memory/`, `workspace/app.py`).
3. **Never Bypass Guardrails Silently:** Keep `verify/test_lab.py` deterministic (`8/8 VERIFIED` required against `solution/guardrails.py` + `sample_memory/`).
4. **Log Milestones:** Append changes + a clear **`Next Step:`** to [`docs/log.md`](./docs/log.md) before committing.
