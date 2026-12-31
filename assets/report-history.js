(() => {
  'use strict';
  const root = document.getElementById('report-history');
  const links = document.getElementById('report-history-links');
  const path = 'data/report-history-v1.json';
  const t = (zh, en) => window.vllmHustSite.getCurrentLang() === 'zh' ? zh : en;
  const escape = value => String(value).replace(/[&<>"']/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'}[c]));
  let catalog;
  let releaseIndex=[];

  // Preserve bookmarks to the old detailed report after moving it to the archive.
  if (!root && document.getElementById('five-dataset-comparison') &&
      /^#(?:method-[1-4]|method-b0|metric-[1-4]|current-qualified-compute|b0-baseline|acceptance-stages|comparison)$/.test(location.hash)) {
    location.replace('./b0-b1-legacy.html' + location.hash);
    return;
  }

  const r4Id = 'five-datasets-standard-20261113';
  const r4Source = `data/${r4Id}/summary-public-v2.json`;
  const recheckPath = 'data/hle-judge-recheck-20261230-v1.json';
  let r4Scores;

  function readR4Arm(record, archived, seal) {
    const count = n => Number.isSafeInteger(n) && n >= 0;
    const hash = value => typeof value === 'string' && /^[a-f0-9]{64}$/.test(value);
    const matched = ['contract_sha256', 'solver_index_sha256', 'judge_index_sha256'];
    if (record.request_comparison !== 'exclude_cache_salt_and_added_confidence_bounds' ||
        !hash(seal) || record.source_seal_sha256 !== seal ||
        !matched.every(key => hash(record[key]) && record[key] === archived[key]) ||
        !hash(record.rejudge_index_sha256) || record.rejudge_index_sha256 === record.judge_index_sha256 ||
        record.matched_requests !== 200 || record.verified_streams !== 200 || Object.keys(record.tracks).length !== 2) {
      throw Error('Mismatched R4 HLE answer or judge index');
    }
    const outcomes = ['correct', 'incorrect', 'unresolved'];
    const sum = row => row.reduce((a, b) => a + b, 0);
    const scores = {original: {correct: 0, unresolved: 0}, rejudged: {correct: 0, unresolved: 0}};
    for (const [name, total] of [['gold', 74], ['revision', 126]]) {
      const track = record.tracks[name];
      const old = archived.tracks[name];
      const matrix = track.transitions;
      if (track.total !== total || old.total !== total || !count(old.graded) ||
          old.successes !== track.original.correct || old.unresolved !== track.original.unresolved ||
          old.graded !== track.original.correct + track.original.incorrect ||
          !Array.isArray(matrix) || matrix.length !== 3 ||
          !matrix.every(row => Array.isArray(row) && row.length === 3 && row.every(count)) ||
          sum(matrix.map(sum)) !== total || !outcomes.every((key, i) =>
            sum(matrix[i]) === track.original[key] && sum(matrix.map(row => row[i])) === track.rejudged[key])) {
        throw Error('Inconsistent R4 HLE transitions');
      }
      for (const key of ['original', 'rejudged']) {
        scores[key].correct += track[key].correct;
        scores[key].unresolved += track[key].unresolved;
      }
    }
    const before = record.old_structural_tails;
    const after = record.new_structural_tails;
    if (!count(before) || !count(after) || !count(record.old_string_truncations) || !count(record.new_string_truncations) ||
        before + record.old_string_truncations !== scores.original.unresolved || after + record.new_string_truncations !== scores.rejudged.unresolved) {
      throw Error('Inconsistent R4 HLE whitespace counts');
    }
    return {...scores, total: record.matched_requests, before, after};
  }

  async function loadR4Scores(manifest, entry) {
    if (!entry || !manifest.files.some(file => file.website_path === recheckPath)) return null;
    const [evidence, source] = await Promise.all([recheckPath, r4Source].map(file => readPublished(manifest, file)));
    const r4 = evidence.historical_r4;
    const hle = source.datasets.filter(dataset => dataset.id === 'hle');
    if (entry.status !== 'archived' || entry.artifact_path !== r4Source || entry.date !== '2026-11-13' ||
        evidence.schema !== 'hle-judge-recheck/v1' || evidence.formal_pair !== false || evidence.date !== '2026-12-30' ||
        JSON.stringify(evidence.transition_order) !== '["correct","incorrect","unresolved"]' || JSON.stringify(evidence.confidence_bounds) !== '[0,100]' ||
        evidence.scoring_policy !== 'strict_json' || evidence.disable_any_whitespace !== true || evidence.backend !== 'xgrammar' ||
        evidence.max_tokens !== 8192 || evidence.retries !== 0 || evidence.seed !== 17 || evidence.temperature !== 0 ||
        evidence.concurrency !== 16 || evidence.enable_thinking !== false ||
        evidence.judge !== 'full-answer-b1-20261117-r8' || evidence.policy !== 'xgrammar-bounded-whitespace-confidence-v2' ||
        r4.source_path !== r4Source || r4.source_sha256 !== manifest.files.find(file => file.website_path === r4Source).sha256 ||
        source.schema !== 'sealed-five-dataset-comparison/v1' || source.run_id !== 'five-datasets-standard-reuse-20261113-r2' ||
        source.report_date !== entry.date || hle.length !== 1 || hle[0].tasks_per_arm !== 200 ||
        Object.keys(r4.arms).length !== 2 || r4.arms.B0.contract_sha256 !== r4.arms.B1.contract_sha256 ||
        r4.arms.B0.rejudge_index_sha256 === r4.arms.B1.rejudge_index_sha256) {
      throw Error('Unexpected R4 HLE recheck source');
    }
    const arms = ['B0', 'B1'].map(arm => ({arm, ...readR4Arm(r4.arms[arm], hle[0].quality[arm], hle[0].arms[arm].source_stage_seal_sha256)}));
    const cap = await window.vllmHustHleCap?.load(manifest, evidence, file => readPublished(manifest, file));
    return {arms, commit: manifest.commit, cap};
  }

  function renderR4Scores() {
    if (!r4Scores) return '';
    const report = 'https://github.com/vLLM-HUST/vllm-hust-benchmark/blob/' + r4Scores.commit + '/reports/hle-judge-recheck-20261230/README.md';
    const rate = (score, total) => (100 * score / total).toFixed(1) + '%';
    const cap = r4Scores.cap?.('r4', t);
    const scores = r4Scores.cap?.supplement?.(t);
    const results = r4Scores.arms.map(({arm, original, rejudged, total, before, after}) =>
      `<li data-r4-arm="${arm}"><strong>${arm === 'B0' ? 'B0' : 'B1 R4'}</strong> · ${t('答对', 'Correct')} ${original.correct}/${total} → ${rejudged.correct}/${total} (${rate(original.correct, total)} → ${rate(rejudged.correct, total)}) · ${t('未决', 'Unresolved')} ${original.unresolved} → ${rejudged.unresolved} · ${t('结构空白重复', 'Repeated structural whitespace')} ${before} → ${after} · ${t('判词字符串内截断', 'Truncated inside a string')} ${original.unresolved - before} → ${rejudged.unresolved - after}</li>`
    ).join('');
    return `<section id="r4-hle-recheck" class="comparison-method" data-r4-hle-recheck aria-labelledby="r4-hle-heading">
      <h4 id="r4-hle-heading">${t('R4 · HLE 原判 → 复判', 'R4 · HLE original → rejudged')}</h4>
      <ul>${results}</ul>
      <p>${t('原裁判允许 JSON 结构中出现任意空白，重复空白会耗尽输出预算。2026 年 12 月 30 日用 R8 替代裁判重评同一批答卷，限制结构空白，并将置信度限定为 0 至 100 的整数。',
        'The original judge allowed unrestricted whitespace in JSON structure. Repetitions could exhaust the output budget. On 30 December 2026 the R8 substitute judge rescored the same answers with bounded structural whitespace and integer confidence from 0 to 100.')}</p>
      <p>${t('两次使用的服务和协议不同，原协议未要求传入这些限制。复判仅供参考，原验收结论不变。',
        'The original protocol did not require these settings. The recheck used a different service and protocol. It is for reference only and leaves the original acceptance decision unchanged.')}
      <a href="${report}" data-hle-report>${t('复判报告与核验方法', 'Regrade report and verification')}</a> ·
      <a href="./${recheckPath}" data-hle-json>${t('复判证据与判分变化（JSON）', 'Recheck evidence and score transitions (JSON)')}</a></p>
      ${scores ? `<h5>${scores.title}</h5>${scores.body}` : ''}
      ${cap ? `<h5>${cap.title}</h5>${cap.body}` : ''}
    </section>`;
  }

  function render() {
    if (links) {
      const archive = root ? '' : `<a href="./report-history.html">${t('历史报告（按日期）', 'Report archive by date')}</a> · `;
      links.innerHTML = `${archive}<a href="./b0-b1.html">${t('B0/B1 版本对照', 'Compare B0/B1 releases')}</a>`;
    }
    if (!root) return;
    document.getElementById('history-title').textContent = t('历史报告', 'Report archive');
    document.getElementById('history-lead').textContent = t(
      '按北京时间倒序排列。测试、发布和修订日期分列。修订不是新增推理。',
      'Newest first, Beijing time. Test, publication and revision dates are separate. A correction updates the record, but a revision is not new inference.');
    if (!catalog) return;
    const dates = [...new Set(catalog.entries.map(r => r.date))];
    const releases=releaseIndex.length?`<section class="five-dataset-panel release-archive-index" aria-labelledby="release-archive-title">
      <h2 id="release-archive-title">${t('引擎版本与专项记录','Engine versions and specialist records')}</h2>
      <ul>${releaseIndex.map(row=>`<li data-archive-release="${escape(row.id)}"><a href="./b0-b1.html?release=${escape(row.id)}${row.special?'&amp;comparison=development':''}">${escape(row.id)} · ${escape(t(row.label_zh,row.label_en))}</a>${row.date?` · <time datetime="${row.date}">${row.date}</time>`:''}</li>`).join('')}</ul>
    </section>`:'';
    const scopeOf = row => t(row.scope_zh, row.scope_en);
    const revisions = catalog.entries.filter(row => row.date_kind === 'source_revision_date');
    const common = revisions.length > 1 && revisions.every(row => scopeOf(row) === scopeOf(revisions[0]))
      ? scopeOf(revisions[0]) : '';
    const note = common ? `<p class="revision-note">${escape(common)}</p>` : '';
    const recheckLink = r4Scores
      ? `<p><a href="#r4-hle-recheck">${t('查看 R4 的 HLE 复判（仅重新运行裁判）', 'View the R4 HLE recheck (judge rerun only)')}</a></p>` : '';
    root.innerHTML = recheckLink + releases + note + `<nav class="report-date-index" aria-label="${t('归档日期', 'Archive dates')}">${dates.map(day => `<a href="#date-${day}">${day}</a>`).join(' · ')}</nav>` + dates.map(day => {
      const rows = catalog.entries.filter(r => r.date === day);
      return `<section class="five-dataset-panel report-date-group" id="date-${day}"><h2><time datetime="${day}">${day}</time></h2>${rows.map(r => {
        const label = r.id===catalog.current_report_id ? t('r6 历史报告修订','r6 archived report revision') : t('历史归档', 'Archived');
        const websiteView=r.website_view==='b0-b1.html'?'b0-b1.html?release=r6':r.website_view;
        const kind = {experiment_date:t('测试日期', 'Experiment date'), report_date:t('报告日期', 'Report date'), source_revision_date:t('来源修订日期', 'Source revision date'), archive_label_date:t('归档标识日期', 'Archive label date')}[r.date_kind];
        return `<article class="report-history-entry" data-report-id="${escape(r.id)}" data-status="${r.status}"><h3>${escape(t(r.title_zh, r.title_en))}</h3><p class="focus-status">${label} · ${kind} · ${day}</p>${r.date_kind==='source_revision_date'&&common?'':`<p>${escape(scopeOf(r))}</p>`}<p><a href="${escape(r.report_url)}">${t('原版报告', 'Original report')}</a>${websiteView ? ` · <a href="./${escape(websiteView)}">${t('网页查看', 'Website view')}</a>` : ''}${r.artifact_path ? ` · <a href="./${escape(r.artifact_path)}">${t('该版数据', 'Versioned data')}</a>` : ''}</p><details><summary>${t('来源身份', 'Source identity')}</summary><p>commit: <code>${r.source_commit}</code><br>report SHA256: <code>${r.report_sha256}</code></p></details>${r.id === r4Id ? renderR4Scores() : ''}</article>`;
      }).join('')}</section>`;
    }).join('');
    root.dataset.loaded = catalog.schema;
    root.setAttribute('aria-busy', 'false');
  }

  async function readPublished(manifest, sourcePath) {
    const entries = manifest.files.filter(f => f.website_path === sourcePath);
    if (entries.length !== 1) throw Error('Ambiguous archive source');
    const response = await fetch('./' + sourcePath, {cache:'no-cache'});
    if (!response.ok) throw Error('Missing archive source');
    const raw = await response.arrayBuffer();
    const sha = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', raw)), b => b.toString(16).padStart(2, '0')).join('');
    if (sha !== entries[0].sha256 || raw.byteLength !== entries[0].bytes) throw Error('Archive checksum mismatch');
    return JSON.parse(new TextDecoder().decode(raw));
  }
  async function loadReleaseIndex(manifest) {
    const files=['engine-release-history-v1.json','sr-development-results-v1.json','controller-product-results-v1.json'];
    const [versions,sr,controller]=await Promise.all(files.map(file=>readPublished(manifest,'data/'+file).catch(()=>null)));
    const validDate=date=>/^\d{4}-\d{2}-\d{2}$/.test(date||'')?date:null;
    const engine=versions?.schema==='vllm-hust-engine-release-history/v1'
      ?[...versions.entries,...versions.attempts].filter(row=>/^r[1-9]\d*$/.test(row.id))
        .map(row=>({...row,date:validDate(row.frozen_date)})):[];
    const special=sr?.schema==='vllm-hust-sr-development/v1'?sr.entries.filter(row=>/^sr[1-9]\d*$/.test(row.id)).map(row=>{
      const stamp=row.release_url.match(/(\d{4})(\d{2})(\d{2})$/);
      return {...row,special:true,label_zh:row.name,label_en:row.name,date:stamp?stamp.slice(1).join('-'):null};
    }):[];
    if(controller?.schema==='controller-product-results/v1'&&controller.releases.some(row=>row.id==='r8')&&!special.some(row=>row.id==='sr5')){
      special.push({id:'sr5',special:true,date:validDate(controller.updated),label_zh:'请求限流控制器',label_en:'Request throttling controller'});
    }
    return [...engine,...special].sort((a,b)=>(b.date||'').localeCompare(a.date||'')||b.id.localeCompare(a.id,undefined,{numeric:true}));
  }
  async function load() {
    const m = await fetch('./data/benchmark-source-manifest.json', {cache:'no-cache'});
    if (!m.ok) throw Error('Missing source manifest');
    const manifest = await m.json();
    if (manifest.repository !== 'vLLM-HUST/vllm-hust-benchmark' || manifest.status !== 'published-source' || !/^[a-f0-9]{40}$/.test(manifest.commit)) throw Error('Invalid source identity');
    const value = await readPublished(manifest,path);
    if (value.schema !== 'benchmark-report-history/v1' || value.timezone !== 'Asia/Shanghai' || !Array.isArray(value.entries) || !value.entries.length) throw Error('Invalid archive');
    const ids = new Set();
    value.entries.forEach((r, i) => {
      if (ids.has(r.id) || !/^[a-z0-9-]+$/.test(r.id) || !/^\d{4}-\d{2}-\d{2}$/.test(r.date) || (i && value.entries[i-1].date < r.date) ||
          !['archived', 'current'].includes(r.status) || !['experiment_date', 'report_date', 'source_revision_date', 'archive_label_date'].includes(r.date_kind) ||
          !/^[a-f0-9]{40}$/.test(r.source_commit) || !/^[a-f0-9]{64}$/.test(r.report_sha256) ||
          !r.report_url.startsWith(`https://github.com/vLLM-HUST/vllm-hust-benchmark/blob/${r.source_commit}/reports/`) ||
          !['title_zh','title_en','scope_zh','scope_en'].every(k => typeof r[k] === 'string' && r[k]) ||
          (r.artifact_path && (!/^data\/[a-zA-Z0-9_./-]+\.json$/.test(r.artifact_path) || r.artifact_path.includes('..') || !manifest.files.some(f => f.website_path === r.artifact_path))) ||
          (r.website_view && !/^(?:b0-b1|b0-b1-legacy)\.html(?:#[a-z0-9-]+)?$/.test(r.website_view))) throw Error('Invalid archive entry');
      ids.add(r.id);
    });
    const current = value.entries.filter(r => r.status === 'current');
    if (current.length !== 1 || current[0].id !== value.current_report_id || current[0].website_view !== 'b0-b1.html') throw Error('Ambiguous current report');
    // A missing or invalid recheck must not hide any original archive entry.
    [releaseIndex, r4Scores] = await Promise.all([
      loadReleaseIndex(manifest),
      loadR4Scores(manifest, value.entries.find(row => row.id === r4Id)).catch(() => null)
    ]);
    catalog = value;
    render();
    // Date sections and HLE details only exist after the verified archive renders.
    const id = location.hash.slice(1);
    if (id === 'r4-hle-recheck' || /^date-\d{4}-\d{2}-\d{2}$/.test(id)) {
      const target = document.getElementById(id);
      if (target && root.contains(target)) target.scrollIntoView();
    }
  }

  window.addEventListener('vllm-hust:langchange', render);
  render();
  if (root) load().catch(() => {
    root.dataset.error = 'publication-rejected';
    root.setAttribute('aria-busy', 'false');
    root.textContent = t('归档索引加载或校验失败，请查看 benchmark 发布源。', 'Archive unavailable or verification failed; check the benchmark publication source.');
  });
})();
