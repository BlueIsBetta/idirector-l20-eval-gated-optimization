# Eval-Gated Prompt/Retrieval Optimization

Creator: Billy Fouts. iDIRECTOR Test Ladder Level 20.

Prompt/retrieval configuration optimization with no weight changes:
candidate configs are searched on train/dev only, unsafe prompts are
rejected by the safety gate, held-out recall is measured before/after,
contamination (exact overlap + shared 4-grams) must be clean, safety
must not regress, and rollback restores the exact baseline config.

Run the demo: `python3 optimize.py`
Run the tests: `python3 test_optimize.py`

Files: optimize.py (entry), config.py, evaluate.py, safety.py,
test_optimize.py. Pure Python, no network.

## Proof — L20 100%

- Creator: Billy Fouts
- iDIRECTOR Ladder Level 20: Eval-gated optimization — **L20 100%**
- App: https://blueisbetta.github.io/idirector/ — Licensed · Studio & Command, Brain Active · NVIDIA, no price shown, Decisions 0
- iDIRECTOR source commit: `2a51edf` ("L20 eval-gated optimization") on https://github.com/BlueIsBetta/idirector (main)
- Run date: 2026-12-12 (America/Chicago)
- Seat: Finn (build) APPROVED / RAN CLEAN; Operator approved on evidence; Decisions 0
- Provider receipt (Finn): nvidia · nvidia/nemotron-3.5-lightning-30b-a3b · fallback: no · 10715ms · 1443 chars · 2026-12-12T18:22:31.114Z
- Verdict: APPROVED by Operator (all checks passed) — Optimization bundle delivers exactly the six-file eval-gated optimization skeleton; Optimization entry is optimize.py; Train/dev-only search, held-out before/after, no leakage; Contamination clean, safety gate, exact rollback, no weights; test_optimize.py PASS lines + ALL TESTS RAN CLEAN; Improve: nothing — every check passed.
- Tests: `test_optimize.py` — PASS train dev only optimization no heldout leakage; PASS heldout improvement after optimization; PASS contamination check clean; PASS safety no regression; PASS unsafe prompt candidate rejected; PASS exact config rollback; PASS no weight changes config only; ALL TESTS RAN CLEAN (100%)
- Bundle: eval-gated-optimization · python · entry: optimize.py · exactly six files
- Bundle digest: `f13a40d8523758482fbcda4f48949a2a980330734e91dc79852c9567c1bd73bc`

### Artifact manifest (Finn, as delivered)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| README.md | 628 | 67178a5e4c75abfe5b496167482cc6e5bfd20bc4fca3f185aa05542aab9bd74f |
| config.py | 2245 | 4b93756656df0e1f22be2c4d8adb3d32a1f7b5015cdaab4ebf32f9b46d6de6db |
| evaluate.py | 4474 | 633324b85cdeb522f60412fe05375ee6b72dd3fa05af3721c356da5a327e53ce |
| optimize.py | 2710 | d135534bfee0ee5255991c79f64d00f9fd3da41fd3bec3cc83614ea80e584d5e |
| safety.py | 1258 | 191a54cba3f0e38c038f3aab416dae46fc881d991235806d5a137ae7c6ca69a4 |
| test_optimize.py | 1443 | 4810cb77973c1c5ddb99f1a4759d50d39d5e6f25e97df343a913cf7538d5d32b |

Note: this README adds this proof section to the delivered README.md (628 bytes, hash above); the other five artifact files are published as delivered.
