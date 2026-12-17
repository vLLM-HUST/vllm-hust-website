(() => {
  "use strict";

  const registryUrl = "./data/ecosystem.json?v=taxonomy-v2-20261012";
  const navigationUrl = "./data/plugin-workload-navigation.json?v=taxonomy-v2-20261012";
  const taxonomyUrl = "./data/mod-taxonomy.json?v=taxonomy-v2-20261012";
  let summary;
  let phaseCount;
  let scenarioCount;

  function language() {
    return document.documentElement.lang.toLowerCase().startsWith("zh") ? "zh" : "en";
  }

  function copy(lang, modCount, phases, scenarios) {
    return lang === "zh" ? {
      cta: `查看全部 ${modCount} 个 MOD →`,
      portfolio: `${modCount} 个公开 MOD`,
      coverage: `${phases} 个阶段 · ${scenarios} 类场景`,
      evidence: "启用证据 ≠ 性能证据"
    } : {
      cta: `Explore all ${modCount} MODs →`,
      portfolio: `${modCount} public MODs`,
      coverage: `${phases} phases · ${scenarios} scenarios`,
      evidence: "activation evidence ≠ performance evidence"
    };
  }

  function render() {
    if (!summary || !Number.isInteger(phaseCount) || !Number.isInteger(scenarioCount)) {
      const zh = language() === "zh";
      const fallback = {
        "home-primary-cta": zh ? "浏览 MOD 目录 →" : "Browse the MOD catalog →",
        "home-fact-1-value": zh ? "MOD 目录" : "MOD catalog",
        "home-fact-2-value": zh ? "阶段与场景" : "Phases and scenarios"
      };
      Object.entries(fallback).forEach(([id, value]) => {
        const node = document.getElementById(id);
        if (node) node.textContent = value;
      });
      document.querySelectorAll("[data-home-mod-count]").forEach(node => { node.textContent = "—"; });
      return;
    }
    const values = copy(language(), summary.total, phaseCount, scenarioCount);
    const targets = {
      "home-primary-cta": values.cta,
      "home-fact-1-value": values.portfolio,
      "home-fact-2-value": values.coverage,
      "home-fact-3-value": values.evidence
    };
    Object.entries(targets).forEach(([id, value]) => {
      const node = document.getElementById(id);
      if (node) node.textContent = value;
    });
    document.querySelectorAll("[data-home-mod-count]").forEach((node) => {
      node.textContent = String(summary.total);
    });
  }

  Promise.all([
    fetch(registryUrl, { cache: "no-cache" }).then((response) => {
      if (!response.ok) throw new Error(`ecosystem registry request failed: ${response.status}`);
      return response.json();
    }),
    fetch(navigationUrl, { cache: "no-cache" }).then((response) => {
      if (!response.ok) throw new Error(`workload navigation request failed: ${response.status}`);
      return response.json();
    }),
    fetch(taxonomyUrl, { cache: "no-cache" }).then((response) => {
      if (!response.ok) throw new Error(`MOD taxonomy request failed: ${response.status}`);
      return response.json();
    })
  ]).then(([registry, navigation, taxonomy]) => {
    summary = window.EcosystemCatalog.summarize(registry, taxonomy);
    phaseCount = new Set(summary.mods.flatMap((item) => (
      taxonomy.components[item.id]?.phases || []
    ))).size;
    scenarioCount = Object.keys(navigation.traits || {}).length;
    render();
  }).catch((error) => {
    console.warn("Catalog summary unavailable; keeping the published fallback copy.", error);
  });

  window.addEventListener("vllm-hust:langchange", render);
  render();
})();
