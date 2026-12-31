(() => {
  "use strict";
  const content = document.getElementById("bonus-content");
  const language = () => window.vllmHustSite.getCurrentLang();
  const t = (zh, en) => language() === "zh" ? zh : en;
  const local = text => text[language()];
  const el = (tag, text, className) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text != null) node.textContent = text;
    return node;
  };
  const link = (href, text) => {
    const node = el("a", text);
    node.href = href;
    return node;
  };

  async function loadCatalog() {
    const paths = ["data/bonus/catalog.json", "data/ecosystem.json", "data/mod-taxonomy.json"];
    const [metadata, ...files] = await Promise.all(
      ["data/benchmark-source-manifest.json", ...paths].map(url => fetch(url, { cache: "no-cache" }))
    );
    if (!metadata.ok || files.some(file => !file.ok)) throw new Error("Missing publication");
    const manifest = await metadata.json();
    if (manifest.repository !== "vLLM-HUST/vllm-hust-benchmark" ||
        manifest.status !== "published-source" || !/^[a-f0-9]{40}$/.test(manifest.commit)) {
      throw new Error("Invalid publication");
    }
    const [data, ecosystem, taxonomy] = await Promise.all(files.map(async (file, i) => {
      const rows = manifest.files.filter(row => row.website_path === paths[i]);
      const bytes = await file.arrayBuffer();
      const hash = await crypto.subtle.digest("SHA-256", bytes);
      const digest = Array.from(new Uint8Array(hash), b => b.toString(16).padStart(2, "0")).join("");
      if (rows.length !== 1 || rows[0].bytes !== bytes.byteLength || rows[0].sha256 !== digest) {
        throw new Error("Bonus publication mismatch");
      }
      return JSON.parse(new TextDecoder().decode(bytes));
    }));
    if (data.schema !== "bonus-support/v1") throw new Error("Invalid catalog");

    // Only reviewed task MODs opt in via bonus_url. A benchmark citing a MOD is not an opt-in.
    const tasks = data.groups.find(group => group.id === "tasks")?.items || [];
    const mods = [];
    for (const component of ecosystem.components) {
      const { id } = component;
      if (!component.public_surface || component.bonus_url !== "./bonus.html#" + id ||
          taxonomy.components[id]?.kind !== "runtime_mod") continue;
      const task = tasks.find(item => item.id === id &&
        item.sources.some(source => source.kind === "mod" && source.key === id));
      const entry = data.entries.find(item => item.id === id) || task?.example;
      if (entry?.id !== id) continue;
      const report = task?.sources.find(source => source.kind === "report");
      const reportUrl = report && /^[a-z0-9][a-z0-9_.-]*$/.test(report.key) &&
        /^[a-f0-9]{40}$/.test(data.evidence_revision)
        ? "https://github.com/vLLM-HUST/llm-workloads-and-benchmarks/blob/" +
          data.evidence_revision + "/reports/" + report.key + "/README.md" : null;
      mods.push({ entry, task, reportUrl });
    }
    if (!mods.length) throw new Error("No published task MODs");
    return mods;
  }

  function timingPanel(id, timing) {
    const section = el("section", null, "timing");
    section.id = id + "-performance";
    const pairs = timing.pairs;
    const mean = values => values.reduce((a, b) => a + b, 0) / values.length;
    const start = mean(pairs[0].before);
    const end = mean(pairs.at(-1).after);
    const summary = el("div", null, "timing-summary");
    const introduction = el("div");
    introduction.append(el("h3", local(timing.title)), el("p", timing.recipe, "meta"),
      el("p", local(timing.insight)));
    const chart = el("div", null, "comparison");
    chart.append(el("strong", t("研发首尾 · 单张热态均值", "Development endpoints · warm mean per image")));
    for (const [name, value] of [[t("起点", "Start"), start], [t("最终", "Final"), end]]) {
      const row = el("div", null, "bar-row");
      const track = el("div", null, "track");
      const bar = el("span");
      bar.style.width = (value / Math.max(start, end)) * 100 + "%";
      track.append(bar);
      row.append(el("span", name), track, el("b", value.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + " s"));
      chart.append(row);
    }
    summary.append(introduction, chart);
    section.append(summary, el("p", local(timing.scope), "note"));

    const table = el("table");
    const header = table.createTHead().insertRow();
    for (const label of [t("改动与实验版本", "Change and revision"), t("旧路径（秒）", "Before (s)"), t("新路径（秒）", "After (s)")]) {
      const th = el("th", label);
      th.scope = "col";
      header.append(th);
    }
    const body = table.createTBody();
    for (const pair of pairs) {
      const row = body.insertRow();
      const label = el("th", local(pair.change));
      label.scope = "row";
      label.append(el("code", pair.revision));
      row.append(label);
      for (const values of [pair.before, pair.after]) {
        row.insertCell().textContent = (pair.approximate ? "≈ " : "") +
          values.map(n => n.toFixed(pair.approximate ? 1 : 2)).join(" / ");
      }
    }
    const details = el("details");
    details.append(el("summary", t("逐项对照", "Paired measurements") + " (" + pairs.length + ")"),
      el("p", local(timing.method)), table);
    section.append(details);
    return section;
  }

  function resultList(results) {
    const list = el("dl", null, "task-results");
    for (const row of results) {
      const cell = el("div");
      cell.append(el("dt", row.label), el("dd", local(row.status)));
      list.append(cell);
    }
    return list;
  }

  function residentPanel(data) {
    const section = el("section", null, "resident-t2i");
    const results = el("dl", null, "task-results");
    const rounds = el("details");
    rounds.append(el("summary", t("逐轮均值（秒/张）", "Per-run means (s/image)")));
    for (const row of data.rows) {
      const label = local(row.label);
      const cell = el("div");
      const seconds = row.off_s.toFixed(3) + " → " + row.on_s.toFixed(3);
      cell.append(el("dt", label), el("dd", seconds + t(" 秒/张", " s/image")),
        el("dd", t("耗时降低 ", "Latency down ") + row.reduction_pct.toFixed(2) + "% · " +
          row.pairs + t(" 对", " pairs")));
      results.append(cell);
      const means = row.off_round_s.map((value, i) =>
        value.toFixed(4) + " → " + row.on_round_s[i].toFixed(4));
      rounds.append(el("strong", label), el("p", means.join(" · ")));
    }
    section.append(el("h3", local(data.title)), el("p", data.recipe, "meta"),
      el("p", t("原版 → 合并版开启 NZ，越低越好", "Original → merged with NZ enabled, lower is better")),
      results, el("p", local(data.scope), "note"), rounds);
    return section;
  }

  function exampleDialog(entry, task, reportUrl) {
    const dialog = el("dialog");
    dialog.id = entry.id + "-examples";
    const heading = el("header");
    const title = el("h3", entry.name);
    title.id = dialog.id + "-title";
    dialog.setAttribute("aria-labelledby", title.id);
    const close = el("button", t("关闭 ×", "Close ×"));
    close.type = "button";
    // Only an explicit dismissal consumes the link. A navigation-driven
    // close event can arrive between a later popstate and its hashchange.
    function dismiss() {
      const target = document.getElementById(location.hash.slice(1));
      if (dialog.contains(target)) {
        history.replaceState(history.state, "", location.pathname + location.search);
      }
      dialog.close();
    }
    close.addEventListener("click", dismiss);
    dialog.addEventListener("cancel", (event) => {
      event.preventDefault();
      dismiss();
    });
    heading.append(title, close);
    dialog.append(heading, el("p", entry.platform + "  ·  " + entry.date, "meta"));
    if (task) dialog.append(el("p", local(task.summary)));
    if (entry.resident_t2i) dialog.append(residentPanel(entry.resident_t2i));
    const examples = el("div", null, "examples");
    for (const sample of entry.samples || []) {
      const figure = el("figure");
      const img = el("img");
      img.width = img.height = 512;
      img.alt = local(sample.description);
      img.src = "./data/bonus/" + encodeURIComponent(sample.image);
      const caption = el("figcaption");
      caption.append(el("strong", local(sample.title)), el("p", local(sample.description)));
      figure.append(img, caption);
      examples.append(figure);
    }
    const responses = el("div", null, "responses");
    for (const response of entry.responses || []) {
      const item = el("section");
      item.append(el("strong", local(response.title)), el("p", local(response.prompt)), el("blockquote", response.answer));
      responses.append(item);
    }
    if (entry.results?.length) examples.append(resultList(entry.results));
    if (responses.childElementCount) examples.append(responses);
    dialog.append(examples, el("p", local(entry.verification), "note"));
    if (entry.timing) dialog.append(timingPanel(entry.id, entry.timing));
    for (const note of entry.notes || []) {
      const details = el("details");
      details.append(el("summary", local(note.title)), el("p", local(note.body)));
      dialog.append(details);
    }
    const source = el("footer");
    source.append(el("p", entry.environment), el("p",
      t("记录来源", "Source") + " · " + entry.source.repository + " @ " + entry.source.revision.slice(0, 8) +
      (entry.source.visibility === "private" ? t("（私有）", " (private)") : "") + " · " + entry.source.files.join(" · ")),
      link("./data/bonus/catalog.json", t("查看公开记录 ↗", "Public records ↗")));
    if (entry.id === "internlumina-u2") {
      source.append(link("./engine.html#lumina", t("专用引擎整合进度 →", "Specialized engine status →")));
    }
    if (entry.id === "scientist-vllm") {
      source.append(link("./engine.html#bio-vllm", t("Bio-vLLM 引擎组成 →", "Bio-vLLM components →")));
      source.append(link("https://vllm-hust.github.io/scientist-lightweight-vllm-pages/",
        t("Bio-vLLM 项目展示 ↗", "Bio-vLLM showcase ↗")));
    }
    if (reportUrl) source.append(link(reportUrl, t("实验报告 ↗", "Run report ↗")));
    if (entry.upstream?.startsWith("https://github.com/")) {
      source.append(link(entry.upstream, t("上游模型 ↗", "Upstream model ↗")));
    }
    dialog.append(source);
    return dialog;
  }

  function modCard({ entry, task, reportUrl }) {
    const card = el("article", null, "mod-card");
    card.id = entry.id;
    const title = el("h2", entry.name);
    title.id = entry.id + "-title";
    card.setAttribute("aria-labelledby", title.id);
    const summary = entry.results?.length && task ? local(task.summary) : entry.id === "swarmevolve"
      ? t("为数学问题生成多个候选程序，逐轮评分并改进代码。",
          "Generate candidate programs for math problems, score them and refine the code over successive rounds.")
      : [...(entry.samples || []), ...(entry.responses || [])].map(item => local(item.title)).join(t("、", ", "));
    const preview = el("div", null, "preview");
    for (const sample of entry.samples || []) {
      const img = el("img");
      img.alt = local(sample.description);
      img.src = "./data/bonus/" + encodeURIComponent(sample.image);
      img.width = img.height = 512;
      preview.append(img);
    }
    if (entry.results?.length) preview.append(resultList(entry.results));
    const dialog = exampleDialog(entry, task, reportUrl);
    const show = el("button", entry.results?.length ? t("查看验证范围", "Validation details")
      : t("查看样例与实测", "Examples and results"));
    show.type = "button";
    show.setAttribute("aria-haspopup", "dialog");
    show.setAttribute("aria-controls", dialog.id);
    show.addEventListener("click", () => {
      dialog.showModal();
      dialog.scrollTop = 0;
    });
    const actions = el("div", null, "actions");
    actions.append(show, link("./plugins.html#" + entry.id, t("MOD 详情 →", "MOD details →")));
    card.append(title, el("p", summary, "description"), preview,
      el("p", entry.platform, "meta"), actions, dialog);
    return card;
  }

  let catalog;
  function render() {
    document.getElementById("bonus-mods").textContent = t("全部 MOD →", "All MODs →");
    if (catalog === undefined) return;
    const open = Array.from(content.querySelectorAll("details"), node => node.open);
    try {
      content.replaceChildren(...catalog.map(modCard));
      content.querySelectorAll("details").forEach((node, i) => { node.open = !!open[i]; });
    } catch {
      const error = el("p", t("MOD 样例暂不可用，请刷新重试。", "MOD examples are unavailable. Please reload."));
      error.setAttribute("role", "alert");
      content.replaceChildren(error);
    }
    content.setAttribute("aria-busy", "false");
  }
  function revealTarget() {
    const key = location.hash.slice(1);
    const aliases = new Map([
      ["bio-vllm", "scientist-vllm"],
      ["bio-compose", "scientist-vllm"],
      ["bio-compose-examples", "scientist-vllm-examples"]
    ]);
    const target = document.getElementById(aliases.get(key) || key);
    const dialog = content.contains(target) ? target.closest("dialog") : null;
    for (const current of content.querySelectorAll("dialog[open]")) {
      if (current !== dialog) current.close();
    }
    if (!target || !content.contains(target)) return;
    if (aliases.has(key)) history.replaceState(history.state, "", "#" + target.id);
    if (dialog && !dialog.open) {
      dialog.showModal();
      dialog.scrollTop = 0;
    }
    target.scrollIntoView();
  }
  window.addEventListener("hashchange", revealTarget);
  window.addEventListener("vllm-hust:langchange", render);
  loadCatalog().then(data => {
    catalog = data;
    render();
    revealTarget();
  }).catch(() => {
    catalog = null;
    render();
  });
})();
