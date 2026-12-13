const $ = (id) => document.getElementById(id);
const { docs, summary: s, labels, routes } = window.reviewData;
const names = {
  Entailment: "Supported",
  Contradiction: "Contradicted",
  NotMentioned: "Not established",
  Invalid: "No valid answer",
};
const armName = {
  graph: "Graph",
  vector: "Vector RAG",
  direct: "Issue matches",
};
const percent = (n) => (100 * n).toFixed(1) + "%";
const option = (el, text, val) => el.add(new Option(text, val));
for (const doc of docs)
  option($("agreement"), "NDA " + String(doc.id).padStart(3, "0"), doc.id);
for (const [k, v] of Object.entries(labels))
  option($("question"), v.short_description, k);
let arm = "graph";
$("agreement").value = docs.some((d) => d.id === 6) ? 6 : docs[0].id;
$("question").value = "nda-12";
function current() {
  const d = docs.find((x) => String(x.id) === $("agreement").value),
    k = $("question").value;
  return [d, k, d.answers[k], d.rows[k][arm]];
}
function jump(i, explicit = true) {
  const p = $("s" + i),
    target = $("source");
  target.querySelector(".focus")?.classList.remove("focus");
  p.classList.add("focus");
  target.scrollTop = p.offsetTop - target.offsetTop - 80;
  if (explicit && innerWidth < 821)
    target.parentElement.scrollIntoView({ block: "start" });
}
function add(parent, tag, text, cls) {
  const el = document.createElement(tag);
  el.textContent = text;
  if (cls) el.className = cls;
  $(parent).append(el);
  return el;
}
function render() {
  const [d, k, a, ids] = current(),
    view = a[arm];
  $("status").textContent = "Recorded result";
  $("claim").textContent = labels[k].hypothesis;
  $("filename").textContent = "NDA " + d.id + " / " + d.spans.length + " spans";
  $("filename").title = d.name;
  for (const id of ["choices", "source", "path", "truth", "quotes"])
    $(id).replaceChildren();
  for (const mode of ["graph", "vector"]) {
    const b = add(
      "choices",
      "button",
      armName[mode],
      arm === mode ? "active" : "",
    );
    b.setAttribute("aria-pressed", arm === mode);
    const value = document.createElement("b");
    value.textContent = names[a[mode].pred];
    b.append(value);
    b.onclick = () => {
      arm = mode;
      render();
    };
  }
  add("truth", "span", "Gold answer · " + names[a.gold]);
  add(
    "truth",
    "span",
    view.pred === a.gold ? "Matches gold" : "Review mismatch",
  );
  const child = d.rows[k].direct
    .slice(0, 2)
    .find(
      (i) =>
        ids.includes(i) &&
        ids.includes(d.parents[i]) &&
        d.links.some(([t, j]) => j === i && routes[k].includes(t)),
    );
  const seed =
    child ??
    ids.find((i) => d.links.some(([t, j]) => j === i && routes[k].includes(t)));
  const topic = d.links.find(
    ([t, j]) => j === seed && routes[k].includes(t),
  )?.[0];
  $("pathLabel").textContent =
    arm === "graph" ? "Evidence path" : "Retrieval method";
  if (arm === "graph" && topic) {
    add("path", "span", topic);
    add("path", "small", "matches");
    add("path", "button", "§ " + seed).onclick = () => jump(seed);
    if (child !== undefined) {
      add("path", "small", "governed by");
      add("path", "button", "§ " + d.parents[child]).onclick = () =>
        jump(d.parents[child]);
    }
  } else
    add(
      "path",
      "span",
      arm === "graph"
        ? "No matching issue in top three · vector fallback"
        : "Three closest passages by cosine similarity",
    );
  d.spans.forEach((text, i) => {
    const p = add(
      "source",
      "p",
      text,
      view.cites.includes(i) ? "cited" : ids.includes(i) ? "hit" : "",
    );
    p.dataset.no = i;
    p.id = "s" + i;
  });
  for (const i of [...new Set([...view.cites, ...ids])]) {
    const q = add("quotes", "button", "", "quote"),
      title = document.createElement("b"),
      p = document.createElement("p");
    title.textContent =
      "§ " +
      i +
      "   ·   " +
      (view.cites.includes(i) ? "Cited by reader" : "Retrieved only");
    p.textContent = d.spans[i];
    q.append(title, p);
    q.onclick = () => jump(i);
  }
  $("timing").textContent =
    "Model call · " + view.seconds.toFixed(2) + " s · $" + view.cost.toFixed(5);
  jump(view.cites.length ? Math.min(...view.cites) : ids[0], false);
}
$("question").onchange = $("agreement").onchange = render;
$("loss").onclick = () => {
  const [doc, key] = current();
  const all = docs.flatMap((d) =>
    Object.entries(d.answers).map(([k, x]) => [d, k, x]),
  );
  const i = all.findIndex(([d, k]) => d === doc && k === key);
  const next = [...all.slice(i + 1), ...all.slice(0, i + 1)].find(
    ([, k, x]) => x.graph.pred !== x.gold && x.vector.pred === x.gold,
  );
  if (next) {
    $("agreement").value = next[0].id;
    $("question").value = next[1];
    arm = "graph";
    render();
  }
};
$("copy").onclick = async () => {
  const [d, k, a, ids] = current();
  const text = [
    "NDA " + d.id + " / " + d.name,
    labels[k].hypothesis,
    armName[arm] + " · " + names[a[arm].pred],
    ...ids.map(
      (i) =>
        "§ " +
        i +
        " " +
        (a[arm].cites.includes(i) ? "[cited] " : "") +
        d.spans[i],
    ),
  ].join("\n\n");
  try {
    await navigator.clipboard.writeText(text);
    $("copy").textContent = "Copied";
  } catch {
    window.prompt("Copy findings", text);
  }
  setTimeout(() => ($("copy").textContent = "Copy findings"), 1600);
};
function tab(bench) {
  $("desk").hidden = bench;
  $("metrics").hidden = !bench;
  $("review").classList.toggle("active", !bench);
  $("benchmark").classList.toggle("active", bench);
}
$("review").onclick = () => tab(false);
$("benchmark").onclick = () => tab(true);
$("metrics").innerHTML =
  `<div class="label">ContractNLI · ${s.documents === 123 ? "Full official test split" : "Partial evaluation"}</div>
<h1>Does following the clause change the answer?</h1>
<div class="stat">${((s.graph.accuracy - s.vector.accuracy) * 100).toFixed(1)} percentage points</div>
<p>Across ${s.questions.toLocaleString()} questions on ${s.documents} NDAs, the graph corrected ${s.wins} vector errors and introduced ${s.losses} errors. The paired 95% interval by agreement is ${s.interval.map((x) => (x * 100).toFixed(1)).join(" to ")} points.</p>
<div class="scroll"><table><thead><tr><th>Method</th><th>Accuracy</th><th>USD / question</th><th>Mean API time</th><th>p95 API time</th></tr></thead><tbody>${["graph", "vector"].map((a) => `<tr><td>${armName[a]}</td><td>${percent(s[a].accuracy)}</td><td>$${s[a].cost.toFixed(5)}</td><td>${s[a].mean.toFixed(2)} s</td><td>${s[a].p95.toFixed(2)} s</td></tr>`).join("")}</tbody></table></div>
<h2>How much supporting text did each method find?</h2><p>Mean recall at three spans for ${s.evidenced} questions with labeled evidence.</p>
${Object.entries({
  vector: "BGE vector search",
  nearby: "Best hit and neighbors",
  direct: "Vector plus issue matches",
  graph: "Issue matches plus governing clauses",
})
  .map(
    ([k, n]) =>
      `<div class="row">${n}<b>${percent(s.recall[k])}</b></div><div class="track"><div style="width:${percent(s.recall[k])}"></div></div>`,
  )
  .join("")}
<p>Each reader saw three spans from the same NDA and the same hypothesis. Both used GPT-6.3 Astra at low effort. Most of the recall gain comes from domain rules. Following governing clauses changed ${s.changed} prompts. It corrected ${s.structural_wins} answers and introduced ${s.structural_losses} errors compared with issue matching alone, which scored ${percent(s.direct.accuracy)}.</p><h2>Did the answer cite every required passage?</h2><p>In a follow-up check on ${s.evidenced} questions with gold evidence, vector search gave ${s.vector.complete_citations} correct answers citing every labeled passage. Issue matching gave ${s.direct.complete_citations} and the full graph gave ${s.graph.complete_citations}. Extra citations were allowed.</p><small>Times cover the API request. Local indexing and retrieval are separate. Repeated runs can vary.</small>`;
render();
