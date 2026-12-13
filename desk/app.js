const $ = (id) => document.getElementById(id);
const el = (parent, tag, text = "", cls = "") => {
  let e = document.createElement(tag);
  e.textContent = text;
  e.className = cls;
  parent.append(e);
  return e;
};
const names = {
  graph: "Sourcepair",
  vector: "Vector RAG",
  second: "Second search",
  title: "Links off",
};
const pct = (v) => (100 * v).toFixed(1) + "%";
const edges = new Map(DB.edges.map(([a, b, s, e]) => [a + "/" + b, [s, e]]));
let i = DB.start,
  arm = "graph",
  visible = [],
  memory = {};
let draft = null;
const current = () => draft || DB.items[i],
  ids = () => current().ranking[arm];
function recordKey() {
  return "sourcepair-v2/" + current().answers[arm].revision;
}
function load() {
  let value = memory[recordKey()];
  try {
    value = value || JSON.parse(localStorage.getItem(recordKey()));
  } catch {}
  $("verdict").value = value?.decision || "Pending review";
  $("notes").value = value?.notes || "";
  $("saved").textContent = value
    ? value.draft
      ? "Unsaved draft in this tab"
      : "Saved on this device"
    : "Check both sources before approving.";
}
function save() {
  const v = { decision: $("verdict").value, notes: $("notes").value };
  memory[recordKey()] = v;
  try {
    localStorage.setItem(recordKey(), JSON.stringify(v));
    $("saved").textContent = "Saved on this device";
  } catch {
    $("saved").textContent = "Saved in this tab. Export to keep a copy.";
  }
}
function markText(node, text, span, answer) {
  let start = -1,
    end = -1,
    cls = "";
  if (span) {
    const chars = Array.from(text);
    if (span[1] <= chars.length) {
      start = chars.slice(0, span[0]).join("").length;
      end = chars.slice(0, span[1]).join("").length;
    }
  } else if (answer && answer.length >= 3) {
    start = text.toLowerCase().indexOf(answer.toLowerCase());
    end = start + answer.length;
    cls = "result";
  }
  if (start < 0) {
    node.textContent = text;
    return;
  }
  node.append(text.slice(0, start));
  el(node, "mark", text.slice(start, end), cls);
  node.append(text.slice(end));
}
function phrase(page, span) {
  if (!span) return "";
  const prefix = Array.from(page.body).slice(0, span[0]).join("");
  return (
    prefix.match(
      /\b(directed by|written by|founded by|son of|daughter of|married to|composed by|produced by|played by|published by|born in|located in|created by|edited by|starring|also known as)\s+$/i,
    )?.[0] || ""
  );
}
function render() {
  const item = current(),
    pred = item.answers[arm].pred,
    [a, b] = ids(),
    left = DB.docs[a],
    right = DB.docs[b];
  $("picker").value = String(i);
  $("caption").textContent = draft
    ? "Your draft · Manual review"
    : DB.summary
      ? "Clue " + (i + 1) + " of " + DB.items.length + " · Recorded review"
      : "Imported clue · Private archive";
  $("clue").textContent = item.question;
  $("prediction").textContent =
    pred === "UNKNOWN"
      ? "Not established"
      : pred === "INCOMPLETE"
        ? "No answer"
        : pred;
  $("comparison").textContent = draft
    ? "Supplied by you · Check both passages"
    : DB.summary
      ? "Answer key · " +
        item.gold +
        (item.answers[arm].exact ? "  ✓" : "  ·  Check manually")
      : "No answer key supplied";
  $("switch").replaceChildren();
  $("switch").classList.toggle("compare", !!DB.summary);
  $("switch").hidden = !!draft;
  for (const [k, label] of Object.entries(names)) {
    if (draft) break;
    const btn = el($("switch"), "button", label, k === arm ? "on" : "");
    if (DB.summary) {
      const x = item.answers[k];
      btn.textContent = "";
      el(btn, "span", label, "armName");
      el(
        btn,
        "b",
        x.pred === "UNKNOWN" ? "No answer" : x.pred,
        x.exact ? "match" : "check",
      );
      const line = el(
        btn,
        "span",
        item.ranking[k].map((j) => DB.docs[j].title).join(" · "),
        "pairNames",
      );
      line.title = line.textContent;
      btn.setAttribute(
        "aria-label",
        label + " " + x.pred + " " + line.textContent,
      );
    }
    btn.setAttribute("aria-pressed", k === arm);
    btn.onclick = () => {
      arm = k;
      render();
      $("switch").querySelector(".on").focus({ preventScroll: true });
    };
  }
  const f = edges.get(a + "/" + b),
    r = edges.get(b + "/" + a),
    linked = arm === "graph" && (f || r);
  $("pinned").hidden = !!draft;
  $("method").textContent = draft
    ? "Archive keywords + stored mentions"
    : {
        graph: "BGE + title match + stored mentions",
        title: "Same ranking without mention links",
        vector: "Two closest excerpts by meaning",
        second: "Dense search repeated from the first hit",
      }[arm];
  const path = $("path");
  path.replaceChildren();
  $("pinned").textContent =
    names[arm] + " · " + $("prediction").textContent + "  ↑";
  const relation = linked ? phrase(f ? left : right, linked) : "";
  el(path, "strong", left.title);
  el(
    path,
    "i",
    linked
      ? f
        ? relation.trim() || "mentions"
        : "mentioned by"
      : arm === "graph"
        ? "no direct link"
        : "and",
  );
  el(path, "strong", right.title);
  el(path, "span", linked ? "SelfGraph · HydraDB" : "Two search results");
  $("sources").replaceChildren();
  ids().forEach((j, k) => {
    const page = DB.docs[j],
      article = el($("sources"), "article"),
      bar = el(article, "div", "", "row");
    el(bar, "div", k ? "Source B" : "Source A", "label");
    if (page.url) {
      const l = el(bar, "a", "Open original ↗");
      l.href = page.url;
      l.target = "_blank";
      l.rel = "noopener noreferrer";
    } else el(bar, "small", "Archive record " + (j + 1));
    el(article, "h3", page.title);
    const hit = linked ? (k ? (f ? null : r) : f) : null;
    const span = hit ? [hit[0] - Array.from(relation).length, hit[1]] : null;
    const p = el(article, "p");
    markText(p, page.shown, span, pred);
    if (page.body !== page.shown) {
      el(p, "span", " …");
      const d = el(article, "details");
      el(
        d,
        "summary",
        span && span[1] > Array.from(page.shown).length
          ? "Mention outside reader excerpt · inspect"
          : "Read full archive passage",
      );
      markText(el(d, "p"), page.body, span, pred);
    }
  });
  load();
}
$("pinned").onclick = () => $("switch").scrollIntoView({ block: "center" });
function filter() {
  const term = $("search").value.toLowerCase().trim();
  visible = DB.items
    .map((_, n) => n)
    .filter((n) => {
      const x = DB.items[n];
      return (
        !term ||
        x.question.toLowerCase().includes(term) ||
        Object.values(x.ranking)
          .flat()
          .some((j) => DB.docs[j].title.toLowerCase().includes(term))
      );
    });
  $("picker").replaceChildren();
  for (const n of visible)
    $("picker").add(new Option(n + 1 + " · " + DB.items[n].question, n));
  if (!visible.length)
    $("picker").add(new Option("No matches. Clear search to reset.", ""));
  for (const k of ["picker", "prev", "next"])
    $(k).disabled = visible.length === 0;
  for (const child of $("workspace").children) {
    if (child.id !== "filters") child.hidden = !visible.length;
  }
  if (!visible.length) {
    $("picker").selectedIndex = 0;
    return;
  }
  if (visible.length && !visible.includes(i)) i = visible[0];
  render();
}
function move(step) {
  i = visible[(visible.indexOf(i) + step + visible.length) % visible.length];
  render();
}
$("prev").onclick = () => move(-1);
$("next").onclick = () => move(1);
$("search").oninput = filter;
$("picker").onchange = (e) => {
  i = +e.target.value;
  render();
};
$("miss").onclick = () => {
  for (let n = 1; n <= DB.items.length; n++) {
    const j = (i + n) % DB.items.length,
      x = DB.items[j].answers;
    if (!x.graph.exact && x.vector.exact) {
      i = j;
      arm = "graph";
      $("search").value = "";
      filter();
      break;
    }
  }
};
for (const id of ["verdict", "notes"])
  $(id).oninput = () => {
    memory[recordKey()] = {
      decision: $("verdict").value,
      notes: $("notes").value,
      draft: true,
    };
    $("saved").textContent = "Unsaved draft in this tab";
  };
