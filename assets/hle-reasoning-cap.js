(() => {
  'use strict';
  // Optional, read-only diagnostic. Keep the original score and export paths independent.
  const path = 'data/hle-reasoning-cap-20261230-v1.json';
  const conditions = ['A1', 'B1', 'A2', 'B2'];
  const baselines = ['official-0.23.0', 'candidate-0.28.0rc1-source', 'official-0.30.0'];
  const runs = [...baselines, 'r4B0', 'r4B1'];
  const sum = xs => xs.reduce((a, b) => a + b, 0);
  const count = x => Number.isSafeInteger(x) && x >= 0;
  const digest = x => typeof x === 'string' && /^[a-f0-9]{64}$/.test(x);
  const counts = (xs, length) => Array.isArray(xs) && xs.length === length && xs.every(count);

  function check(value) {
    if (!value) throw Error('Inconsistent HLE reasoning cap evidence');
  }

  function validateGroup(g) {
    check(count(g.n) && g.n > 0 && conditions.every(k => counts(g[k], 3) && sum(g[k]) === g.n));
    check(counts(g.hits, 2) && count(g.any_hit) && count(g.repeated_at_limit) &&
      g.hits[0] <= g.n - g.B1[2] && g.hits[1] <= g.n - g.B2[2] &&
      Math.max(...g.hits) <= g.any_hit && g.any_hit <= Math.min(g.n, sum(g.hits)) &&
      g.repeated_at_limit <= sum(g.hits) && counts(g.flips, 4) && counts(g.repeat_flips, 2));
    // Unresolved cases can enter or leave either class, but cannot be counted as flips.
    for (const [a, b, i] of [[g.A1, g.B1, 0], [g.A2, g.B2, 2]]) {
      const gain = g.flips[i], loss = g.flips[i + 1];
      const drift = b[0] - a[0] - gain + loss;
      check(gain <= Math.min(a[1], b[0]) && loss <= Math.min(a[0], b[1]) &&
        drift >= -b[2] && drift <= a[2]);
    }
    for (const [a, b, flips] of [[g.A1, g.A2, g.repeat_flips[0]], [g.B1, g.B2, g.repeat_flips[1]]]) {
      check(flips <= Math.min(a[0], b[1]) + Math.min(a[1], b[0]) &&
        flips >= Math.max(a[0] - b[0] - b[2], b[0] - a[0] - a[2]));
    }
    const bothValid = g.same_B + g.repeat_flips[1];
    check(count(g.same_B) && g.same_B <= Math.min(g.B1[0], g.B2[0]) + Math.min(g.B1[1], g.B2[1]) &&
      bothValid >= g.n - g.B1[2] - g.B2[2] && bothValid <= g.n - Math.max(g.B1[2], g.B2[2]));
  }

  function validate(data, previous) {
    const {target, main, extra, stress, review} = data;
    check(data.schema === 'hle-reasoning-cap/v1' && data.date === previous.date &&
      data.judge === previous.judge && data.max_tokens === previous.max_tokens &&
      data.retries === 0 && data.score_updates === 0 && data.formal_pair === false &&
      digest(data.decisions_sha256) && data.decisions_sha256 === previous.decisions_sha256 &&
      digest(data.ledger_sha256) && count(data.excluded_pilot) && count(data.limit_chars) &&
      count(data.stress_min_exclusive) && data.limit_chars > data.stress_min_exclusive);
    const groups = runs.map(id => data.runs[id]);
    [target, main, extra, stress, ...groups].forEach(validateGroup);
    check(Object.keys(data.runs).length === runs.length && count(data.overlap) &&
      stress.n === extra.n + data.overlap && data.overlap <= main.n &&
      data.requests === conditions.length * (target.n + main.n + extra.n));
    for (const id of runs) {
      const rec = previous.baselines[id] || previous.historical_r4.arms[id.slice(2)];
      check(data.runs[id].n === rec.tracks.gold.rejudged.unresolved + rec.tracks.revision.rejudged.unresolved);
    }
    // Each target metric must partition exactly by source. Stress includes the extra controls.
    for (const field of ['n', ...conditions, 'hits', 'any_hit', 'repeated_at_limit', 'same_B', 'flips', 'repeat_flips']) {
      const values = group => [group[field]].flat();
      values(target).forEach((n, i) => {
        check(n === sum(groups.map(g => values(g)[i])));
        const shared = values(stress)[i] - values(extra)[i];
        check(shared >= 0 && shared <= values(main)[i]);
      });
    }
    check(review.scope === 'final_answer_only' && review.passes === 2 &&
      [review.checked, review.held, review.matched, review.unmatched, review.disagreements, review.omitted_branch].every(count) &&
      review.held === target.any_hit && review.held + review.checked === target.n &&
      review.matched === 0 && review.unmatched === review.checked &&
      review.disagreements === review.omitted_branch && review.disagreements > 0 &&
      review.disagreements <= Math.min(review.checked, data.runs[baselines[0]].B1[0]) &&
      target.same_B === target.n && target.repeated_at_limit === sum(target.hits));
  }

  const followPath = 'data/hle-blind-review-20261231-v1.json';
  function validateFollowup(next, cap) {
    const {rows, added, combined} = next;
    check(next.schema === 'hle-blind-review/v1' && next.date === '2026-12-31' &&
      next.scope === cap.review.scope && next.passes === cap.review.passes &&
      next.formal_pair === false && next.score_updates === 0 &&
      next.ledger_sha256 === cap.ledger_sha256 && next.decisions_sha256 === cap.decisions_sha256 &&
      digest(next.review_sha256) && Array.isArray(rows) && rows.length === cap.target.n);
    const valid = x => x === 'correct' || x === 'incorrect';
    const yes = x => x === 'correct';
    const countIf = (list, test) => list.filter(test).length;
    for (const row of rows) {
      check(runs.includes(row.run) && count(row.probe) && row.probe > 0 &&
        typeof row.hit === 'boolean' && valid(row.capped) &&
        Array.isArray(row.reviews) && row.reviews.length === next.passes && row.reviews.every(valid));
    }
    for (const id of runs) {
      const ref = cap.runs[id];
      const group = rows.filter(r => r.run === id);
      check(group.length === ref.n && new Set(group.map(r => r.probe)).size === ref.n &&
        group.every(r => r.probe <= ref.n) && countIf(group, r => r.hit) === ref.any_hit &&
        countIf(group, r => yes(r.capped)) === ref.B1[0] && ref.B1[0] === ref.B2[0]);
    }
    const earlier = rows.filter(r => !r.hit);
    check(earlier.length === cap.review.checked && earlier.every(r => r.reviews.every(v => !yes(v))) &&
      countIf(earlier, r => yes(r.capped)) === cap.review.disagreements &&
      earlier.every(r => !yes(r.capped) || r.run === baselines[0]));
    for (const [summary, group] of [[added, rows.filter(r => r.hit)], [combined, rows]]) {
      check(summary.n === group.length && summary.capped_correct === countIf(group, r => yes(r.capped)) &&
        counts(summary.review_correct, 2) && counts(summary.differences, 2) &&
        summary.split === countIf(group, r => r.reviews[0] !== r.reviews[1]) &&
        summary.to_correct === countIf(group, r => !yes(r.capped) && r.reviews.every(yes)) &&
        summary.to_incorrect === countIf(group, r => yes(r.capped) && r.reviews.every(v => !yes(v))));
      for (const j of [0, 1]) {
        check(summary.review_correct[j] === countIf(group, r => yes(r.reviews[j])) &&
          summary.differences[j] === countIf(group, r => r.reviews[j] !== r.capped));
      }
    }
  }

  function renderFollowup(next, commit, labels, t) {
    if (!next) return '';
    const {added: batch, combined: all} = next;
    const report = `https://github.com/vLLM-HUST/llm-workloads-and-benchmarks/blob/${commit}/reports/hle-blind-review-20261231/README.md`;
    const grade = v => v === 'correct' ? t('对', 'Correct') : t('错', 'Incorrect');
    const heads = t(['限长裁判', '盲审 1', '盲审 2'], ['Capped judge', 'Review 1', 'Review 2']);
    const differences = ({differences: [a, b], n}) => a === b
      ? t(`两轮与限长裁判的分歧均为 ${a}/${n}。`, `Each review differed from the capped judge on ${a}/${n} answers.`)
      : t(`两轮与限长裁判的分歧分别为 ${a}/${n} 和 ${b}/${n}。`, `Disagreements with the capped judge were ${a}/${n} and ${b}/${n}.`);
    const outcome = group => group.review_correct.map(n => t(`${n} 对、${group.n-n} 错`, `${n} correct and ${group.n-n} incorrect`));
    const [first, second] = outcome(batch);
    const verdicts = first === second
      ? t(`两轮均判 ${first}。`, `Both reviews recorded ${first}.`)
      : t(`第一轮判 ${first}，第二轮判 ${second}。`, `The first review recorded ${first}, the second ${second}.`);
    const title = t(`逐份对照（本次 ${batch.n} 份，首批 ${all.n-batch.n} 份）`, `Compare individual answers (${batch.n} new, ${all.n-batch.n} earlier)`);
    const rows = [...next.rows].sort((a, b) => Number(b.hit) - Number(a.hit)).map(r => {
      const diff = r.reviews.some(v => v !== r.capped);
      const cells = [r.capped, ...r.reviews].map((v, i) => `<td data-column="${heads[i]}">${grade(v)}</td>`).join('');
      return `<tr data-blind-row="${r.run}-${r.probe}"><th scope="row">${r.hit ? t('本次', 'New') : t('首批', 'Earlier')} · ${labels[runs.indexOf(r.run)]} #${r.probe}${diff ? t('（有分歧）', ' (differs)') : ''}</th>${cells}</tr>`;
    }).join('');
    return `<section data-blind-followup>
      <p data-blind-batch><strong>${t('触顶答卷补充盲审', 'Follow-up blind review')} · ${next.date}</strong><br>${t(
        `对至少一次触顶的 ${batch.n} 份原答卷，同一模型在两个隔离上下文中分别盲审，未看到自动判词或另一轮结论。${verdicts}${differences(batch)}裁判解释仍有大段重复，不能据此排除评分偏差。`,
        `For the ${batch.n} answers that reached the cap, the same model reviewed each answer in two isolated sessions without seeing prior grades or the other review. ${verdicts} ${differences(batch)} The judge still repeated itself. Agreement here cannot rule out grading bias.`)}</p>
      <p data-blind-total>${t(
        `含首批在内，合计 ${all.n} 份。两轮盲审对 ${all.n-all.split} 份的判定相同。${differences(all)}复核只用于分析，不改分。`,
        `Across all ${all.n} answers including the first batch, both reviews agreed with each other on ${all.n-all.split}. ${differences(all)} These reviews are diagnostic only. Scores remain unchanged.`)}</p>
      <details><summary>${title}</summary><div class="focus-table" role="region" tabindex="0" aria-label="${title}">
        <table data-stack-on-mobile><thead><tr><th scope="col">${t('批次、来源与编号', 'Batch, source and number')}</th>${heads.map(h => `<th scope="col">${h}</th>`).join('')}</tr></thead><tbody>${rows}</tbody></table>
      </div></details>
      <p><a data-blind-report href="${report}">${t('逐份复核依据', 'Review findings by answer')}</a> ·
        <a data-blind-json href="./${followPath}">${t('盲审数据', 'Blind review data')} (JSON)</a></p>
    </section>`;
  }

  const title = t => t('限长复判与盲审', 'Reasoning cap and blind review');
  function render(data, commit, id, t, next) {
    const {target, main, extra, stress, review} = data;
    const report = `https://github.com/vLLM-HUST/llm-workloads-and-benchmarks/blob/${commit}/reports/hle-reasoning-cap-20261230/README.md`;
    const heads = t(['原规则 1', '限长 1', '原规则 2', '限长 2'], ['Original 1', 'Capped 1', 'Original 2', 'Capped 2']);
    const labels = ['0.23 B0', t('0.28.0rc1 源码候选 B0', '0.28.0rc1 source candidate B0'), t('0.30 原版 B0', '0.30 stock B0'), 'R4 B0', 'R4 B1'];
    const rows = [
      ['target', t('原未决合计', 'All previously unresolved'), target],
      ...(id === 'r4' ? ['r4B0', 'r4B1'] : [id]).map(key => [key, labels[runs.indexOf(key)], data.runs[key]]),
      ['main', t('主要对照', 'Main controls'), main],
      ['stress', t('长解释对照', 'Long explanations'), stress]
    ];
    const row = ([key, label, group]) => `<tr data-cap-row="${key}"><th scope="row">${label} (${group.n})</th>${conditions.map((c, i) =>
      `<td data-column="${heads[i]}">${group[c].join(' / ')}</td>`).join('')}</tr>`;
    return `<section data-hle-cap="${id}">
      <p><strong>${t('保留原有正式成绩。', 'Official scores are unchanged.')}</strong> ${t(
        `裁判复用原答卷，将 JSON 中的 <code>reasoning</code> 限为 ${data.limit_chars} 字符，总预算仍为 ${data.max_tokens} token。${target.same_B} 份原未决答卷两次限长判定都一致，但 ${review.held} 份至少一次触顶且大段重复，暂不补分。原规则沿用上次 R8 复判设置。每格依次为判对 / 判错 / 未决。`,
        `The judge reused the answers and capped the JSON <code>reasoning</code> field at ${data.limit_chars} characters within the same ${data.max_tokens}-token budget. Both capped passes agreed on ${target.same_B} previously unresolved answers. On ${review.held} of them the judge reached the cap with long repetitions at least once. These remain uncredited. The original rule uses the previous R8 regrade settings. Counts show correct / incorrect / unresolved.`)}</p>
      <div class="focus-table" tabindex="0" role="region" aria-label="${title(t)}">
        <table data-stack-on-mobile><thead><tr><th scope="col">${t('判对 / 判错 / 未决', 'Correct / incorrect / unresolved')}</th>${heads.map(h => `<th scope="col">${h}</th>`).join('')}</tr></thead>
        <tbody>${rows.map(row).join('')}</tbody></table>
      </div>
      <p data-cap-review><strong>${t('首批独立复核。', 'First blind review.')} </strong>${t(
        `对两次均未触顶的 ${review.checked} 份答卷，同一个复核模型在隔离上下文中盲审 ${review.passes} 次，只核对最终答案与参考答案。两次均判 ${review.unmatched} 份不匹配。与限长裁判有分歧的 ${review.disagreements} 份来自 0.23。裁判接受了一般公式，盲审发现最终答案遗漏了推导中提到的特殊情形。`,
        `A single review model checked the ${review.checked} answers that stayed below the cap on both passes. In ${review.passes} isolated, blinded reviews comparing final answers to references, each found ${review.unmatched} mismatches. The reviews differed from the capped judge on ${review.disagreements} answer from 0.23. The judge accepted a general formula, but the final answer omitted a required special case that appeared earlier in the response.`)}</p>
      ${renderFollowup(next, commit, labels, t)}
      <p data-cap-controls><strong>${t('判分偏差。', 'Grading differences.')} </strong>${t(
        `对照去重后共 ${main.n+extra.n} 份。主要对照两轮共 ${sum(main.flips)} 次对错翻转。长解释对照覆盖此前解释超过 ${data.stress_min_exclusive} 字符的 ${stress.n} 份，其中 ${data.overlap} 份也在主要对照中。限长后第一、二轮由错转对分别为 ${stress.flips[0]}、${stress.flips[2]} 份，由对转错分别为 ${stress.flips[1]}、${stress.flips[3]} 份。两轮之间，原规则自身翻转 ${stress.repeat_flips[0]} 份，限长自身翻转 ${stress.repeat_flips[1]} 份。样本有限，尚不能排除偏差，也不能将变化全归因于限长。`,
        `There were ${main.n+extra.n} distinct controls. Main controls showed ${sum(main.flips)} correct/incorrect flips across both comparisons. The ${stress.n} controls with earlier explanations over ${data.stress_min_exclusive} characters include ${data.overlap} main controls. Capping changed incorrect to correct on ${stress.flips[0]} and ${stress.flips[2]} answers in the two passes, and correct to incorrect on ${stress.flips[1]} and ${stress.flips[3]}. Repeating the original rule alone yielded ${stress.repeat_flips[0]} flips, and repeating the cap yielded ${stress.repeat_flips[1]}. The sample cannot rule out bias or isolate the cap as the cause.`)}</p>
      <p>${t(`共核验 ${data.requests} 次实验请求，排除 ${data.excluded_pilot} 次试跑。`, `Verified ${data.requests} study requests and excluded ${data.excluded_pilot} pilot requests.`)}
        <a data-cap-report href="${report}">${t('实验与复核报告', 'Experiment and review')}</a> ·
        <a data-cap-json href="./${path}">${t('诊断数据', 'Diagnostic data')} (JSON)</a></p>
    </section>`;
  }

  async function load(manifest, previous, read) {
    if (!previous || !manifest.files.some(f => f.website_path === path)) return null;
    try {
      const data = await read(path);
      validate(data, previous);
      let next = null;
      if (manifest.files.some(f => f.website_path === followPath)) {
        try {
          const addition = await read(followPath);
          validateFollowup(addition, data);
          next = addition;
        } catch (error) {
          console.warn('HLE blind review rejected', error);
        }
      }
      return (id, t) => ({title: title(t), body: render(data, manifest.commit, id, t, next)});
    } catch (error) {
      console.warn('HLE reasoning cap diagnostic rejected', error);
      return null;
    }
  }

  window.vllmHustHleCap = {load};
})();
