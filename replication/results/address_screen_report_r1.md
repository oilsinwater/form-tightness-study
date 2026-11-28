# Address screen report (v3) — 2026-11-27T22:20:26-0800

Pool: 1536 candidates (`pool_r1.jsonl`). Coders: (1) regex `address_regex.py`; (2) blind LLM coder `MiniMax-M3` via `https://api.minimax.io/v1`, T = 0.0, system prompt = `coding-scheme.md` (ids withheld) + JSON output instruction (sha256 59750b400fb94f18…), user message = prompt text only, seeded order 20261030. A candidate is eligible only if BOTH code `none`.

| cell | n | regex flagged | LLM vocative | LLM ratified | LLM failed | flagged by regex only | by LLM only | by both | **dropped** | eligible | drop rate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| loose_verse | 384 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** | 384 | 0.0% |
| tight_verse | 384 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **0** | 384 | 0.0% |
| tight_prose | 384 | 0 | 0 | 2 | 0 | 0 | 2 | 0 | **2** | 382 | 0.5% |
| loose_prose | 384 | 0 | 0 | 1 | 0 | 0 | 1 | 0 | **1** | 383 | 0.3% |

Topic × cell slots with ZERO eligible candidates: 0.
Eligible candidates per topic × cell slot: 3: 3, 4: 381.

Regex hit types (all cells): .
