(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const directory = 'data/public-reproduction-v1/';
  const copy = {
    zh: {
      eyebrow: '配置与测试记录', heading: '公开复核资料',
      intro: '查阅脱敏配置和测试结果，下载原始计数与计时汇总。查看公开资料和离线复算均无需登录。',
      jump: '下载离线复算工具 ↓', find: '查找记录', placeholder: '搜索版本、项目或编号',
      all: '全部', config: '配置与协议', project: '项目实测与说明', report: '报告摘编', release: '发行记录', context: '仅有相关资料',
      scope: '使用范围', save: '下载本条 JSON', reference: '查看相关公开资料 ↗', permalink: '本条固定链接',
      fields: '公开字段', rates: '输出吞吐对比', task: '负载', control: '对照', candidate: '候选', delta: '吞吐变化',
      pairMethod: '单位为输出 token/s。变化按未舍入的候选值除以对照值再减一计算。不同版本、设备和负载应分开解读。',
      offline: '离线复算', how: '将下列两个文件保存到同一空目录，核对文件摘要后在该目录运行命令。使用 Python 3.10 或更高版本，无需额外安装依赖。CSV 输出使用新文件名。',
      guide: '了解硬件复跑条件 ↗',
      boundary: '可复算吞吐、配对变化和等费率成本比。只有同时提供输出 token 数和实际耗时的记录才可重算吞吐。重复收录的观测不能累加为独立试验。完整复跑仍需相应设备、模型、数据及运行时授权。',
      loading: '正在核对发布清单和文件摘要…', failed: '无法读取或核对复核资料，下载已暂停。请刷新重试。',
      missing: '当前目录未收录该入口。请选择其他记录。', hits: '条记录', empty: '没有匹配结果，请调整搜索词或分类。',
      original: '授权原件', review: '完整复核报告', bytes: '字节', digest: '与公开摘编分开校验', source: '数据提交',
    },
    en: {
      eyebrow: 'Configurations and measurements', heading: 'Public evidence',
      intro: 'Browse de-identified settings, counts and timings. Read the records and check the arithmetic offline without signing in.',
      jump: 'Offline tools ↓', find: 'Find a record', placeholder: 'Search by version, project or number',
      all: 'All', config: 'Configurations', project: 'Project results', report: 'Report extracts', release: 'Releases', context: 'Related material only',
      scope: 'Scope and exclusions', save: 'Download this JSON', reference: 'Related public material ↗', permalink: 'Permalink',
      fields: 'Public fields', rates: 'Output throughput', task: 'Workload', control: 'Control', candidate: 'Candidate', delta: 'Change',
      pairMethod: 'Output tokens/s. Change divides unrounded candidate throughput by control throughput and subtracts one. Compare only within matching versions, devices and workloads.',
      offline: 'Offline checks', how: 'Save both files in an empty folder. Verify their digests and run the command in that folder with Python 3.10 or later. Only the standard library is needed. Use a new CSV filename.',
      guide: 'Hardware run requirements ↗',
      boundary: 'Check rates, paired changes and equal-rate unit cost ratios. Throughput can be rebuilt only where token counts and measured times are present. Repeated observations are not independent runs. Full reruns require the appropriate hardware and access to models, datasets and runtimes.',
      loading: 'Checking the publication manifest and file digests…', failed: 'These files could not be loaded or verified. Downloads are disabled. Please reload.',
      missing: 'This link is not in the catalog. Choose another record.', hits: 'records', empty: 'No matches. Change the search or filter.',
      original: 'Restricted original', review: 'Full review file', bytes: 'bytes', digest: 'Verify separately from this extract', source: 'Data revision',
    },
  };
  let lang = document.documentElement.lang === 'zh' ? 'zh' : 'en';
  let selected, rows, publication, catalog, checker, group = 'all', error = false;
  const text = key => copy[lang][key];
  const field = (row, key) => row[key + '_' + lang];
  const num = i => String(i).padStart(2, '0');
  function node(tag, value) {
    const element = document.createElement(tag);
    if (value !== undefined) element.textContent = value;
    return element;
  }
  function renderList() {
    const term = $('records-search').value.trim().toLowerCase();
    const records = rows.filter(r => (group === 'all' || group === r.kind) &&
      [num(r.number),r.title_zh,r.title_en,r.summary_zh,r.summary_en].some(v => v.toLowerCase().includes(term)));
    $('match-count').textContent = records.length ? records.length + ' / ' + rows.length + ' ' + text('hits') : text('empty');
    $('record-list').replaceChildren(...records.map(row => {
      const b = node('button');
      b.type = 'button';
      b.dataset.item = row.number;
      b.append(node('span', num(row.number)), document.createTextNode(field(row, 'title')));
      b.setAttribute('aria-current', String(row === selected));
      return b;
    }));
  }
  function renderPairs() {
    const data = selected.data;
    const show = selected.kind === 'release' && Array.isArray(data.pairs);
    $('paired').hidden = !show;
    if (!show) return;
    $('pair-description').textContent = data.control + ' → ' + data.candidate;
    $('pair-head').replaceChildren(...['task','control','candidate','delta'].map(k => node('th', text(k))));
    $('pair-rows').replaceChildren(...data.pairs.map(p => {
      const a = p.control.output_tokens_per_second, b = p.candidate.output_tokens_per_second;
      const tr = node('tr');
      tr.append(...[p.label + (p.variant ? ' · ' + p.variant : ''), a.toFixed(2), b.toFixed(2),
        (b > a ? '+' : '') + ((b/a-1)*100).toFixed(2) + '%'].map(v => node('td',v)));
      return tr;
    }));
  }
  function renderSelected() {
    $('record').hidden = !selected;
    $('load-status').textContent = selected ? '' : text('missing');
    $('record-download').disabled = !selected;
    $('record-list').querySelectorAll('button').forEach(b =>
      b.setAttribute('aria-current',String(Number(b.dataset.item) === selected?.number)));
    if (!selected) return;
    $('record-id').textContent = num(selected.number) + ' / ' + text(selected.kind);
    for (const [id, key] of [['title','title'],['summary','summary'],['limit','omitted']]) {
      $('record-' + id).textContent = field(selected,key);
    }
    $('record-data').textContent = JSON.stringify(selected.data, null, 2);
    $('record-data').scrollTop = 0;
    $('record-permalink').href = './reproduce.html?item=' + selected.number;
    $('reference').href = new URL(selected.reference, location.origin).href;
    const source = selected.original || selected.review_file;
    $('origin-digest').textContent = source ? text(selected.original ? 'original' : 'review') +
      ' · ' + source.bytes + ' ' + text('bytes') + ' · ' + text('digest') + '\nSHA-256  ' + source.sha256 : '';
    renderPairs();
  }
  function render() {
    lang = document.documentElement.lang === 'zh' ? 'zh' : 'en';
    document.querySelectorAll('[data-copy]').forEach(el => { el.textContent = text(el.dataset.copy); });
    $('records-search').placeholder = text('placeholder');
    $('record-list').setAttribute('aria-label', text('find'));
    $('categories').setAttribute('aria-label', text('find'));
    if (!rows) {
      $('load-status').textContent = text(error ? 'failed' : 'loading');
      return;
    }
    $('categories').replaceChildren(...['all','release','config','report','project','context'].map(k => {
      const b = node('button',text(k));
      b.type = 'button';
      b.setAttribute('aria-pressed',String(k === group));
      b.addEventListener('click',() => {
        group = k;
        $('categories').querySelectorAll('button').forEach(t => t.setAttribute('aria-pressed',String(t === b)));
        renderList();
      });
      return b;
    }));
    renderList();
    renderSelected();
    $('revision').textContent = text('source') + ' · ' + publication.commit;
  }
  function readLocation() {
    const params = new URLSearchParams(location.search);
    selected = params.has('ref') ? rows.find(r => r.key === params.get('ref'))
      : rows.find(r => r.number === Number(params.get('item') ?? 41));
  }
  $('record-list').addEventListener('click',event => {
    const target = event.target.closest('[data-item]');
    if (!target) return;
    selected = rows.find(r => r.number === Number(target.dataset.item));
    history.pushState(null,'','?item=' + selected.number);
    renderSelected();
    if (matchMedia('(max-width:840px)').matches) $('record').focus({preventScroll:true});
    if ($('record').getBoundingClientRect().top < 75 || matchMedia('(max-width:840px)').matches) {
      $('record').scrollIntoView({block:'start'});
    }
  });
  $('records-search').addEventListener('input',renderList);
  $('record-download').addEventListener('click',() => {
    if (!selected) return;
    const link = node('a');
    link.href = URL.createObjectURL(new Blob([JSON.stringify(selected,null,2)+'\n'],{type:'application/json'}));
    link.download = 'public-record-' + num(selected.number) + '.json';
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href),30000);
  });
  window.addEventListener('popstate', () => { if (rows) {readLocation(); renderSelected();} });
  window.addEventListener('vllm-hust:langchange',render);
  async function get(path) {
    const response = await fetch('./' + path,{cache:'no-cache'});
    if (!response.ok || response.redirected) throw Error('Missing public evidence');
    return response;
  }
  async function verified(file) {
    const path = directory + file;
    const entries = publication.files.filter(r => r.website_path === path);
    if (entries.length !== 1) throw Error('Unregistered evidence');
    const entry = entries[0];
    const bytes = await (await get(path)).arrayBuffer();
    const hash = await crypto.subtle.digest('SHA-256',bytes);
    const hex = Array.from(new Uint8Array(hash), b => b.toString(16).padStart(2,'0')).join('');
    if (entry.sha256 !== hex || entry.bytes !== bytes.byteLength) throw Error('Digest mismatch');
    return {bytes,hex};
  }
  async function start() {
    render();
    publication = await (await get('data/benchmark-source-manifest.json')).json();
    [catalog, checker] = await Promise.all([verified('records.json'),verified('recompute.py')]);
    const data = JSON.parse(new TextDecoder().decode(catalog.bytes));
    if (data.schema !== 'public-reproduction/v1' || data.records.length !== 50 ||
        new Set(data.records.map(r=>r.key)).size !== data.records.length ||
        !data.records.every((r,i) => r.number === i+1 && /^[a-f0-9]{64}$/.test(r.key) &&
          (/^\/(?!\/)/.test(r.reference) || /^https:\/\//.test(r.reference)))) throw Error('Invalid records');
    rows = data.records;
    readLocation();
    $('record-grid').hidden = $('offline').hidden = false;
    $('all-records').href = URL.createObjectURL(new Blob([catalog.bytes],{type:'application/json'}));
    $('recompute').href = URL.createObjectURL(new Blob([checker.bytes],{type:'text/plain'}));
    $('run-command').textContent = 'python recompute.py records.json --sha256 ' + catalog.hex + ' --csv ratios.csv';
    $('file-hashes').textContent = 'SHA-256  records.json  ' + catalog.hex + '\nSHA-256  recompute.py  ' + checker.hex;
    render();
    const current = $('record-list').querySelector('[aria-current="true"]');
    if (current) $('record-list').scrollTop = current.offsetTop - $('record-list').offsetTop;
    if (location.hash === '#offline') $('offline').scrollIntoView();
    else if (location.search && selected && matchMedia('(max-width:840px)').matches) {
      $('record').scrollIntoView({block:'start'});
    }
  }
  start().catch(() => {
    rows = selected = null;
    error = true;
    $('record-grid').hidden = $('offline').hidden = true;
    $('record-download').disabled = true;
    render();
  });
})();
