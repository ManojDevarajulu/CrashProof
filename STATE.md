# STATE.md
<!-- Overwrite this whole file at the end of every task. Max 25 lines. -->

Cut: Frontend F1-F6 / Real adapter R1-R5
Last completed: L1 local LLM recording support and hardened liveness fixes (uncommitted, awaiting review)
Next task: awaiting human: review L1, approve or reject its scope (DECISIONS.md), re-record; then `make record-stripe` and R4b
Branch: feat/qwen-openai-compat-bench (from main at 381d1ec; nothing committed)
Last verified: pytest 781 passed, 2 skipped (with llm extra); ruff and mypy clean; web and e2e not rerun
Byte-identity: 3000 trace hashes (naive, keyed, hardened, seeds 1..1000) identical before and after L1; make eval not rerun
Last make eval (1000 seeds), violating seeds: hardened 0, keyed 631, naive 747
Mutation tests: make mutate, 13 tests; killed M1 M2 M3 M4 M5 M7 M9 M10 by invariants, M8 by LedgerError, survive M6 M11 M12
LLM eval (3 seeds), violating seeds: hardened 0, keyed 2, naive 3 (0 malformed outputs)
Gate 3: passed; repo pushed to https://github.com/ManojDevarajulu/CrashProof
Frozen (do not touch): scenario_config.yaml, policy_rules.yaml, LLM prompt (build_prompt)
Model: gemini-2.5-flash-lite
Not built: C2-2 (F4 F6 F7 F8), R4b, R5, C1, A1 (C1 and A1 await human approval; protected-file edits listed under Pending approval)
Scope change requests pending: L1 (OpenAI-compatible recording)
Risk: the adapter has still NEVER talked to Stripe; no tests/contracts/stripe_refunds.json exists yet. Error mapping and lookups are unverified until the recording is made
Risk: recordings keep status and body only, no response headers, so the Stripe API version is not captured
Failed approach: first recorder swallowed a failed PaymentIntent setup as a step outcome and carried on with an empty id; caught by a test, setup now aborts
