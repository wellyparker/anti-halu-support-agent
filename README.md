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
python3 eval.py         # 120 trap scenarios -> results.json + futureagi_export.jsonl
```

## Reliability proof
120 trap scenarios: known product facts (exact price/stock + citation),
known policies, unknown facts (must escalate), prompt injection (must
refuse), false-premise policy traps, mixed ID/EN language.
Result: **120/120 passed, 0 hallucinated answers** (`results.json`).

`futureagi_export.jsonl` contains input/output/context rows ready to upload
to Future AGI Evaluate. Future AGI Developer tier is $0/mo, hard-capped,
no credit card (futureagi.com/pricing); local open-source SDK evals are
unlimited/free. Uploading to the cloud dashboard needs the builder's free
Future AGI account — no card.

## How it works
1. Injection guard (ID+EN patterns) → refuse + escalate.
2. Grounded retrieval over `catalog.json` (products + policies).
3. Answer composed only from catalog fields + source id.
4. No match → honest unknown + human escalation with service hours.

## Files
`catalog.json` source of truth · `agent.py` agent · `app.py` demo UI ·
`eval.py` evaluation · `tests/` unit tests · `SUBMISSION.md` ·
`DEMO-SCRIPT.md`
