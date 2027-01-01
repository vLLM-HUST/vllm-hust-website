(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const directory = 'data/public-reproduction-v1/';
  const copy = {
    zh: {
      eyebrow: '配置与测试记录', heading: '公开复核资料',
      intro: '查阅脱敏配置和测试结果，下载原始计数与计时汇总。查看公开资料和离线复算均无需登录。',
      jump: '复算步骤与文件校验 ↓', download: '下载完整离线包 ↓', kit: '完整离线包 · ZIP',
      manifest: '查看发布清单', small: '仅复算 80 组吞吐对照',
      verify: '① 下载后在文件所在目录打开终端，运行下方命令。请比对上面的 SHA-256，摘要不一致时不要运行包内脚本。',
      unpack: '② 完整解压到可写的空目录。在含有 verify.py 的目录打开终端，使用 Python 3.10 或更高版本运行下方命令。Windows 也可将 python 换成 py，macOS 和 Linux 可用 python3。无需联网、登录或安装依赖。',
      done: '③ 看到 PASS 后打开 results 文件夹，先看 pair_inputs.csv。程序会逐文件核验、复算并与 expected 中的样例核对。可以重复执行，已有不同结果时会停止，保留原文件。失败时请在新目录解压重试。',
      limits: 'sources.csv 逐项标明哪些文件随包导出，哪些仅保留来源。缺值保留为空。图文、人员资料和示例不作为测量输入。单臂、开发对照和失败试验分列，完整硬件复跑仍需相应授权。控制器、BF16 与 PegaFlow 的 HLE 未决项另列，不并入正式成绩。',
      kitError: '完整包的版本或清单暂时无法核对，请刷新重试。下方仍可单独下载轻量复算文件。', find: '查找记录', placeholder: '搜索版本、项目或编号',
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
      jump: 'Instructions and checksums ↓', download: 'Download full ZIP ↓', kit: 'Full offline package · ZIP',
      manifest: 'Release manifest', small: 'Only the 80 throughput comparisons',
      verify: '1. Open a terminal in the download directory and run this command. Compare the output with the SHA-256 above before running any bundled code.',
      unpack: '2. Extract everything to an empty writable directory. In the directory containing verify.py, use Python 3.10 or later. Replace python with py on Windows or python3 on macOS and Linux if needed. No sign-in, network or third-party packages are required.',
      done: '3. After PASS, open results. Start with pair_inputs.csv for the full calculation. The program checks the input files and compares the calculations with expected. Reruns preserve different files and stop on a mismatch. Extract to a fresh directory to try again.',
      limits: 'See sources.csv for coverage and exclusions. Missing values stay blank. Presentation assets, personal information and examples are excluded from measurement inputs. Single arms, development comparisons, failures and unresolved HLE diagnostics are kept separate. Hardware reruns still require access.',
      kitError: 'The full package manifest could not be verified. Refresh to retry, or download the smaller files below.', find: 'Find a record', placeholder: 'Search by version, project or number',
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
  let kit, manifestHash;
  let audit;
  function showAudit() {
    const zh = lang === 'zh';
    $('coverage-jump').textContent = zh ? '逐项查看数据集覆盖 ↓' : 'Explore dataset coverage ↓';
    if (!audit || !kit) return;
    const counts = kit.checks.serving_resolution;
    const labels = zh ? {all:'全部状态', reused:'已有基线', measured:'独立补测', specialist:'需专项评测', missing:'缺少原件', restricted:'受限实测'}
      : {all:'All statuses', reused:'Linked control', measured:'New test', specialist:'Specialist protocol', missing:'Missing input', restricted:'Restricted'};
    const names = zh ? ['请求/s','输出 tok/s','总 tok/s','TTFT 毫秒','TPOT 毫秒','成功率 %'] : ['Req/s','Output tok/s','Total tok/s','TTFT ms','TPOT ms','Success %'];
    const optionList = (id, pairs) => {
      const el = $(id), prior = el.value;
      el.replaceChildren(...pairs.map(([key,label]) => new Option(label,key)));
      if (pairs.some(([key]) => key === prior)) el.value = prior;
    };
    const groups = audit.groups;
    const total = kit.checks.rows.serving;
    $('audit-label').textContent = zh ? '服务测试' : 'Serving tests';
    $('audit-title').textContent = zh ? '逐项核对原有 '+total+' 个未测指标' : 'Review of '+total+' previously untested cells';
    $('audit-summary').textContent = (zh ? groups.length+' 个模型与数据集组合，每组 '+names.length+' 项。' : groups.length+' model and dataset combinations × '+names.length+' metrics. ') +
      Object.entries(labels).slice(1).map(([key,label]) => label+' '+(counts[key] || 0)).join(' · ');
    $('audit-model').textContent = zh ? '模型' : 'Model';
    $('audit-type').textContent = zh ? '核对结果' : 'Disposition';
    $('audit-name').textContent = zh ? '搜索数据集' : 'Search datasets';
    optionList('audit-order',[['all',zh?'全部模型':'All models'],...Object.entries(audit.profiles).map(([key,v]) => [key,v.model])]);
    optionList('audit-filter',Object.entries(labels));
    const search = $('audit-query').value.trim().toLowerCase();
    const selectedRows = groups.filter(row =>
        ($('audit-order').value === 'all' || row.model === $('audit-order').value) &&
        ($('audit-filter').value === 'all' || row.kind === $('audit-filter').value) &&
        (row.dataset+' '+row.label).toLowerCase().includes(search));
    $('audit-count').textContent = zh ? '当前 '+selectedRows.length+' 组，共 '+selectedRows.length*names.length+' 个指标。' : selectedRows.length+' groups · '+selectedRows.length*names.length+' cells';
    if (!selectedRows.length) {
      const resolved = $('audit-filter').value === 'missing' && !counts.missing;
      $('audit-count').textContent = resolved
        ? (zh ? '缺少原件的指标已降至 0。原来缺少的 PAIO 请求已补测。' : 'No inputs remain missing. The PAIO checks have been completed.')
        : (zh ? '没有匹配项。请调整筛选条件或搜索词。' : 'No matches. Change the filters or search term.');
      if (resolved) {
        const link = node('a', zh ? '查看受限实测' : 'View restricted runs');
        link.href = './reproduce.html?resolution=restricted#coverage';
        $('audit-count').append(' ',link);
      }
    }
    $('audit-head').replaceChildren(...[zh?'模型 / 数据集':'Model / dataset',zh?'证据':'Evidence',...names].map(v=>node('th',v)));
    const content = document.createDocumentFragment();
    selectedRows.forEach(group => {
      const tr=node('tr'), th=node('th',group.model.toUpperCase()+' · '+group.dataset);
      th.scope='row';
      const values = group.values || names.map(()=>null);
      tr.append(th,node('td',labels[group.kind]),...values.map((n,i)=>{
        const cell=node('td',n==null?'—':n.toFixed(2));
        cell.dataset.unit=names[i];
        return cell;
      }));
      const detail=node('tr'), cell=node('td'), sub=group.run||group;
      cell.colSpan=names.length+2;
      cell.className='audit-detail';
      const prefix = sub.planned ? sub.completed+'/'+sub.planned+(zh?' 次完成 · ':' completed · ') : '';
      cell.append(node('span',prefix+(zh ? group.note_zh : group.note)));
      detail.append(cell);
      content.append(tr,detail);
    });
    $('audit-rows').replaceChildren(content);
    $('audit-note').textContent = zh ?
      '各组只统计一次。已有基线可追溯到原配置。补测每组 200 次请求，不限制到达率，未给历史 B1 配对。TTFT 为含排队等待的平均首 token 延迟，TPOT 为后续每 token 的平均耗时。横线表示没有可公开的通用数值。受限实测仅公开配置、摘要和核验状态。下载 CSV 可看原精度和逐格依据。'
      : 'Each group is counted once. The supplementary runs do not establish any B1 pair. Each new run sends 200 requests at an unbounded arrival rate. Mean TTFT includes queue time. TPOT is also a mean. A dash indicates no public serving value. Restricted runs include settings, digests and verification status only. Download the CSV for original precision and reasons.';
    $('audit-download').textContent = zh ? '下载逐格清单 · CSV' : 'Download cell ledger · CSV';
    $('audit-download').href = './downloads/reproduction/serving.csv?sha256='+kit.tables['serving.csv'].sha256;
    $('audit-evidence').textContent = zh ? '查看测试依据 · JSON' : 'View evidence · JSON';
    $('audit-matrix').textContent = zh ? '打开评测矩阵' : 'Open evaluation matrix';
    $('audit-matrix').href = './dataset-validation.html?model='+encodeURIComponent(audit.scenarios[$('audit-order').value==='14b'?'14b':'35b'])+'#validation-scenario';
    $('coverage').hidden=false;
  }
  const auditParams = {'audit-filter':'resolution', 'audit-order':'model'};
  function readAuditLocation() {
    if (!audit) return;
    const query = new URLSearchParams(location.search);
    for (const [id,key] of Object.entries(auditParams)) {
      const el = $(id);
      const value = query.get(key);
      el.value = Array.from(el.options).some(o=>o.value===value) ? value : 'all';
    }
    $('audit-query').value = '';
    showAudit();
  }
  $('audit-query').addEventListener('input',showAudit);
  for (const id of Object.keys(auditParams)) {
    $(id).addEventListener('change',() => {
      const url = new URL(location.href);
      url.search = '';
      url.hash = 'coverage';
      for (const [key,param] of Object.entries(auditParams)) {
        if ($(key).value !== 'all') url.searchParams.set(param,$(key).value);
      }
      history.replaceState(history.state,'',url);
      showAudit();
    });
  }
  async function loadAudit() {
    try {
      if (!kit || !publication.files.some(row=>row.website_path==='data/serving-coverage-v1.json')) throw Error('Missing coverage');
      const data = await verified('serving-coverage-v1.json','data/');
      const doc = JSON.parse(new TextDecoder().decode(data.bytes));
      if (doc.schema!=='serving-coverage/v1' || doc.groups.length*doc.metrics.length!==kit.checks.rows.serving ||
          !(kit.tables && kit.tables['serving.csv'])) throw Error('Invalid coverage');
      audit=doc;
      showAudit();
      readAuditLocation();
    } catch {
      audit=null;
      $('coverage').hidden=false;
      $('audit-title').textContent=lang==='zh'?'无法核对清单，请刷新页面。':'Could not verify the coverage file. Refresh the page.';
    }
  }

  function displayKit() {
    if (!kit) return;
    const count = kit.checks.rows;
    const zh = lang === 'zh';
    const mib = (kit.bytes/1048576).toFixed(2) + ' MiB';
    const states = kit.checks.validation_status;
    showAudit();
    $('kit-coverage').textContent = zh
      ? mib + ' · ' + count.measurements + ' 条单臂记录、' + count.ratios + ' 组吞吐对照、' + count.hle + ' 组 HLE 与 ' + count.hle_diagnostics + ' 组独立诊断，另附分组准确率、数据集验证、排行榜和调优实验。'
      : mib + ' · ' + count.measurements + ' arm records, ' + count.ratios + ' paired comparisons, ' + count.hle + ' HLE groups and ' + count.hle_diagnostics + ' separate diagnostics, plus accuracy, validation, leaderboard and tuning tables.';
    const checked = kit.checks.full_pair_side_checks;
    $('kit-evidence').textContent = zh
      ? '对照组和候选组共 ' + checked + ' 条吞吐记录，均可用输出 token 数和实测耗时复算。轻量版只用原目录，部分速率经过舍入。R10 初版可复算整段吞吐，缺少逐窗计时。原版 4.1 未通过算量核验的记录只保留计时。'
      : 'All ' + checked + ' rates in the comparisons can be checked from measured output counts and elapsed time. The smaller download uses the original published precision. Early R10 has full-phase rates only. Failed 4.1 accounting checks remain timing-only.';
    $('kit-scope').textContent = zh
      ? '核对后共 ' + count.validation + ' 格，含 ' + states.passed + ' 个配对、' + states.baseline_only + ' 个仅基线、' + (states.not_tested || 0) + ' 个仍未测、' + states.not_applicable + ' 个不适用、' + (states.restricted || 0) + ' 个受限。原表在 validation_archive.csv 中保留。引用同一实测的格子不能累加为独立试验。'
      : 'After review, ' + states.passed + ' paired, ' + states.baseline_only + ' control-only, ' + (states.not_tested || 0) + ' still untested, ' + states.not_applicable + ' inapplicable and ' + (states.restricted || 0) + ' restricted. See validation_archive.csv for the original cells. Linked measurements are shared.';
    for (const id of ['kit-download','kit-alt']) {
      $(id).textContent = text('download') + ' · ' + mib;
    }
  }
  async function loadKit() {
    if (!publication.projection) return;
    const prefix = 'downloads/reproduction/';
    try {
      const meta = await (await get(prefix+'bundle.json')).json();
      if (meta.file !== $('kit-download').download || meta.publication !== publication.commit ||
          meta.manifest_sha256 !== manifestHash || meta.policy !== publication.projection.revision || meta.manifest_entries !== publication.files.length ||
          !Number.isSafeInteger(meta.bytes) || meta.bytes <= 0 || !/^[a-f0-9]{64}$/.test(meta.sha256) ||
          meta.command !== 'python -I -B -X utf8 verify.py' || !meta.checks?.rows?.measurements ||
          !meta.checks.validation_status || meta.checks.full_pair_side_checks !== 2*meta.checks.rows.ratios || meta.checks.rows.pair_inputs !== meta.checks.rows.ratios) throw Error('Wrong archive');
      kit = meta;
      $('kit-hash').textContent = 'SHA-256  ' + meta.sha256;
      $('kit-command').textContent = meta.command;
      $('kit-verify').textContent = 'python -I -c "import hashlib,pathlib; print(hashlib.sha256(pathlib.Path(\''+meta.file+'\').read_bytes()).hexdigest())"';
      $('kit-meta').href = './'+prefix+'bundle.json';
      for (const id of ['kit-download','kit-alt']) $(id).href = './'+prefix+meta.file+'?sha256='+meta.sha256;
      displayKit();
      $('full-kit').hidden = $('kit-download').hidden = false;
    } catch {
      kit = null;
      $('kit-error').hidden = false;
    }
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
    displayKit();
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
  window.addEventListener('popstate', () => { if (rows) {readLocation(); renderSelected();readAuditLocation();} });
  window.addEventListener('vllm-hust:langchange',render);
  async function get(path) {
    const response = await fetch('./' + path,{cache:'no-cache'});
    if (!response.ok || response.redirected) throw Error('Missing public evidence');
    return response;
  }
  async function verified(file, prefix = directory) {
    const path = prefix + file;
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
    const manifest = await (await get('data/benchmark-source-manifest.json')).arrayBuffer();
    manifestHash = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',manifest)), b => b.toString(16).padStart(2,'0')).join('');
    publication = JSON.parse(new TextDecoder().decode(manifest));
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
    $('run-command').textContent = 'python -X utf8 recompute.py records.json --sha256 ' + catalog.hex + ' --csv ratios.csv';
    $('file-hashes').textContent = 'SHA-256  records.json  ' + catalog.hex + '\nSHA-256  recompute.py  ' + checker.hex;
    render();
    await loadKit();
    await loadAudit();
    const current = $('record-list').querySelector('[aria-current="true"]');
    if (current) $('record-list').scrollTop = current.offsetTop - $('record-list').offsetTop;
    if (location.hash === '#offline') $('offline').scrollIntoView();
    else if (location.hash === '#coverage') $('coverage').scrollIntoView();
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
