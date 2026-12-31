import { calculate } from "./calc.mjs?v=accounted-plans-20261009";
import { t, translate, errorText, sourceEnglish, sourceChinese } from "./i18n.mjs?v=capacity-unified-20261115";
const $ = (id) => document.getElementById(id);
const fmt = (n, d = 2) =>
  n.toLocaleString("zh-CN", { maximumFractionDigits: d });
let data, last;
const selected = new Set();
const prices = new Map();
function element(tag, text, className, english) {
  const el = document.createElement(tag);
  if (text !== undefined) el.textContent = english ? t(text, english) : text;
  if (english) { el.dataset.planZh = text; el.dataset.planEn = english; }
  if (className) el.className = className;
  return el;
}
function number(id, optional = false) {
  const s = $(id).value.trim();
  if (!s && optional) return null;
  if (!s || !Number.isFinite(Number(s)) || Number(s) < 0)
    throw Error(t("请输入有效的非负数", "Enter a valid non-negative number"));
  return Number(s);
}
const planName = (p) => t(p.name, sourceEnglish(p.name));
function labelPlans() {
  for (const p of data.plans) {
    const label = [p.model, p.provider, planName(p)].filter(Boolean).join(" · ");
    $("plan-" + p.id).setAttribute("aria-label", label);
    const source = document.querySelector(`[data-benchmark-plan="${CSS.escape(p.id)}"]`);
    source.setAttribute("aria-label", [label, t("实测", "Results")].join(" · "));
  }
}
function render() {
  if (!data) return;
  try {
    const days = number("days"),
      unit = $("unit").value;
    const shared = {
      days,
      hours: unit === "month" ? 24 * days : Number(unit),
      utilization: number("utilization"),
      cost: number("cost", true),
    };
    const denom = unit === "month" ? "卡月" : unit === "24" ? "卡天" : "卡时";
    const displayDenom = t(denom, unit === "month" ? "card-month" : unit === "24" ? "card-day" : "card-hour");
    $("util-label").textContent = `${shared.utilization}%`;
    const rows = data.plans
      .filter((p) => selected.has(p.id))
      .map((plan) => {
        const price = prices.get(plan.priceReferenceId);
        const params = {
          ...shared,
          output: plan.outputTpsPerChip,
          input: plan.inputTpsPerChip,
          cachedInput: plan.cachedInputTpsPerChip,
          priceIn: number(price.input, true),
          priceCached: number(price.cached, true),
          priceOut: number(price.output, true),
        };
        return {
          plan,
          parameters: params,
          results: [params.priceIn, params.priceCached, params.priceOut].includes(null)
            ? null : calculate(params),
          priceSource: price.changed || data.priceReferences[plan.priceReferenceId].userDefined
            ? "user-assumption"
            : data.priceReferences[plan.priceReferenceId],
        };
      });
    const valuedRows = rows.filter((r) => r.results !== null);
    $("error").hidden = true;
    $("computed").hidden = false;
    $("export").disabled = !rows.length;
    const incomplete = rows.some(
      ({ plan }) =>
        plan.inputTpsPerChip === null || plan.cachedInputTpsPerChip === null,
    );
    $("coverage").textContent = rows.length
      ? t(`${rows.length} 个方案 · ${rows.length - valuedRows.length} 个待输入售价 · 元 / ${denom} · ${incomplete ? "缺失输入的方案仅显示已知输出价值" : "新增输入、缓存命中与输出完整计账"}`,
          `${rows.length} plans · ${rows.length - valuedRows.length} awaiting prices · CNY / ${displayDenom} · ${incomplete ? "Plans with missing inputs show known output value only" : "New input, cached input and output accounted separately"}`)
      : t("请勾选至少一个方案。", "Select at least one plan.");
    $("result-title").textContent =
      shared.utilization === 100
        ? t("满载 API 等价产值", "API-equivalent value at full load")
        : t("按利用率折算的 API 等价产值", "Utilization-adjusted API-equivalent value");
    $("kind").textContent = valuedRows.some((r) => r.priceSource === "user-assumption")
      ? t("实测产能 × 价格（含自定义）", "Measured capacity × prices (including custom)")
      : t("实测产能 × 参考价格", "Measured capacity × reference prices");
    $("columns").replaceChildren();
    const expense = valuedRows[0]?.results.expense ?? null;
    const max =
      Math.max(0.01, expense ?? 0, ...valuedRows.map((r) => r.results.value)) * 1.2;
    $("axis-top").textContent = fmt(max);
    $("axis-mid").textContent = fmt(max / 2);
    $("chart").style.minWidth =
      `${Math.max(300, (valuedRows.length + (expense !== null ? 1 : 0)) * 165 + 48)}px`;
    for (const row of valuedRows) {
      const { plan: p, results: r } = row;
      const complete =
        p.inputTpsPerChip !== null && p.cachedInputTpsPerChip !== null;
      const col = element("div", undefined, "column value-column");
      col.append(element("strong", `¥${fmt(r.value)}${complete ? "" : "*"}`));
      const stack = element("div", undefined, "bar-stack");
      stack.style.height = `${(r.value / max) * 220}px`;
      const total = r.peakOut + r.peakIn + r.peakCached;
      for (const [value, css] of [
        [r.peakCached, "cache-bar"],
        [r.peakIn, "input-bar"],
        [r.peakOut, "output-bar"],
      ]) {
        const segment = element("div", undefined, css);
        segment.style.height = `${total ? (value / total) * 100 : 0}%`;
        stack.append(segment);
      }
      col.append(stack, element("b", p.model), element("small", [p.provider, planName(p)].filter(Boolean).join(" · ")));
      $("columns").append(col);

    }
    if (expense !== null) {
      const col = element("div", undefined, "column");
      const bar = element("div", undefined, "cost-bar");
      bar.style.height = `${(expense / max) * 220}px`;
      col.append(
        element("strong", `¥${fmt(expense)}`),
        bar,
        element("b", t("综合成本", "Total cost")),
        element("small", t("用户输入 / 同单位", "User input / same unit")),
      );
      $("columns").append(col);
    }
    const note = document.querySelector("#computed .verdict");
    note.replaceChildren(t(
      "柱高表示各方案按当前售价折算的服务产值。输入综合成本后，成本柱和差额按相同单位折算。",
      "Bars show service value at the selected prices. The cost bar and differences use the same unit as the plan values.",
    ));
    $("plan-difference-summary")?.remove();
    if (expense !== null) {
      const summary = element("div");
      summary.id = "plan-difference-summary";
      const differences = element("dl", undefined, "plan-differences");
      for (const { plan, results } of valuedRows) {
        const label = [plan.model, plan.provider, planName(plan)].filter(Boolean).join(" · ");
        const value = results.difference;
        differences.append(
          element("dt", label),
          element("dd", `${value < 0 ? "−" : value > 0 ? "+" : ""}¥${fmt(Math.abs(value))}`),
        );
      }
      summary.append(
        element("strong", t(`产值与成本的差额（元 / ${denom}）`, `Value minus cost (CNY / ${displayDenom})`)),
        differences,
      );
      note.after(summary);
    }
    last = {
      generatedAt: new Date().toISOString(),
      unit: denom,
      plans: rows,
      caveat:
        "API 等价产值非收入、非利润、非 SLO 保证；硬件缓存命中映射到 API 缓存价为情景假设。",
    };
  } catch (e) {
    $("computed").hidden = true;
    $("error").hidden = false;
    $("error").textContent = errorText(e.message);
    $("export").disabled = true;
    last = null;
  }
}
function initialize() {
  $("plan-options").replaceChildren(element("legend", "旗舰推理方案 · 可多选", undefined, "Measured plans · select one or more"));
  const groups = new Map();
  for (const p of data.plans) {
    const key = [p.model, p.provider].filter(Boolean).join(" · ");
    if (!groups.has(key)) {
      const group = element("div", undefined, "model-group");
      group.setAttribute("role", "group");
      group.setAttribute("aria-label", key);
      group.append(element("strong", key));
      groups.set(key, group);
      $("plan-options").append(group);
    }
    selected.add(p.id);
    const choice = element("div", undefined, "plan-choice");
    const check = element("input");
    check.type = "checkbox";
    check.id = `plan-${p.id}`;
    check.checked = true;
    check.value = p.id;
    check.addEventListener("change", () => {
      check.checked ? selected.add(p.id) : selected.delete(p.id);
      render();
    });
    const copy = element("div");
    const label = element("label", p.name, undefined, sourceEnglish(p.name));
    label.htmlFor = check.id;
    const source = element("a", "实测 ↗", "plan-source", "Results ↗");
    source.href = p.source;
    source.dataset.benchmarkPlan = p.id;
    source.target = "_blank";
    source.rel = "noreferrer";
    source.title = t("查看方案测量来源", "Open measurement source");
    copy.append(label, source);
    choice.append(check, copy);
    groups.get(key).append(choice);
  }
  for (const [id, p] of Object.entries(data.priceReferences)) {
    const box = element("fieldset");
    box.append(element("legend", p.model, undefined, sourceEnglish(p.model)));
    const controls = { changed: false };
    for (const [key, label, value, english] of [
      ["input", "新增输入", p.inputCnyPerMillion, "New input"],
      ["cached", "缓存命中输入", p.cachedInputCnyPerMillion, "Cached input"],
      ["output", "输出", p.outputCnyPerMillion, "Output"],
    ]) {
      const input = element("input");
      input.id = `price-${id}-${key}`;
      input.type = "number";
      input.min = "0";
      input.step = "0.01";
      input.value = value ?? "";
      input.placeholder = "请输入售价";
      input.defaultValue = value ?? "";
      const tag = element("label", label, undefined, english);
      tag.htmlFor = input.id;
      box.append(tag, input);
      controls[key] = input.id;
      input.addEventListener("input", () => {
        controls.changed = true;
        render();
      });
    }
    box.append(element("p", sourceChinese(p.cacheScope), "hint", sourceEnglish(p.cacheScope)));
    const original = element("details");
    original.append(element("summary", "来源条件（中文原文）", undefined, "Source conditions (original Chinese)"),
      element("p", [p.region, p.cacheScope, p.scope].filter(Boolean).join(' '), "hint"));
    box.append(original);
    prices.set(id, controls);
    $("price-controls").append(box);
    if (p.userDefined) {
      $("price-note").append(element("p", `${p.model}：填入售价后计算产值。`, undefined, `${p.model}: enter selling prices to calculate service value.`));
      continue;
    }
    const note = element(
      "p",
      `${p.model}：新增输入 ¥${p.inputCnyPerMillion}，缓存命中输入 ¥${p.cachedInputCnyPerMillion}，输出 ¥${p.outputCnyPerMillion} / 百万 token。${p.region}；核对日期 ${p.checkedAt}。${sourceChinese(p.cacheScope)} ${sourceChinese(p.scope)}`,
      undefined,
      `${sourceEnglish(p.model)}: new input ¥${p.inputCnyPerMillion}, cached input ¥${p.cachedInputCnyPerMillion}, output ¥${p.outputCnyPerMillion} per million tokens. Checked ${p.checkedAt}. ${sourceEnglish(p.region)}; ${sourceEnglish(p.cacheScope)} ${sourceEnglish(p.scope)}`,
    );
    const link = element("a", "官方价格 ↗", undefined, "Official prices ↗");
    link.href = p.url;
    link.target = "_blank";
    link.rel = "noreferrer";
    // Separate the link so translation of the note cannot remove it.
    $("price-note").append(note, link);
  }
  for (const id of ["utilization", "cost", "days", "unit"])
    $(id).addEventListener("input", render);
  $("reset").addEventListener("click", () => {
    $("utilization").value = 100;
    $("cost").value = "";
    $("days").value = 30;
    $("unit").value = "1";
    document.querySelectorAll("#plan-options input").forEach((c) => {
      c.checked = true;
      selected.add(c.value);
    });
    document
      .querySelectorAll("#price-controls input")
      .forEach((i) => (i.value = i.defaultValue));
    prices.forEach((p) => (p.changed = false));
    render();
  });
  $("export").addEventListener("click", () => {
    if (!last) return;
    const url = URL.createObjectURL(
      new Blob([JSON.stringify(last, null, 2)], { type: "application/json" }),
    );
    const a = element("a");
    a.href = url;
    a.download = "serving-plans.json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  });
  translate();
  labelPlans();
  render();
}
window.addEventListener("vllm-hust:langchange", () => {
  translate();
  if (data) labelPlans();
  document.querySelectorAll(".plan-source").forEach(a => { a.title = t("查看方案测量来源", "Open measurement source"); });
  render();
});
translate();
fetch("data/serving-plans.json?v=native-glm-20261013", { cache: "no-cache" })
  .then((r) => {
    if (!r.ok) throw Error(t("方案数据读取失败", "Measured plans could not be loaded"));
    return r.json();
  })
  .then((d) => {
    data = d;
    initialize();
  })
  .catch((e) => {
    $("error").hidden = false;
    $("error").textContent = errorText(e.message);
    $("export").disabled = true;
  });

const details = $("plan-details-dialog");
$("open-plan-details").addEventListener("click", () => details.showModal());
$("close-plan-details").addEventListener("click", () => details.close());
const sourceDetails = document.getElementById("benchmark-source");
if (sourceDetails) details.append(sourceDetails);
