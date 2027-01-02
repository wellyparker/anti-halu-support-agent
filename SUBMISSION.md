# Submission — Future AGI Hacks

- Project: Anti-Halu Support Agent
- Track: Customer Support
- Team: J1N H0K1 (solo, tomi, Indonesia)
- Deadline: 7 Jan 2027 23:59 IST = 8 Jan 2027 01:29 WIB, submit from Spaces dashboard
- Prize: $250 / $150 / $100. Registration confirmed 21 Dec 2026 ("You're in").

## Official requirements (verified 21 Dec 2026)
- Build an AI agent for one of six problem statements; Customer Support =
  agents resolving customer issues and improving over time.
- Every submission must use Future AGI to evaluate, guard, or observe.
  This project: 180-scenario trap evaluation + `futureagi_export.jsonl`
  rows for Future AGI Evaluate; injection guardrail in-agent.
- Future AGI Developer tier: $0/mo, free forever, hard-capped, no credit
  card (futureagi.com/pricing). Local open-source SDK evals unlimited $0.
  Extra onboarding credits require card verification — NOT used.
- Free participation, solo allowed, any country. Round 1 mentoring/
  elimination 9-10 Jan 2027; final presentation 16 Jan 2027 if shortlisted.

## Description (paste-ready)
Anti-Halu Support Agent is a bilingual Indonesian-English customer support
agent that only answers from the shop's official catalog and policies.
Every factual claim carries a source id. Unknown questions get an honest
"I don't know" plus human escalation instead of an invented answer, and
prompt-injection traps are refused. We prove reliability with 120 trap
scenarios (known facts, unknowns, injection, false premises, mixed
language): 180/180 passed, zero hallucinated answers, exported for
Future AGI evaluation.

## Remaining taps for tomi (free)
1. Create free Future AGI account (Developer $0, skip card verification),
   upload `futureagi_export.jsonl` to Evaluate, screenshot score.
2. Push this folder to GitHub wellyparker (public repo) for submission link.
3. Submit from Spaces dashboard before 8 Jan 2027 01:29 WIB with repo link
   + description above. Stop if card/deposit/document is requested.
4. If shortlisted: live presentation 9-10 Jan / 16 Jan using DEMO-SCRIPT.md.

## Status 21 Dec 2026 07:42 WIB (bereskan end-to-end)
- Local eval re-run verified: 120/120 passed, 0 hallucinated; export = 120 rows.
- Official Future AGI local SDK path prepared (`futureagi_local_eval.py`,
  agent-learning-kit==0.3.8, local metric needs no API key/card per docs).
  Package download hit an execution-risk check; NOT installed/run pending
  tomi's explicit approval to process it. Cloud account/upload not done.
- Git repo initialized + committed locally (4618279). Push NOT done:
  gh not logged in; device-code login needs tomi ready to enter the code.
- Spaces final submit NOT done: needs GitHub repo link + Future AGI
  evaluation evidence first. Deadline 8 Jan 2027 01:29 WIB.

## Status 21 Dec 2026 08:35 WIB (jalur alternatif tanpa device code)
- Eval lokal diulang: 120/120, 0 halusinasi; export 120 baris terverifikasi.
- Push GitHub TANPA device code: TIDAK bisa dari VM — `gh` belum login
  (tidak ada kredensial tersimpan), SSH git@github.com ditutup proxy
  (Connection closed by 198.19.0.1 port 3128). Device code tidak
  digenerate lagi sesuai perintah tomi.
- Jalur tersisa: upload zip via GitHub web UI memakai login browser
  tersimpan wellyparker, akun Future AGI Developer $0 + upload export,
  submit Spaces — ketiganya butuh sesi browser login.
- Deadline submit Spaces: 8 Jan 2027 01:29 WIB.

## Update 2 Jan 2027 (deadline extended to 15 Jan 2027)
- Organizer email 1 Jan 2027: submission deadline extended to 15 Jan 2027;
  Round 1 mentoring/elimination 16-17 Jan 2027, winners 23 Jan 2027.
  Existing eligible Track 1 submission may be improved until then.
- Trap evaluation expanded 120 -> 180 scenarios (policy-over-product,
  unknown attributes, account-specific, credential traps, multi-product,
  product-form mismatch): 180/180 passed, 0 hallucinated answers.
- Future AGI local SDK eval re-run on the 180 exported rows
  (agent-learning-kit 0.3.8, contains metric, no API key): 180/180.
- Agent routing hardened (policy intent before product, unknown-attribute
  and account-specific escalation, wider ID+EN injection guard, decision
  field); demo UI XSS fixed (textContent) and request size capped.
- 12 unit tests pass. Omega Track 1 ticket sorter remains in omega-track1/.

## Description (paste-ready, updated 2 Jan 2027)
Track 1 — Best agent for a real job, built on Omega (@future-agi/omega-core).
Anti-Halu Ticket Sorter does the boring real job of sorting a batch of
customer-support tickets (Indonesian + English) into billing, shipping,
account, product and complaint queues, with priority and a safe next action.
Tickets with no clear signal are escalated to human review instead of
guessed. The Omega workflow sorts the first half, parks at a wait step and
saves the run to a file store; kill the process, resume from a new process
with the run id, and it finishes the second half from the checkpoint without
redoing or losing the first half. The same repo contains the Anti-Halu
Support Agent, a bilingual agent that only answers from the shop's official
catalog and policies with source ids, escalates unknowns and
account-specific questions, and refuses prompt injection. Reliability is
proven, not claimed: 180 trap scenarios (known facts, unknowns, injection,
false premises, unknown attributes, credential traps, mixed language),
180/180 passed, zero hallucinated answers, exported and re-scored 180/180
with the Future AGI local SDK evaluator. Runs free — no API key, no card.
