// Anti-Halu Ticket Sorter — Future AGI Hacks Track 1 (Best agent for a real job)
// Built on Omega (@future-agi/omega-core). Runs free with the scripted model:
// no API key, no network. Set OMEGA_LIVE_MODEL=vendor:model to use a real model.
//
// Job: sort a batch of support tickets (Indonesian + English) into queues with
// priority and a safe next action. Unknown tickets go to human review — the
// agent never invents an answer (the Anti-Halu rule).
//
// Durability (the Track 1 test): the workflow sorts the first half, parks at a
// wait step, and the run is saved to a file store. Kill the process, come back
// later, resume — it finishes the second half without redoing the first.
import {
  AgentWorkflowRunner,
  agent,
  FileWorkflowRunStore,
  agentStep,
  claimWaitingWorkflowRun,
  continueWorkflowRunRecord,
  createOmega,
  defineWorkflow,
  inputStep,
  outputStep,
  releaseWorkflowRunClaim,
  saveClaimedWorkflowRun,
  tool,
  waitStep,
  workflowRunCheckpoint,
  workflowRunCheckpointsThrough,
} from "@future-agi/omega-core";
import { scriptedModel } from "@future-agi/omega-core/testing";
import { readFileSync, writeFileSync } from "node:fs";

const RULES = [
  ["billing", /refund|charge|invoice|payment|bayar|tagihan|uang kembali|dana|harga|price|diskon|promo/i],
  ["shipping", /ship|deliver|tracking|paket|kirim|kurir|resi|alamat|address|terlambat|delay/i],
  ["account", /login|password|account|akun|masuk|otp|verifikasi|email/i],
  ["product", /stock|stok|size|ukuran|warna|color|produk|product|garansi|warranty|rusak|broken|defect/i],
  ["complaint", /complaint|kecewa|marah|angry|buruk|terrible|scam|penipuan/i],
];
const URGENT = /urgent|segera|darurat|asap|hari ini|today|sekarang|now|deadline/i;

export function sortTickets(tickets) {
  const sorted = tickets.map((t) => {
    const text = `${t.subject ?? ""} ${t.body ?? t.text ?? ""}`;
    const hit = RULES.find(([, re]) => re.test(text));
    const queue = hit ? hit[0] : "human-review";
    return {
      id: t.id ?? null,
      queue,
      priority: URGENT.test(text) ? "high" : queue === "complaint" ? "high" : "normal",
      nextAction:
        queue === "human-review"
          ? "Escalate to a human: not enough signal to sort safely. Do not guess."
          : `Route to ${queue} queue with the ticket text attached.`,
      subject: t.subject ?? (t.body ?? t.text ?? "").slice(0, 80),
    };
  });
  const counts = {};
  for (const s of sorted) counts[s.queue] = (counts[s.queue] ?? 0) + 1;
  return { total: sorted.length, counts, sorted };
}

const sortBatch = tool({
  name: "sort_batch",
  description: "Sort support tickets (JSON array string) into queues with priority and next action.",
  inputSchema: { tickets: "string" },
  execute: ({ tickets }) => sortTickets(JSON.parse(tickets)),
});

// Scripted model: reads the tickets JSON out of the prompt and calls the tool,
// then returns the tool result verbatim. Deterministic, free, no key.
function scriptedTurn(request) {
  const last = request.messages.at(-1);
  const text = typeof last?.content === "string" ? last.content : JSON.stringify(last?.content ?? "");
  if (text.includes('"sorted"')) return text; // tool result -> final answer
  const match = text.match(/\[[\s\S]*\]/);
  return {
    toolCalls: [{ id: "call_sort", name: "sort_batch", arguments: { tickets: match ? match[0] : "[]" } }],
  };
}

function makeApp() {
  const model = scriptedModel({ id: "scripted", turns: [scriptedTurn, scriptedTurn, scriptedTurn, scriptedTurn] });
  return createOmega({ providers: [model], tools: [sortBatch] });
}

const sorterAgent = agent({
  id: "ticket-sorter",
  name: "Anti-Halu Ticket Sorter",
  instructions:
    "Sort the support tickets in the prompt by calling sort_batch exactly once, then return its result unchanged. Never invent ticket facts.",
  model: "scripted",
  tools: [sortBatch],
});

