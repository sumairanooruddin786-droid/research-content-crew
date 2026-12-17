const $ = id => document.getElementById(id);
const STEPS = [["research", "Research"], ["strategy", "Strategist"], ["writer", "Writer"],
  ["editor", "Editor and fact-check"], ["seo", "SEO"]];
let results = {}, shown = null, busy = false;

function node(tag, text) { const n = document.createElement(tag); if (text !== undefined) n.textContent = text; return n; }
function inline(parent, text) {
  text.split(/(\*\*[^*\n]+\*\*|`[^`\n]+`)/).forEach(piece => {
    if (/^\*\*[^*\n]+\*\*$/.test(piece)) parent.append(node("strong", piece.slice(2, -2)));
    else if (/^`[^`\n]+`$/.test(piece)) parent.append(node("code", piece.slice(1, -1)));
    else if (piece) parent.append(piece);
  });
}
// Small Markdown renderer built with DOM nodes (no innerHTML, so it is safe).
function markdown(target, text) {
  target.replaceChildren();
  let list = null, kind = "";
  const close = () => { list = null; kind = ""; };
  for (const raw of text.split("\n")) {
    const line = raw.trimEnd(), head = line.match(/^(#{1,4}) +(.*)/);
    const item = line.match(/^\s*(?:[-*•]|(\d+)[.)]) +(.*)/);
    if (!line.trim()) { close(); continue; }
    if (/^-{3,}$/.test(line.trim())) { close(); target.append(node("hr")); continue; }
    if (head) { close(); const h = node("h" + Math.min(head[1].length + 1, 4)); inline(h, head[2]); target.append(h); continue; }
    if (item) {
      const type = item[1] ? "ol" : "ul";
      if (type !== kind) { list = node(type); kind = type; target.append(list); }
      const li = node("li"); inline(li, item[2]); list.append(li); continue;
    }
    close(); const p = node("p"); inline(p, line); target.append(p);
  }
}

function tabs() {
  const items = [...STEPS.filter(([k]) => results[k]), ...(results.report ? [["report", "Final report"]] : [])];
  $("tabs").replaceChildren(...items.map(([k, label]) => {
    const b = node("button", label);
    b.setAttribute("aria-pressed", String(k === shown));
    b.onclick = () => show(k);
    return b;
  }));
}
function show(key) {
  shown = key;
  markdown($("view"), results[key]);
  tabs();
  $("actions").hidden = !results.report;
}
function steps(active) {
  $("steps").replaceChildren(...STEPS.map(([k, label]) => {
    const li = node("li", label);
    li.className = results[k] ? "done" : k === active ? "active" : "";
    return li;
  }));
}
const nextStep = () => (STEPS.find(([k]) => !results[k]) || [])[0];

async function run(topic) {
  busy = true; results = {}; shown = null;
  $("form").querySelector(".go").disabled = true;
  $("actions").hidden = true; tabs();
  $("status").textContent = "The crew is working. This can take a few minutes."; steps("research");
  $("view").replaceChildren(node("p", "The Research Agent is searching the web…"));
  try {
    const res = await fetch("/api/run", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({topic})});
    if (!res.ok) throw new Error((await res.json().catch(() => ({}))).error || "Request failed.");
    const reader = res.body.getReader(), dec = new TextDecoder();
    let buf = "";
    for (;;) {
      const {value, done} = await reader.read();
      if (done) break;
      buf += dec.decode(value, {stream: true});
      const lines = buf.split("\n"); buf = lines.pop();
      for (const line of lines.filter(Boolean)) {
        const msg = JSON.parse(line);
        if (msg.error) throw new Error(msg.error);
        if (msg.agent) { results[msg.agent] = msg.text; steps(nextStep()); show(msg.agent); }
        if (msg.report) { results.report = msg.report; show("report"); $("status").textContent = "Your report is ready."; }
      }
    }
    if (!results.report) throw new Error("The crew stopped early. Please try again.");
  } catch (error) { $("status").textContent = error.message; }
  busy = false; $("form").querySelector(".go").disabled = false;
}
$("form").onsubmit = e => {
  e.preventDefault();
  const topic = $("topic").value.trim();
  if (topic.length < 3) { $("status").textContent = "Enter a topic first."; return; }
  if (!busy) run(topic);
};
$("copy").onclick = () => navigator.clipboard.writeText(results.report);
$("save").onclick = () => {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([results.report], {type: "text/markdown"}));
  a.download = "report.md"; a.click();
};
steps(null);