$("save").onclick = save;
$("export").onclick = () => {
  const x = current(),
    review = {
      question: x.question,
      method: draft ? "Manual review using stored mentions" : names[arm],
      answer: x.answers[arm].pred,
      decision: $("verdict").value,
      notes: $("notes").value,
      path: Array.from($("path").children)
        .slice(0, 3)
        .map((e) => e.textContent),
      sources: ids().map((j) => ({ record: j + 1, ...DB.docs[j] })),
    };
  const url = URL.createObjectURL(
    new Blob([JSON.stringify(review, null, 2)], { type: "application/json" }),
  );
  const link = document.createElement("a");
  link.href = url;
  link.download = draft
    ? "sourcepair-draft.json"
    : "sourcepair-" + (i + 1) + ".json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 2000);
};
function tab(id) {
  for (const k of ["new", "desk", "bench"])
    $(k).classList.toggle("on", k === id);
  $("stats").hidden = id !== "bench";
  $("compose").hidden = id !== "new";
  $("workspace").hidden = id !== "desk" && !(id === "new" && draft);
  $("filters").hidden = id !== "desk" || !DB.summary;
  if (id === "desk") {
    draft = null;
    filter();
  }
  if (id === "new") $("draft").focus();
}
for (const id of ["new", "desk", "bench"]) $(id).onclick = () => tab(id);
function neighbors(a) {
  const links = new Set();
  for (const [u, v] of DB.edges) {
    if (u === a) links.add(v);
    if (v === a) links.add(u);
  }
  return [...links].sort((u, v) => u - v);
}
function clearDraft() {
  draft = null;
  $("workspace").hidden = true;
  $("feedback").textContent = "";
}
function resetLinks() {
  clearDraft();
  const choices = $("neighbor");
  choices.replaceChildren();
  if ($("anchor").value !== "") {
    for (const j of neighbors(+$("anchor").value))
      choices.add(new Option(DB.docs[j].title, j));
  }
  choices.disabled = !choices.length;
  if (!choices.length) choices.add(new Option("No linked record", ""));
}
function findEvidence(e) {
  e.preventDefault();
  clearDraft();
  const question = $("draft").value.trim(),
    pred = $("proposal").value.trim();
  const reject = (msg) => {
    $("feedback").textContent = msg;
  };
  if (!question || !pred) return reject("Enter a clue and proposed answer.");
  if ($("anchor").value === "") {
    const terms = [
      ...new Set(question.toLowerCase().match(/[\p{L}\p{N}]+/gu)),
    ].filter(
      (t) =>
        t.length > 2 &&
        ![
          "the",
          "and",
          "was",
          "who",
          "what",
          "which",
          "from",
          "where",
          "when",
          "whose",
          "for",
        ].includes(t),
    );
    const scores = DB.docs
      .map(({ title, body }, j) => {
        const name = title.toLowerCase(),
          words = new Set(
            (name + " " + body.toLowerCase()).match(/[\p{L}\p{N}]+/gu),
          );
        const score = terms.reduce((sum, t) => sum + (words.has(t) ? 1 : 0), 0);
        return {
          j,
          score:
            score +
            (score && question.toLowerCase().includes(name)
              ? name.length + 10
              : 0),
        };
      })
      .sort((a, b) => b.score - a.score);
    if (!scores[0].score)
      return reject(
        "No match. Pick a starting article or try a different name.",
      );
    $("anchor").value = String(scores[0].j);
    resetLinks();
  }
  if ($("neighbor").value === "")
    return reject(
      "This article has no stored mention. Choose another starting article.",
    );
  const pair = [+$("anchor").value, +$("neighbor").value];
  draft = {
    question,
    ranking: { graph: pair },
    answers: {
      graph: {
        pred,
        revision: JSON.stringify([
          question,
          pred,
          pair.map((j) => DB.docs[j].body),
          pair,
        ]),
      },
    },
  };
  arm = "graph";
  $("workspace").hidden = false;
  for (const child of $("workspace").children)
    child.hidden = child.id === "filters";
  $("feedback").textContent =
    "Inspect the highlighted mention and check the proposed answer before signing off.";
  render();
}
$("compose").onsubmit = findEvidence;
$("anchor").onchange = resetLinks;
$("neighbor").onchange = clearDraft;
$("proposal").oninput = clearDraft;
$("draft").oninput = () => {
  $("anchor").value = "";
  resetLinks();
};
$("example").onclick = () => {
  $("draft").value =
    "What was the surname of the mother of the director of Brenda Brave?";
  $("proposal").value = "Laretei";
  $("draft").oninput();
  $("compose").requestSubmit();
};
const s = DB.summary;
if (s) {
  $("new").hidden = false;
  $("anchor").add(new Option("Find the closest article", ""));
  DB.docs.forEach((d, j) =>
    $("anchor").add(new Option(d.title + " · " + (j + 1), j)),
  );
  resetLinks();
  $("workspace").hidden = false;
  $("credit").innerHTML =
    'Recorded answers · <a href="https://huggingface.co/datasets/alabnii/morehopqa">MoreHopQA</a> and <a href="https://hotpotqa.github.io/">HotpotQA</a> · Wikipedia excerpts. Highlighting shows text matches. Check each claim independently.';
  $("stats").innerHTML =
    `<div class="label">MoreHopQA · verified test · custom retrieval</div><h1>How often did the reader get the answer right?</h1><p>We pooled the supplied articles and added similar-title distractors. Every method searched ${s.records.toLocaleString()} records for the same ${s.questions.toLocaleString()} questions. GPT-6.3 Astra read two excerpts each time.</p>
 ${["graph", "second", "vector", "title"].map((k) => `<div class="row"><b>${names[k]}</b><b>${pct(s[k].exact)}</b></div><div class="track"><div style="width:${pct(s[k].exact)};${k === "graph" ? "background:var(--green)" : ""}"></div></div>`).join("")}
 <p>Sourcepair fixed ${s.exact_vs_vector.wins} vector mistakes and introduced ${s.exact_vs_vector.losses}. Its exact-match gain was ${(100 * s.exact_vs_vector.gain).toFixed(1)} points. The 95% interval was ${s.exact_vs_vector.interval.map((x) => (x * 100).toFixed(1)).join(" to ")} points across ${s.pairs} distinct title pairs.</p>
 <h2>Sources and reader cost</h2><div class="scroll"><table><thead><tr><th>Method</th><th>Both titles</th><th>Answer + titles</th><th>USD / clue</th><th>API mean</th><th>Warm retrieval</th></tr></thead><tbody>${Object.keys(
   names,
 )
   .map(
     (k) =>
       `<tr><td>${names[k]}</td><td>${pct(s[k].both)}</td><td>${pct(s[k].joint)}</td><td>$${s[k].cost.toFixed(5)}</td><td>${s[k].seconds.toFixed(2)} s</td><td>${(1000 * DB.timing.warm[k]).toFixed(1)} ms</td></tr>`,
   )
   .join("")}</tbody></table></div>
 <p>Both titles means the retrieved titles match the expected pair. It does not prove that the excerpts support the answer. Links off keeps title matching but removes the mention bonus. Second search uses the first result as another dense query.</p><small>Same prompt and 160-token limit per passage. The original dataset provides the correct documents. This is a harder pooled search experiment, separate from its supplied-context task. Warm retrieval excludes graph loading and uses batched question encoding.</small>`;
} else {
  $("filters").hidden = true;
  $("bench").hidden = true;
  $("credit").textContent =
    "Imported material · The local file includes the supplied source texts. Check the original pages before approving.";
}
filter();
if (s && location.hash === "#new") tab("new");