export const workflow = defineWorkflow({
  id: "anti-halu-ticket-sorter",
  name: "Sort support tickets, survive being stopped halfway",
  outputNodeId: "final",
  steps: [
    inputStep(),
    agentStep("first-half", sorterAgent, { inline: true, input: "Sort these tickets:\n{{input.firstText}}" }),
    waitStep("stopped-halfway", {
      resumeKey: "continue",
      reason: "Stopped halfway on purpose: first half sorted and saved. Resume to finish.",
      inputFrom: "nodes.first-half.content",
    }),
    agentStep("second-half", sorterAgent, { inline: true, input: "Sort these tickets:\n{{input.restText}}" }),
    outputStep("final", {
      input: { firstHalf: "{{nodes.first-half.content}}", secondHalf: "{{nodes.second-half.content}}" },
    }),
  ],
});

const STORE = new URL("./.omega-runs.json", import.meta.url).pathname;

export async function start(ticketsPath) {
  const tickets = JSON.parse(readFileSync(ticketsPath, "utf8"));
  const half = Math.ceil(tickets.length / 2);
  const input = {
    firstText: JSON.stringify(tickets.slice(0, half)),
    restText: JSON.stringify(tickets.slice(half)),
  };
  const app = makeApp();
  const run = await app.runWorkflow(workflow, input);
  const store = new FileWorkflowRunStore(STORE);
  const record = await store.save({ workflow: workflow.workflow, input: { input }, run });
  console.log(`run: ${record.id}`);
  console.log(`status: ${record.status} (first ${half} of ${tickets.length} tickets sorted, then stopped)`);
  console.log(`resume with: node sorter.mjs resume ${record.id}`);
  return record;
}

export async function resume(runId) {
  const store = new FileWorkflowRunStore(STORE);
  const { claimId, record } = await claimWaitingWorkflowRun(store, runId, { source: "cli-resume" });
  try {
    const checkpoint = workflowRunCheckpoint(record, "latest");
    const input = {
      ...record.input,
      metadata: { ...record.input.metadata, workflowResumes: { continue: "continue" } },
    };
    const app = makeApp();
    const runner = new AgentWorkflowRunner({ runtime: app.runtime });
    const run = await runner.resume(record.workflow, input, {
      checkpoint,
      previousCheckpoints: workflowRunCheckpointsThrough(record, checkpoint),
    });
    const continued = continueWorkflowRunRecord({
      record, workflow: record.workflow, input, run, checkpointId: checkpoint.id, source: "cli-resume",
    });
    const saved = await saveClaimedWorkflowRun(store, continued, claimId);
    const out = run.output ?? {};
    const pick = (v) => (typeof v === "string" ? JSON.parse(v) : v);
    const first = pick(out.firstHalf ?? out.output?.firstHalf ?? run.nodes?.["first-half"]?.content);
    const second = pick(out.secondHalf ?? out.output?.secondHalf ?? run.nodes?.["second-half"]?.content);
    if (!first || !second) throw new Error(`unexpected run output: ${JSON.stringify(run).slice(0, 2000)}`);
    const merged = {
      total: first.total + second.total,
      counts: Object.fromEntries(
        [...new Set([...Object.keys(first.counts), ...Object.keys(second.counts)])].map((k) => [
          k, (first.counts[k] ?? 0) + (second.counts[k] ?? 0),
        ]),
      ),
      sorted: [...first.sorted, ...second.sorted],
    };
    writeFileSync(new URL("./sorted.json", import.meta.url), JSON.stringify(merged, null, 2));
    console.log(`status: ${saved.status}`);
    console.log(`sorted ${merged.total} tickets -> sorted.json`);
    console.log(JSON.stringify(merged.counts));
    return merged;
  } catch (error) {
    await releaseWorkflowRunClaim(store, runId, claimId);
    throw error;
  }
}

if (process.argv[1] === new URL(import.meta.url).pathname) {
  const [cmd, arg] = process.argv.slice(2);
  if (cmd === "start") await start(arg ?? "tickets.example.json");
  else if (cmd === "resume") await resume(arg);
  else console.log("usage: node sorter.mjs start <tickets.json> | node sorter.mjs resume <runId>");
}
