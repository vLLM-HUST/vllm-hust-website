/* Development-only results. The release catalog and B0 tables stay separate. */
(() => {
  "use strict";
  const mount = document.getElementById("c24-comparison");
  if (!mount) return;
  const t = (zh, en) => document.documentElement.lang.startsWith("zh") ? zh : en;
  const labels = {
    A: ["R11 原版", "Stock R11"],
    R: ["仅 RIDE 额度", "RIDE limit only"],
    G: ["仅 GDN 窄图", "Narrow GDN only"],
    J: ["两项联动", "Combined"],
  };
  const names = Object.keys(labels);
  function check(ok) {
    if (!ok) throw new Error("Invalid C24 evidence");
  }
  function summarize(data) {
    check(data.schema === "r11-c24-screen-v1" && data.scope === "development-only" &&
      data.release_authorized === false && data.engine === "2026.11.26.11" &&
      data.dataset === "MMLU-Pro" && data.model === "Qwen3.5-9B" &&
      data.hardware === "2 × Ascend 910B2" && data.tp === 2 && data.mtp === 2 &&
      data.dtype === "BF16" && data.max_output_tokens === 8192 &&
      data.concurrency === 24 && data.unique_cases === 200 && data.completed === 3 &&
      data.planned === 4 && data.rounds.length === data.completed &&
      data.source.path === "reports/r11-isolated-1226/joint36.json" &&
      /^[0-9a-f]{40}$/.test(data.source.revision) && /^[0-9a-f]{64}$/.test(data.source.sha256));
    return names.map(name => {
      let attempts = 0, correct = 0, length = 0, tokens = 0, seconds = 0;
      for (const round of data.rounds) {
        check(Object.keys(round.arms).sort().join("") === "AGJR" &&
          [...round.order].sort().join("") === "AGJR");
        const r = round.arms[name];
        check(r.n === data.unique_cases && Number.isSafeInteger(r.correct) &&
          Number.isSafeInteger(r.length) && r.correct >= 0 && r.length >= 0 &&
          r.correct + r.length <= r.n && Number.isSafeInteger(r.tokens) &&
          r.tokens > 0 && Number.isFinite(r.seconds) && r.seconds > 0 &&
          /^[a-f0-9]{64}$/.test(r.digest));
        attempts += r.n;
        correct += r.correct;
        length += r.length;
        tokens += r.tokens;
        seconds += r.seconds;
      }
      return { name, attempts, correct, length, rate: tokens / seconds };
    });
  }

  function render(rows) {
    const table = document.createElement("table");
    table.createCaption().textContent = t("同一套题重复三轮，按全部作答计数", "Three repeats of the same questions, counting every attempt");
    const header = table.createTHead().insertRow();
    for (const text of [t("方案", "Setup"), t("答对", "Correct"), t("截断", "Truncated"), t("输出 token/s", "Output tok/s")]) {
      const th = document.createElement("th");
      th.scope = "col";
      th.textContent = text;
      header.append(th);
    }
    const body = table.createTBody();
    for (const item of rows) {
      const tr = body.insertRow();
      const label = document.createElement("th");
      label.scope = "row";
      label.textContent = t(...labels[item.name]);
      tr.append(label);
      tr.insertCell().textContent = item.correct + "/" + item.attempts;
      tr.insertCell().textContent = item.length + "/" + item.attempts;
      tr.insertCell().textContent = item.rate.toFixed(1);
    }
    const [base, , , joint] = rows;
    const delta = value => (value > 0 ? "+" : "") + value;
    const score = delta(joint.correct - base.correct);
    const cuts = delta(joint.length - base.length);
    const summary = document.createElement("p");
    summary.textContent = t(
      "联动相对原版，答对次数 " + score + "，截断次数 " + cuts + "。保留原版配置。",
      "Combined vs. stock R11: " + score + " correct answers, " + cuts + " truncations. The default is unchanged."
    );
    mount.replaceChildren(table, summary);
  }
  let result;
  function show() {
    if (result) render(result);
    else mount.textContent = t("复测数据未通过加载校验，请查看逐轮报告。", "Results unavailable or unverified. See the round reports.");
  }
  window.addEventListener("vllm-hust:langchange", () => { if (result !== undefined) show(); });
  window.EngineMods.read("./data/r11-c24-screen-v1.json").then(summarize)
    .then(rows => { result = rows; show(); })
    .catch(() => { result = null; show(); });
})();
