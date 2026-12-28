# Anti-Halu Ticket Sorter (Omega) — Future AGI Hacks Track 1

**Track 1: Best agent for a real job** (uses **Omega**, `@future-agi/omega-core`).

The boring real job: sorting a batch of customer-support tickets
(Indonesian + English) into queues — billing, shipping, account, product,
complaint — with priority and a safe next action. Tickets with no clear
signal go to **human-review** instead of being guessed (the Anti-Halu rule
from the original project: never invent, escalate honestly).

## The Track 1 test: stopped halfway, still finishes

The Omega workflow sorts the first half of the batch, parks at a `waitStep`,
and saves the run to a file store (`FileWorkflowRunStore`). Kill the process.
Resume later from a brand-new process with the run id — it finishes the
second half from the checkpoint, without redoing or losing the first half.

```bash
npm install
node sorter.mjs start tickets.example.json   # sorts half, stops: status waiting
node sorter.mjs resume <runId>               # new process: finishes -> sorted.json
node test-resume.mjs                         # unseen tickets, stop, resume, assert
```

Free to run: the model is Omega's **scripted model**
(`@future-agi/omega-core/testing`) — no API key, no network, deterministic.
The sorting itself is a real Omega tool (`sort_batch`) the agent calls; swap
the scripted provider for a live model (`vendor:model`) and the same workflow
runs unchanged.

## Proof

`test-resume.log`: 5 unseen tickets, first 3 sorted, process exits, resume in
a new process, all 5 sorted exactly once, unknown ticket escalated to
human-review, urgent broken-item ticket marked high priority. PASS.

Original Anti-Halu Support Agent (120/120 trap scenarios, 0 hallucinated
answers, Future AGI evaluation export) lives in the same submission repo.
