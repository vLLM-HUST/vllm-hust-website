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
    return data;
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

  function exampleDialog(entry) {
    const dialog = el("dialog");
    dialog.id = entry.id + "-examples";
    const heading = el("header");
    const title = el("h3", entry.name);
    title.id = dialog.id + "-title";
    dialog.setAttribute("aria-labelledby", title.id);
    const close = el("button", t("关闭 ×", "Close ×"));
    close.type = "button";
    close.addEventListener("click", () => dialog.close());
    heading.append(title, close);
    dialog.append(heading, el("p", entry.platform + "  ·  " + entry.date, "meta"));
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
    if (entry.upstream?.startsWith("https://github.com/")) {
      source.append(link(entry.upstream, t("上游模型 ↗", "Upstream model ↗")));
    }
    dialog.append(source);
    return dialog;
  }

  function evidence(source, revision) {
    const { kind, key } = source;
    if (!/^[a-z0-9][a-z0-9_.-]*$/.test(key)) throw new Error("Invalid evidence key");
    switch (kind) {
      case "publication":
        return link("./data/" + key, key.endsWith("_evidence.json") ?
          t("逐次记录 ↗", "Run logs ↗") : t("数据记录 ↗", "Data ↗"));
      case "report":
        return link("https://github.com/vLLM-HUST/llm-workloads-and-benchmarks/blob/" +
          revision + "/reports/" + key + "/README.md", t("实验报告 ↗", "Run report ↗"));
      case "mod":
        return link("./plugins.html#" + key, "MOD · " + key + " →");
      case "showcase":
        return link("https://vllm-hust.github.io/" + key + "/", t("项目展示 ↗", "Project site ↗"));
      default:
        throw new Error("Unknown evidence type");
    }
  }

  function taskExample(entry) {
    const tasks = [...(entry.samples || []), ...(entry.responses || [])].map(task => local(task.title));
    return {
      id: entry.id,
      name: entry.name,
      summary: entry.platform + " · " + tasks.join(t("、", ", ")),
      sources: [{ kind: "mod", key: entry.id }],
      keywords: [...(entry.samples || []), ...(entry.responses || [])].flatMap(task => Object.values(task.title)),
      example: entry
    };
  }

  function directory(group, revision) {
    const section = el("section", null, "support-group");
    section.id = group.id;
    const heading = el("div", null, "group-heading");
    heading.append(el("h2", local(group.title)), link("#bonus-title", t("返回目录 ↑", "Back to index ↑")));
    const grid = el("div", null, "support-grid");
    for (const item of group.items) {
      const card = el("article", null, "support-card");
      card.id = item.id;
      card.dataset.search = [item.id, item.name, item.summary, local(group.title),
        ...item.keywords, ...item.sources.map(source => source.key)].join(" ").toLowerCase();
      const sources = el("div", null, "support-sources");
      for (const source of item.sources) {
        const anchor = evidence(source, revision);
        anchor.title = source.key;
        anchor.setAttribute("aria-label", item.name + " · " + anchor.textContent);
        sources.append(anchor);
      }
      card.append(el("h3", item.name), el("p", item.summary), sources);
      if (item.example) {
        const dialog = exampleDialog(item.example);
        const show = el("button", t("样例与性能", "Examples and timings"));
        show.type = "button";
        show.setAttribute("aria-haspopup", "dialog");
        show.setAttribute("aria-controls", dialog.id);
        show.addEventListener("click", () => {
          dialog.showModal();
          dialog.scrollTop = 0;
        });
        sources.prepend(show);
        card.append(dialog);
      }
      grid.append(card);
    }
    section.append(heading, el("p", local(group.scope), "scope"), grid);
    return section;
  }

  function shortcut(id, title, hint) {
    const anchor = link("#" + id, title);
    anchor.append(el("span", hint));
    return anchor;
  }

  const search = document.getElementById("bonus-search");
  const counter = document.getElementById("bonus-count");
  const clear = document.getElementById("bonus-clear");
  function filterCards() {
    const query = search.value.trim().toLowerCase();
    let total = 0;
    for (const group of content.querySelectorAll(".support-group")) {
      let visible = 0;
      for (const card of group.querySelectorAll(".support-card")) {
        card.hidden = !card.dataset.search.includes(query);
        if (!card.hidden) visible++;
      }
      group.hidden = !visible;
      const shortcut = index.querySelector('a[href="#' + group.id + '"]');
      shortcut.hidden = !visible;
      shortcut.querySelector("span").textContent = visible;
      total += visible;
    }
    clear.hidden = !search.value;
    counter.textContent = total
      ? t(total + " 条记录", total + (total === 1 ? " result" : " results"))
      : t("没有匹配项", "No matches");
  }
  function resetSearch() {
    search.value = "";
    filterCards();
    search.focus();
  }
  search.addEventListener("input", filterCards);
  clear.addEventListener("click", resetSearch);

  let catalog;
  function render() {
    if (catalog === undefined) return;
    const open = Array.from(content.querySelectorAll("details"), node => node.open);
    index.replaceChildren();
    try {
      const { entries, groups, evidence_revision: revision } = catalog;
      if (!groups?.length || !/^[a-f0-9]{40}$/.test(revision)) throw new Error("Missing directory");
      const sections = groups.map(group => {
        const items = group.items.map(item => ({
          ...item, name: local(item.name), summary: local(item.summary),
          keywords: [...Object.values(item.name), ...Object.values(item.summary), ...Object.values(group.title)]
        }));
        if (group.id === "tasks") items.push(...entries.map(taskExample));
        return { ...group, items };
      });
      content.replaceChildren(...sections.map(group => directory(group, revision)));
      index.append(
        ...sections.map(group => shortcut(group.id, local(group.title), group.items.length))
      );
      search.placeholder = t("搜索模型、任务或 MOD", "Search models or tasks");
      search.setAttribute("aria-label", search.placeholder);
      clear.textContent = t("清空", "Clear");
      document.getElementById("bonus-mods").textContent = t("MOD 目录 →", "MOD catalog →");
      document.querySelector(".bonus-tools").hidden = false;
      filterCards();
      content.querySelectorAll("details").forEach((node, i) => { node.open = !!open[i]; });
    } catch {
      document.querySelector(".bonus-tools").hidden = true;
      const error = el("p", t("支持记录暂不可用，请刷新重试。", "Support records are unavailable. Please reload."));
      error.setAttribute("role", "alert");
      content.replaceChildren(error);
    }
    const guide = link("./dataset-introductions.html", t("数据集与测试指南", "Datasets & test guide"));
    guide.append(el("span", "→"));
    index.append(guide);
    content.setAttribute("aria-busy", "false");
  }
  function revealTarget() {
    const target = document.getElementById(location.hash.slice(1));
    if (!target || !content.contains(target)) return;
    if (target.closest("[hidden]")) resetSearch();
    const dialog = target.closest("dialog");
    if (dialog && !dialog.open) dialog.showModal();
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
