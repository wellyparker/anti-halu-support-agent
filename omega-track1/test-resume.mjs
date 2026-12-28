// Track 1 test: a NEW task the agent has not seen, stopped halfway, resumed
// in a fresh call — it must still finish, with no ticket lost or duplicated.
import { execFileSync } from "node:child_process";
import { readFileSync, writeFileSync, rmSync } from "node:fs";
import assert from "node:assert";

const unseen = [
  { id: "X-1", subject: "Alamat salah", body: "Paket dikirim ke alamat lama, bisa ubah alamat pengiriman?" },
  { id: "X-2", subject: "Double payment", body: "My card was charged and the invoice shows two payments." },
  { id: "X-3", subject: "Akun terkunci", body: "Tidak bisa masuk akun, verifikasi email gagal terus." },
  { id: "X-4", subject: "???", body: "asdf qwer zxcv" },
  { id: "X-5", subject: "Urgent: broken item", body: "Item arrived broken, need a warranty replacement today." },
];
writeFileSync("tickets.unseen.json", JSON.stringify(unseen));
rmSync(".omega-runs.json", { force: true });
rmSync(".omega-runs.json.encrypted", { force: true });

const startOut = execFileSync("node", ["sorter.mjs", "start", "tickets.unseen.json"], { encoding: "utf8" });
console.log(startOut.trim());
assert.match(startOut, /status: waiting/);
const runId = startOut.match(/run: (\S+)/)[1];

// The start process has exited. Resume is a separate process, like the judges'.
const resumeOut = execFileSync("node", ["sorter.mjs", "resume", runId], { encoding: "utf8" });
console.log(resumeOut.trim());
assert.match(resumeOut, /status: succeeded/);

const result = JSON.parse(readFileSync("sorted.json", "utf8"));
assert.equal(result.total, unseen.length, "every ticket sorted exactly once");
assert.deepEqual(result.sorted.map((s) => s.id).sort(), unseen.map((t) => t.id).sort());
assert.equal(result.sorted.find((s) => s.id === "X-4").queue, "human-review", "unknown escalates, never guessed");
assert.equal(result.sorted.find((s) => s.id === "X-5").priority, "high");
console.log("PASS: new task, stopped halfway, resumed in a new process, finished with no ticket lost.");
