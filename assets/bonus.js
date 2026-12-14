(() => {
  "use strict";
  const content = document.getElementById("bonus-content");
  const index = document.getElementById("bonus-index");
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
    const path = "data/bonus/catalog.json";
    const [metadata, response] = await Promise.all(
      ["data/benchmark-source-manifest.json", path].map(url => fetch(url, { cache: "no-cache" }))
    );
    if (!metadata.ok || !response.ok) throw new Error("Missing publication");
    const manifest = await metadata.json();
    const rows = manifest.files.filter(row => row.website_path === path);
    const bytes = await response.arrayBuffer();
    const hash = await crypto.subtle.digest("SHA-256", bytes);
    const digest = Array.from(new Uint8Array(hash), b => b.toString(16).padStart(2, "0")).join("");
    if (manifest.repository !== "vLLM-HUST/vllm-hust-benchmark" ||
        manifest.status !== "published-source" || !/^[a-f0-9]{40}$/.test(manifest.commit) ||
        rows.length !== 1 || rows[0].bytes !== bytes.byteLength || rows[0].sha256 !== digest) {
      throw new Error("Bonus publication mismatch");
    }
    const data = JSON.parse(new TextDecoder().decode(bytes));
    if (data.schema !== "bonus-support/v1" || !data.entries?.length) throw new Error("Empty catalog");
    return data.entries;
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

  function model(entry) {
    const article = el("article");
    article.id = entry.id;
    const heading = el("header");
    const title = el("div");
    title.append(el("h2", entry.name), el("p", entry.platform + "  ·  " + entry.date, "meta"));
    heading.append(title, link("./plugins.html#" + entry.id, t("查看 MOD 与兼容性 →", "MOD and compatibility →")));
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
    if (responses.childElementCount) examples.append(responses);
    article.append(heading, examples, el("p", local(entry.verification), "note"));
    if (entry.timing) article.append(timingPanel(entry.id, entry.timing));
    for (const note of entry.notes || []) {
      const details = el("details");
      details.append(el("summary", local(note.title)), el("p", local(note.body)));
      article.append(details);
    }
    const source = el("footer");
    source.append(el("p", entry.environment), el("p",
      t("记录来源", "Source") + " · " + entry.source.repository + " @ " + entry.source.revision.slice(0, 8) +
      (entry.source.visibility === "private" ? t("（私有）", " (private)") : "") + " · " + entry.source.files.join(" · ")),
      link("./data/bonus/catalog.json", t("查看公开记录 ↗", "Public records ↗")));
    if (entry.upstream?.startsWith("https://github.com/")) {
      source.append(link(entry.upstream, t("上游模型 ↗", "Upstream model ↗")));
    }
    article.append(source);
    return article;
  }

  let entries;
  function render() {
    if (entries === undefined) return;
    const open = Array.from(content.querySelectorAll("details"), node => node.open);
    index.replaceChildren();

    try {
      if (!entries) throw new Error("Missing support records");
      index.append(...entries.map(entry => link("#" + entry.id, entry.name)));
      content.replaceChildren(...entries.map(model));
      content.querySelectorAll("details").forEach((node, i) => { node.open = !!open[i]; });
    } catch {
      const error = el("p", t("支持记录暂不可用，请刷新重试。", "Support records are unavailable. Please reload."));
      error.setAttribute("role", "alert");
      content.replaceChildren(error);
    }
    index.append(link("./dataset-introductions.html", t("指定数据集与测试指南 →", "Datasets & test guide →")));
    content.setAttribute("aria-busy", "false");
  }
  window.addEventListener("vllm-hust:langchange", render);
  loadCatalog().then(data => {
    entries = data;
    render();
    if (location.hash) document.getElementById(location.hash.slice(1))?.scrollIntoView();
  }).catch(() => {
    entries = null;
    render();
  });
})();
