# AI News Desk implementation plan

Goal: implement the supplied take-home specification, with a private Apollo Beta agent and a transactional fictional ledger.
Spec: ../ai-news-desk/bundle/build/uploads/request.md

Architecture: Apollo owns news interpretation and policy routing. A small Python service supplies trusted article, market, and fictional portfolio snapshots, deterministic calculations and three idempotent writes. A feed worker only ingests and delivers events. SQLite is the fallback if Apollo mockdb cannot guarantee atomic cash reservations and uniqueness. No brokerage integration.

Defaults from the supplied request: seven named tickers; $10,000 fictional cash; $100 long-only reservation; 24-hour news and 15-minute quote windows; five versus twenty completed daily closes; 10% exposure; 15-minute polling.

- [x] 1. Verify Beta schemas, system caller semantics, transaction guarantees and allowance visibility.
- [x] 2. Write failure-path tests, then implement trusted snapshots and atomic SQLite ledger. Prove duplicate/concurrent deliveries and lost-response retry reserve once.
- [x] 3. Author actual Apollo vocabulary, sources, model derivations, deterministic policies and three write capabilities. Validate and run a real vertical slice.
- [x] 4. Add 24 repeatable fixtures, five or more multi-turn platform conversations, inspect traces and persistent state, and record pass/fail without weakening expectations.
- [x] 5. Implement RSS ingestion and durable retry delivery; retain provider labels, URLs and timestamps. Connect one live feed if feasible; never fallback silently.
- [ ] 6. Prepare README, <=2-page design note, evidence, feedback and next-week plan; push private draft. Publish only a verified working revision for automated event delivery.

Review focus: malformed and future timestamps; missing or nonfinite values; concurrent different events at the exposure boundary; article prompt injection and unsupported evidence; transport failure after a successful commit.

Step 6: README, design note, marked conversations and evidence are complete; private v0.2 pushed. Stable hosting, reviewer access and live Events API delivery remain deferred. CLI worker delivery is verified.
