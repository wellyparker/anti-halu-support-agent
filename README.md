# Anti-Halu Support Agent

Future AGI Hacks (Geek Room × Future AGI) — Customer Support track.
Theme: "AI agents hallucinate. Build ones that don't."

A bilingual (Bahasa Indonesia + English) customer-support agent for a small
Indonesian online shop that **only answers from the official catalog and
policies**. Every factual claim carries a source id (`[P001]`,
`[POL-REFUND]`). Unknown topics get an explicit "not in our catalog" +
human escalation. Prompt-injection and false-premise traps are refused or
contradicted with the cited policy — never invented prices, stock, or rules.

## Run (free, stdlib only, no card, no API key)
```bash
python3 app.py          # demo UI http://localhost:8000
python3 agent.py "Berapa harga kopi?"
python3 eval.py         # 180 trap scenarios -> results.json + futureagi_export.jsonl
```

## Reliability proof
180 trap scenarios: known product facts (exact price/stock + citation),
known policies, unknown facts (must escalate), prompt injection (must
refuse), false-premise policy traps, mixed ID/EN language, policy-intent
over product mention ("kopi rusak, refund gimana?" cites the refund policy,
not the price), unknown attributes of known products (discount, shipping
cost, expiry, halal certificate — escalate, never guess), account/order-
specific questions, credential traps, multi-product questions (each product
cited), and product-form mismatches ("coffee machines" is not coffee).
Result: **180/180 passed, 0 hallucinated answers** (`results.json`).

`futureagi_export.jsonl` contains input/output/context rows ready to upload
to Future AGI Evaluate. Future AGI Developer tier is $0/mo, hard-capped,
no credit card (futureagi.com/pricing); local open-source SDK evals are
unlimited/free. Uploading to the cloud dashboard needs the builder's free
Future AGI account — no card.

## How it works
1. Injection / credential guard (ID+EN patterns) → refuse + escalate.
2. Account-specific and unknown-attribute guard → escalate; a known product
   name never licenses an answer the catalog cannot support.
3. Policy intent before product match, so refund/payment/shipping questions
   cite the policy even when a product is named.
4. Grounded retrieval over `catalog.json`; several named products are each
   answered and cited.
5. Answer composed only from catalog fields + source id, with a `decision`
   field (`grounded` / `escalate` / `refused`) for observability.
6. No match → honest unknown + human escalation with service hours.

## Files
`catalog.json` source of truth · `agent.py` agent · `app.py` demo UI ·
`eval.py` evaluation · `tests/` unit tests · `SUBMISSION.md` ·
`DEMO-SCRIPT.md`

## Omega Track 1
`omega-track1/` contains the Anti-Halu Ticket Sorter built on Omega
(`@future-agi/omega-core`): it sorts support tickets, parks at a wait step,
and resumes from a checkpoint in a new process without redoing finished
work. See `omega-track1/README.md`.
