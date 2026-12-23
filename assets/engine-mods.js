/* Both pages use the same published component IDs. Host support alone never activates a MOD. */
(() => {
  "use strict";
  const t = (zh, en) => document.documentElement.lang.startsWith("zh") ? zh : en;
  const el = (tag, text, css) => {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    if (css) node.className = css;
    return node;
  };
  const manifest = fetch("./data/benchmark-source-manifest.json", { cache: "no-store" })
    .then(response => response.ok ? response.json() : null).catch(() => null);

  async function verified(response, url) {
    const source = await manifest;
    const path = new URL(url, location.href).pathname.split("/data/").pop();
    const rows = source?.files?.filter(row => row.website_path === "data/" + path);
    if (!response.ok || source?.repository !== "vLLM-HUST/vllm-hust-benchmark" ||
        source.status !== "published-source" || !/^[a-f0-9]{40}$/.test(source.commit) ||
        rows?.length !== 1) throw new Error("Invalid MOD publication");
    const bytes = await response.arrayBuffer();
    const hash = await crypto.subtle.digest("SHA-256", bytes);
    const hex = Array.from(new Uint8Array(hash), byte => byte.toString(16).padStart(2, "0")).join("");
    if (rows[0].bytes !== bytes.byteLength || rows[0].sha256 !== hex) throw new Error("MOD publication mismatch");
    return JSON.parse(new TextDecoder().decode(bytes));
  }
  const read = async path => verified(await fetch(path, { cache: "no-store" }), path);

  // Catalog views group implementations by their entry points, not free-form host text.
  // This does not change version requirements, result bindings or release membership.
  const portableTools = new Set(["traceloom", "llm-serving-cost-pricing-model", "scheduler-policy-lab", "freshkv-policy", "diescope"]);
  const multiHost = new Set(["vllm-hust-extension-manager", "bidkv"]);
  const mainIntegrations = new Set(["swarmevolve", "greedy-bf16-native", "accepted-state-fusion",
    "vocab-communication", "qwen35-interns2-ops",
    // Separately registered engine tools and experiments. Release pinning still comes from history.
    "tradeoff-tuning", "restore-gated-rms-fusion", "nz-scalar-compat", "nz-linear-compat",
    "router-precast", "nz-gates-nd", "expert-nz-linear-nd"]);
  const luminaAdapter = "internlumina-u2-text";
  const luminaWorkers = ["u2-block-kv", "u2-ops"];
  const runtimeInterfaces = new Set([
    luminaAdapter, ...luminaWorkers,
    // The Ascend runner, communicator, diagnostics and RSI hooks have different version gates.
    "kv-materialization-decision", "ascend-fia-decode-replay", "fg-910b2", "quantized-allreduce", "ascend-runtime-manager", "rsi-agent",
    // Scheduler, KV connector, loader and configuration interfaces in the HUST runtime.
    "mooncake-vllm-connectors", "pegaflow-vllm-connectors", "superload", "prefix-router-migration",
    "kv-tiering-migration", "knorm-migration", "slicegpt-migration", "pipeline-microbatch-migration",
    "kv-transfer-observability-migration", "request-lifecycle-profiler", "core-attention-boundary",
    "graph-coverage", "prefill-admission", "dla", "specbudget", "colonels-moe",
    // Ascend runner, operators, model hooks and version-specific host checks.
    "adm", "diffspec", "vspec", "ascend-quant-toolkit", "kvcompress-ascend", "pyramidkv-ascend-migration",
    "quantized-kv-cache-migration", "simllm-migration", "split-batch-full-graph-migration",
    "ascend-attention-boundary", "gdn-state-codec", "vllm-hust-opset", "muxpd", "gdn-optimizations",
    "runtime-micro-optimizations", "ascend-attention-optimizations", "hybrid-spec", "latchmoe",
    "ascend-adaptive-quantized-kv", "memory-tracker",
    // Keep implementation scope independent of availability of the release manifest.
    "betterscale", "prefill-microflow", "kv-materialization-arrival-control", "hust-m01-correction",
    "hust-joint-packed", "sealed-serving-warmup", "guarded-progress-async", "capacity-tuning",
    "short-prefill-tail", "intern-s2", "state-page-copy"
  ]);

  function scopeOf(id, main) {
    if (multiHost.has(id) || portableTools.has(id)) return "shared";
    if (main || runtimeInterfaces.has(id)) return "hust";
    return "other";
  }

  function build(history, registry, taxonomy) {
    const mods = new Map(registry.components.filter(item => item.public_surface !== false &&
      ["runtime_mod", "connector_mod", "tool_mod"].includes(taxonomy[item.id]?.kind)).map(item => [item.id, item]));
    let release;
    const enabled = new Map();
    if (history?.schema === "vllm-hust-engine-release-history/v1" &&
        /^r[1-9][0-9]*$/.test(history.default_release) && Array.isArray(history.entries) &&
        Array.isArray(history.order) && history.order.includes(history.default_release)) {
      const candidates = history.entries.filter(entry => entry.id === history.default_release &&
        entry.publication_status === "stable" && entry.release?.endsWith("-" + entry.id));
      const acceptance = candidates[0]?.full_acceptance;
      const stack = acceptance?.enabled_components;
      if (candidates.length === 1 && acceptance?.models?.some(model => model.scope === "full-acceptance") &&
          Array.isArray(stack) && stack.length && stack.every(item => mods.has(item.id)) &&
          new Set(stack.map(item => item.id)).size === stack.length) {
        release = candidates[0];
        stack.slice()
          .sort((a, b) => Number(!!a.condition) - Number(!!b.condition))
          .forEach((item, rank) => enabled.set(item.id, { ...item, rank }));
      }
    }
    const scientist = mods.get("scientist-vllm");
    const lumina = mods.get("internlumina-u2");
    const manager = mods.get("vllm-hust-extension-manager");
    // The U2 runtime bridge records its manager dependency separately from R11.
    const usesManager = manager && lumina?.compatibility?.versions?.some(v => /\bExtension Manager\b/.test(v));
    const adapter = mods.get(luminaAdapter);
    const workers = luminaWorkers.map(id => mods.get(id)).filter(Boolean);
    // Planned membership is independent of both host scope and the stable manifest.
    const distributions = {
      main: new Set(enabled.keys()),
      lumina: new Set([adapter?.id, ...workers.map(item => item.id), lumina?.id, usesManager && manager.id].filter(Boolean)),
      bio: new Set(scientist ? [scientist.id] : [])
    };
    const profiles = new Map();
    for (const [id, item] of mods) {
      const host = item.compatibility?.host || "";
      const main = enabled.has(id) || mainIntegrations.has(id);
      const u2 = distributions.lumina.has(id);
      const family = !main && ["shared", "hust", "other"].includes(item.catalog_scope)
        ? item.catalog_scope : scopeOf(id, main);
      profiles.set(id, { family, main: distributions.main.has(id), u2, bio: distributions.bio.has(id), host, active: enabled.get(id) });
    }
    return { distributions, release, enabled, scientist, lumina, adapter, workers, manager: usesManager ? manager : null, profiles };
  }

  function condition(value) {
    if (value === "intern-s2-only") return t("仅 Intern-S2", "Intern-S2 only");
    if (value === "qualified-owned-state") return t("仅符合条件的自有状态", "Qualified owned state only");
    return value ? t("按条件启用", "Conditionally enabled") : "";
  }

  function render(root, model, engine) {
    const onCatalog = document.body.dataset.page === "plugins";
    const fragment = document.createDocumentFragment();
    const add = (label, parts) => {
      const row = el("div", "", "stack-row");
      const content = el("div", "", "stack-parts");
      content.append(...parts);
      row.append(el("strong", label), content);
      fragment.append(row);
    };
    const link = (item, title) => {
      const node = el("a", title || item.name, "stack-chip");
      node.href = (onCatalog ? "" : "./plugins.html") + "#" + item.id;
      node.dataset.stackMod = item.id;
      if (model.profiles.get(item.id)?.family === "shared") {
        node.append(el("small", t("通用", "Shared")));
      }
      return node;
    };
    const count = model.distributions[engine].size;
    const stable = engine === "main";
    root.dataset.integration = stable ? "integrated" : "planned";
    const summary = stable ? t("已集成", "Integrated") : t("规划中", "Planned");
    if (count) fragment.append(el("div", summary + " · " + count + t(" 项 MOD", count === 1 ? " MOD" : " MODs"), "stack-summary"));
    if (stable) {
      const release = model.release?.id.toUpperCase();
      const entries = [...model.enabled.values()];
      if (!entries.length || (!onCatalog && release !== root.dataset.release)) {
        root.replaceChildren(el("p", t("当前版本组合暂不可核验。", "The release composition could not be verified.")));
        return;
      }
      const fixed = entries.filter(item => !item.condition);
      const optional = entries.filter(item => item.condition);
      if (fixed.length) add(t("默认启用", "Default") + " · " + fixed.length, fixed.map(item => link(item)));
      if (optional.length) add(t("按条件启用", "Conditional") + " · " + optional.length,
        optional.map(item => link(item, item.name + " · " + condition(item.condition))));
    } else if (engine === "bio") {
      if (model.scientist) add(t("模型适配", "Adapter"), [link(model.scientist)]);
      fragment.append(el("p", t("Bio Compose 负责组件装配，Component Graph Runtime 负责图执行。两者随 Scientist 维护，不单独计为 MOD。", "Bio Compose handles assembly and Component Graph Runtime handles execution. Both are internal to Scientist and excluded from the MOD count."), "stack-note"));
      fragment.append(el("p", t("已有实验实现，整版尚未发布。", "Experimental implementation available. Distribution pending."), "stack-note"));
    } else {
      if (model.adapter) add(t("文本基础", "Text base"), [
        link(model.adapter, t("文本适配器 · vLLM-HUST R11", "Text adapter · vLLM-HUST R11"))
      ]);
      if (model.workers.length) add(t("可选 · 互斥", "Optional · pick one"), model.workers.map(item =>
        link(item, item.name.split(" · ")[0])));
      if (model.manager) add(t("扩展管理", "Manager"), [link(model.manager)]);
      if (model.lumina) add(t("独立多模态", "Standalone"), [link(model.lumina)]);

      fragment.append(el("p", t("文本默认使用原生 Worker。Block KV 与 U2 Ops 均依赖文本适配器，同一进程最多选一项。多模态使用独立 torch-npu 进程，整版尚未发布。", "Use the native text worker or select one optimization with the adapter. Multimodal tasks use a separate torch-npu process. Distribution pending."), "stack-note"));
    }
    root.replaceChildren(fragment);
  }
  window.EngineMods = { build, read, verified, render, condition };

  if (document.body.dataset.page !== "engine") return;
  const mounts = document.querySelectorAll("[data-engine-stack]");
  let model;
  function show() {
    if (model) mounts.forEach(root => render(root, model, root.dataset.engineStack));
  }
  window.addEventListener("vllm-hust:langchange", show);
  Promise.all([read("./data/engine-release-history-v1.json").catch(() => null),
    read("./data/ecosystem.json"), read("./data/mod-taxonomy.json")])
    .then(([history, registry, taxonomy]) => {
      model = build(history, registry, taxonomy.components);
      show();
    }).catch(() => {
      mounts.forEach(root => root.textContent = t("组件清单暂不可用。", "Component lists are unavailable."));
    });
})();
