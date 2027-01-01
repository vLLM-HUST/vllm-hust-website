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

  const specialistPage = './reproduce.html?resolution=specialist';
  function specialistLink(row) {
    return specialistPage+'&model='+encodeURIComponent(row.model)+'&dataset='+encodeURIComponent(row.dataset)+'#coverage';
  }

  function verifiedSpecialists(doc, table) {
    if (!Array.isArray(doc.specialist) || !Number.isSafeInteger(table?.bytes) ||
        table.bytes <= 0 || !/^[a-f0-9]{64}$/.test(table.sha256)) return false;
    const key = row => JSON.stringify([row.model,row.dataset]);
    const expected = new Set(doc.groups.filter(group=>group.kind==='specialist').map(key));
    const count = n => Number.isSafeInteger(n) && n>=0;
    if (!expected.size || doc.metrics.length!==6) return false;
    for (const row of doc.specialist) {
      if (!row || !expected.delete(key(row)) || !Array.isArray(row.metrics) ||
          ![row.note,row.note_zh].every(s=>typeof s==='string' && s.trim()) ||
          ![row.planned,row.completed,row.calls,row.success].every(count) ||
          row.completed>row.planned || row.success>row.calls) return false;
      if (row.status==='unsupported') {
        if (row.planned || row.calls || row.metrics.length || row.sha256) return false;
      } else if (row.status!=='measured' || !row.planned || !row.calls || !/^[a-f0-9]{64}$/.test(row.stream_manifest_sha256) ||
          typeof row.profile!=='string' || !row.profile.trim() || !/^[a-f0-9]{64}$/.test(row.sha256) ||
          row.metrics.length!==doc.metrics.length || !row.metrics.every((n,i)=>(i===4 && n===null) || (Number.isFinite(n) && n>=0))) {
        return false;
      }
    }
    return expected.size===0;
  }

  function verifiedHermes(doc) {
    const diagnostic = doc.hermes_audit;
    if (diagnostic?.schema!==1 || diagnostic.model!=='14b' || diagnostic.scores_changed!==false) return false;
    const {tau:t,upstream:u,toolbench:b} = diagnostic;
    const source = dataset => doc.specialist.find(r=>r.dataset===dataset && r.status==='measured' && r.model===diagnostic.model);
    const telecom = source('tau2-bench'), tools = source('toolbench');
    const count = n => Number.isSafeInteger(n) && n>=0;
    const date = s => typeof s==='string' && /^\d{4}-\d\d-\d\d$/.test(s);
    const version = s => typeof s==='string' && /^\d+\.\d+\.\d+$/.test(s);
    const commit = s => typeof s==='string' && /^[a-f0-9]{40}$/.test(s);
    if (!t || !u || !b || !telecom || !tools || t.raw_frames_saved!==false ||
        ![t.calls,t.empty_calls,t.simulator_empty,t.nonempty,t.agent_errors,t.reward,t.episodes].every(count) ||
        t.empty_calls!==t.simulator_empty+t.agent_errors || t.calls!==t.empty_calls+t.nonempty ||
        t.tool!=='run_speed_test' || t.reward!==telecom.counts?.reward || t.episodes!==telecom.planned ||
        !date(diagnostic.date) || !date(u.merged) || !count(u.pr) || !Array.isArray(u.legacy) || !Array.isArray(u.fixed) ||
        !u.legacy.includes(b.version) || !u.fixed.includes(u.stable) || ![...u.legacy,...u.fixed].every(version) ||
        ![u.stable_commit,u.main_commit].every(commit) || !Array.isArray(u.chunk_counts) ||
        !u.chunk_counts.every(count) || !u.stable_pass || u.stable_pass!==u.main_pass ||
        u.stable_pass!==u.chunk_counts.reduce((a,n)=>a+n,0)) return false;
    const g = b.grades?.historic, escaped = b.grades?.only_escape;
    if (!count(b.id) || !count(b.max_tokens) || !count(b.requests) || !Array.isArray(b.steps) || b.steps.length!==5 ||
        b.requests!==2*b.steps.length+2*b.steps.filter(r=>r?.raw_valid===false).length ||
        !Array.isArray(tools.task_rows) || !tools.task_rows.some(row=>row?.[0]===b.id && row[1]===b.steps.length-1) ||
        !g || g.tasks!==tools.planned || !count(escaped?.finish_with_answer) || escaped.tasks!==g.tasks ||
        escaped.trajectory_and_finish!==g.trajectory_and_finish ||
        !['name_hits','exact_hits','tool_steps','finish_with_answer','trajectory_and_finish'].every(key =>
          count(g[key]) && g[key]===tools.counts?.[key] && g[key]===b.grades.stream?.[key] && g[key]===b.grades.nonstream?.[key])) return false;
    const match = (a,b) => a===b && typeof a==='string' && /^[a-f0-9]{64}$/.test(a);
    return b.steps.every((r,i) => r && r.step===i+1 && r.prompt_match===true && r.generated_match===true &&
      match(r.stream_prompt_sha256,r.nonstream_prompt_sha256) && match(r.stream_generated_sha256,r.nonstream_generated_sha256) &&
      r.historical_fields_match===true &&
      [r.inputs,r.outputs,r.literal_lf,r.stream_chars,r.replay_stream_chars].every(count) &&
      (i<b.steps.length-2
        ? r.nonstream_historical_fields_match===true && r.raw_valid===true && r.stream==='parsed' && r.nonstream==='parsed' && r.nonstream_chars===r.stream_chars
        : r.nonstream_historical_fields_match===false && r.raw_valid===false && r.literal_lf>0 && r.stream==='malformed_arguments' && r.nonstream==='no_call' &&
          r.replay_stream===r.stream && r.replay_nonstream===r.nonstream && r.plain_match===true &&
          match(r.stream_generated_sha256,r.plain_generated_sha256) && r.eos===true && r.closed===true && r.outputs<b.max_tokens && r.escape_pass===4));
  }

  const relevantToHermes = row => hasHermes && row.model===audit.hermes_audit.model &&
    (row.dataset==='tau2-bench' || row.dataset==='toolbench');

  const tauTables = {'tau14-calls-download':'tau14_calls.csv','tau14-tasks-download':'tau14_tasks.csv'};
  function verifiedRetest(doc) {
    const r = doc.tau14_retest;
    if (r?.schema!==1 || r.model!==doc.hermes_audit.model || r.scores_changed!==false ||
        !/^\d{4}-\d\d-\d\d$/.test(r.date) || !r.config?.same_device || !Array.isArray(r.tasks) ||
        !Array.isArray(r.calls) || !Object.values(tauTables).every(file => {
          const table = kit.tables[file];
          return Number.isSafeInteger(table?.bytes) && table.bytes>0 && /^[a-f0-9]{64}$/.test(table.sha256);
        })) return false;
    const {tau:t,toolbench:b,upstream:u} = doc.hermes_audit;
    const {history:h,run18:a,run30:z,fixed18:x,fixed30:y,calls,tasks,swap,control} = r;
    const count = n => Number.isSafeInteger(n) && n>=0;
    const sum = key => tasks.reduce((s,v)=>s+v[key],0);
    if (a?.version!==b.version || !u.fixed.includes(z?.version) || x?.version!==a.version || y?.version!==z.version ||
        a.adapter!==true || z.adapter!==false || ![a,z,x,y].every(v =>
          [v.requests,v.zero_bytes,v.empty_objects,v.invalid,v.with_fields].every(count) &&
          v.requests===v.ids_verified && v.calls===v.zero_bytes+v.empty_objects+v.invalid+v.with_fields) ||
        a.requests!==t.responses || a.calls!==t.calls || a.zero_bytes!==t.empty_calls ||
        ![h?.requests,h?.matched,h?.normalized,h?.reconstructed].every(n=>n===a.requests) ||
        swap?.requests30!==z.requests || swap.changed30!==0 || swap.same_rewards30!==true ||
        swap.no_adapter18!=='JSONDecodeError' || swap.score18!==null || z.zero_bytes || z.invalid ||
        tasks.length!==t.episodes || calls.length!==t.empty_calls || x.requests!==t.empty_responses ||
        y.requests!==x.requests || x.zero_bytes!==calls.length || y.zero_bytes ||
        control?.insert_close_stream30?.length!==2 || !control.insert_close_stream30.every(v=>v==='empty_object')) return false;
    if (!tasks.every((v,i)=>v?.episode===i+1 && [0,1].includes(v.original) && v.original===v.reward18 &&
        [0,1].includes(v.reward30) && v.same_prompt===true && v.no_tools===true &&
        [v.zero18,v.zero30,v.objects30,v.requests18,v.requests30,v.first_turn,v.first_token].every(count)) ||
        sum('original')!==t.reward || sum('requests18')!==a.requests || sum('requests30')!==z.requests ||
        sum('zero18')!==a.zero_bytes || sum('zero30')!==z.zero_bytes || sum('objects30')!==z.empty_objects) return false;
    const changes = tasks.filter(v=>v.reward18!==v.reward30);
    if (changes.length!==1 || changes[0].first_turn!==1 || !changes[0].transfer18 || changes[0].transfer30 ||
        changes[0].env18!==1 || changes[0].env30!==1 || changes[0].action18!==1 || changes[0].action30!==0) return false;
    if (!calls.every((v,i)=>v?.id===i+1 && tasks[v.episode-1]?.episode===v.episode &&
        [v.request,v.index,v.message,v.trailing,v.bytes30,v.fragments30,v.tokens18,v.tokens30].every(count) &&
        typeof v.tool==='string' && typeof v.same_output==='boolean' && v.same_prompt===true &&
        (v.error===true ? v.role==='assistant' && v.tool===t.tool : v.error===false && v.role==='user') &&
        v.raw18==='empty_object' && v.raw30===v.raw18 && v.missing18===1 && v.bytes18===0 &&
        v.cpu18==='zero_bytes' && v.cpu30===v.stream30 && v.nonstream18===v.nonstream30 &&
        (v.closed===true ? v.stream30==='empty_object' && v.bytes30>0
          : v.closed===false && v.trailing>0 && v.stream30==='invalid_json'))) return false;
    return new Set(calls.map(c=>c.request)).size===x.requests &&
      new Set(calls.map(c=>[c.request,c.index].join('/'))).size===calls.length &&
      t.agent_errors>0 && calls.filter(v=>v.error).length===t.agent_errors &&
      calls.filter(v=>!v.closed && !v.error).length===1 &&
      calls.filter(v=>v.stream30==='empty_object').length===y.empty_objects && y.invalid===1;
  }

  function verifiedFollowup(doc) {
    const h=doc.hermes_followup, file=kit.tables['hermes_followup.csv'];
    const {model,calls,fixed18}=doc.tau14_retest;
    const bad=calls.find(v=>!v.closed);
    const count=n=>Number.isSafeInteger(n) && n>=0;
    const sha=s=>/^[a-f0-9]{40}$/.test(s);
    if (h?.schema!==1 || h.model!==model || h.call!==bad.id || h.cpu_only!==true ||
        h.scores_changed!==false || h.frontend!=='python' || !/^\d{4}-\d\d-\d\d$/.test(h.date) ||
        h.requests!==fixed18.requests || h.targets!==calls.length || h.response_tokens!==bad.tokens18 ||
        h.token_splits!==h.response_tokens-2 || !Array.isArray(h.intervals) || !h.intervals.length ||
        !h.intervals.every(n=>count(n) && n>0 && n<h.response_tokens) ||
        !Array.isArray(h.runs) || h.runs.length<3 || !count(file?.bytes) || !file.bytes ||
        !/^[a-f0-9]{64}$/.test(file.sha256)) return false;
    const missing=calls.filter(c=>c.request===bad.request).length;
    return h.runs.every((v,i)=>{
      const candidate=i>=2;
      return v?.kind===(candidate?'candidate':i?'main':'stable') &&
        (candidate ? count(v.pr) && v.pr>0 && v.ref==='#'+v.pr
          : v.pr===null && (i?v.ref==='main':/^v\d+\.\d+\.\d+$/.test(v.ref))) &&
        sha(v.revision) && sha(v.parser_blob) &&
        [v.stream_empty,v.stream_invalid,v.nonstream_empty,v.nonstream_missing,v.bytes53,
          v.chunks_ok,v.chunks_invalid].every(count) &&
        v.stream_empty+v.stream_invalid===h.targets && v.nonstream_empty+v.nonstream_missing===h.targets &&
        v.chunks_ok+v.chunks_invalid===h.token_splits+h.intervals.length &&
        v.nonstream_missing===missing && v.stream_invalid===(candidate?0:1) &&
        v.bytes53===(candidate?2:bad.bytes30) && (candidate?v.chunks_invalid:v.chunks_ok)===0 &&
        v.synthetic===(candidate?'empty':'invalid') && v.malformed_outer===v.synthetic;
    });
  }

  function renderFollowup(zh) {
    const h=audit.hermes_followup, bad=audit.tau14_retest.calls.find(c=>c.id===h.call);
    const chunks=h.token_splits+h.intervals.length;
    const missed=h.runs[0].nonstream_missing;
    $('followup-title').textContent=zh
      ? `第 ${h.call} 次 · 缺少 </tool_call> 时，流式参数在哪里结束？`
      : `Call #${h.call} · Where do streamed arguments end without </tool_call>?`;
    $('followup-finding').textContent=zh
      ? `${h.date} 核验时，${h.runs[0].ref} 和主分支仍把 ${bad.tool} 的外层右括号和尾文拼入参数。其他贡献者的两个在审补丁都只传出 {}。此前上游已修复合法空对象丢失，缺标签时的尾文问题仍待合入。`
      : `On ${h.date}, ${h.runs[0].ref} and main still included the outer closing brace and trailing text in ${bad.tool} arguments. Both open PRs from other contributors returned just {}. The earlier fix for dropped empty objects did not cover missing end tags with trailing text.`;
    const labels=zh?['版本或 PR','源码提交','流式传出 {}','本次参数字节','本次分片通过','非流式识别']
      :['Version or PR','Source','Streamed {}','Bytes in call','Splits passed','Non-streaming'];
    $('followup-head').replaceChildren(...labels.map(s=>node('th',s)));
    const link=(label,path)=>{
      const a=node('a',label);
      a.href='https://github.com/vllm-project/vllm/'+path;
      return a;
    };
    $('followup-runs').replaceChildren(...h.runs.map(v=>{
      const tr=node('tr'), th=node('th'), td=node('td');
      th.scope='row';
      th.append(v.pr?link(v.ref,'pull/'+v.pr):v.kind==='stable'?link(v.ref,'releases/tag/'+v.ref):v.ref);
      td.dataset.unit=labels[1];
      td.append(link(v.revision.slice(0,8),'blob/'+v.revision+'/vllm/tool_parsers/hermes_tool_parser.py'));
      tr.append(th,td,...[v.stream_empty+'/'+h.targets,v.bytes53,v.chunks_ok+'/'+chunks,v.nonstream_empty+'/'+h.targets].map((n,i)=>{
        const cell=node('td',n);
        cell.dataset.unit=labels[i+2];
        return cell;
      }));
      return tr;
    }));
    $('followup-method').textContent=zh
      ? `复用 ${h.requests} 个固定请求的生成 ID，在 CPU 上回放 Python Hermes。简化外围依赖，候选仅替换解析器类。${chunks} 种分片来自同一响应的 ${h.token_splits} 个二分位置和 ${h.intervals.length} 个固定步长。未启动完整服务，未重新推理或改分。`
      : `CPU replay of generated IDs from ${h.requests} fixed requests used Python Hermes with simplified dependencies. Only the parser class changed for each PR. The ${chunks} checks cover ${h.token_splits} split points and ${h.intervals.length} fixed intervals on a single response. No full server run, new inference or rescoring.`;
    $('followup-limits').textContent=zh
      ? `非流式解析在各版均漏掉同一响应的 ${missed} 个调用。另将外层 JSON 故意写错，两个补丁仍能提取 {}。调用方仍需校验完整工具调用。`
      : `Non-streaming extraction missed all ${missed} calls in the affected response on every revision. Both candidates also extracted {} from a deliberately invalid outer JSON object. Callers still need to validate the full tool call.`;
    $('hermes-followup-download').textContent=zh?'下载解析器对照 · CSV':'Parser comparison · CSV';
    $('hermes-followup-download').href='./downloads/reproduction/hermes_followup.csv?sha256='+kit.tables['hermes_followup.csv'].sha256;
    $('hermes-followup-jump').textContent=zh?'对照上游版本和候选补丁 ↓':'Compare versions and proposed fixes ↓';
    $('followup-example').textContent=zh?'展开脱敏合成示例':'Show synthetic reproducer';
    $('followup-board').textContent=zh?'查看上游 PR 跟进 →':'Upstream PR follow-up →';
  }

  function renderRetest(zh) {
    $('hermes-followup-jump').hidden=$('hermes-followup').hidden=!hasFollowup;
    if (hasFollowup) renderFollowup(zh);
    const {date,model,config:c,history:h,run18:a,run30:z,fixed18:x,fixed30:y,tasks,calls,swap} = audit.tau14_retest;
    const name = model.toUpperCase()+' τ²', total = tasks.length;
    const sum = key => tasks.reduce((s,v)=>s+v[key],0);
    const old = sum('reward18'), fresh = sum('reward30');
    const diff = tasks.find(v=>v.reward18!==v.reward30);
    const pp = ((old-fresh)*100/total).toFixed(2);
    $('tau14-title').textContent = zh ? `${name} · 同卡补充实验与逐条复核 · 原成绩不变`
      : `${name} · Same-device supplement and call review · Official score unchanged`;
    $('tau14-method').textContent = zh
      ? `${date} · 同一张 Ascend ${c.chip} · ${c.dtype.toUpperCase()} · TP${c.tp} · 温度 ${c.temperature} · 每题 ${c.trials} 次。代理与模拟用户使用同一模型。两版服务上限均为 ${c.max_model_len} token，原版 ${z.version} 显式声明 YaRN ×${c.yarn_factor} 后容量 ${c.declared_context30}。`
      : `${date} · Same Ascend ${c.chip} · ${c.dtype.toUpperCase()} · TP${c.tp} · Temperature ${c.temperature} · Trials per task ${c.trials}. Both roles used the same model. Both services capped context at ${c.max_model_len} tokens. Stock ${z.version} explicitly declared a capacity of ${c.declared_context30} for YaRN ×${c.yarn_factor}.`;
    const score = (label,n) => {
      const box = node('div',label);
      box.append(node('strong',`${n}/${total} · ${(n*100/total).toFixed(2)}%`));
      return box;
    };
    $('tau14-scores').replaceChildren(
      score(zh?'原正式成绩':'Official score',sum('original')),
      score(a.version+(zh?' · 保留兼容':' · With adapter'),old),
      score(z.version+(zh?' 原版 · 不补空对象':' stock · No adapter'),fresh));
    $('tau14-difference').textContent = zh
      ? `相差 ${pp} 个百分点，只有第 ${diff.episode} 题得分变化。两版都通过环境检查。${a.version} 调用了转人工工具 transfer_to_human_agents，${z.version} 没有调用，动作检查未通过。该题首条模拟用户回复的输入 ID 一致，生成从第 ${diff.first_token} 个 token 开始不同，此时尚无工具调用。`
      : `The ${pp} percentage point gap came entirely from task ${diff.episode}. Both runs passed the environment check. ${a.version} called transfer_to_human_agents. ${z.version} skipped it and failed the action check. With identical input IDs, the first simulated user response diverged at token ${diff.first_token}, before any tool call.`;
    $('tau14-adapter').textContent = zh
      ? `${z.version} 计分时收到 ${z.empty_objects} 个 {}，零字节参数 ${z.zero_bytes} 个。离线加回兼容逻辑，${swap.requests30} 份答复中改写了 ${swap.changed30} 份，逐题奖励不变。分差不能归因于取消兼容。对 ${a.version} 的答复取消兼容，τ² 解析空串时抛出 ${swap.no_adapter18}，无有效总分。`
      : `The scored ${z.version} run received ${z.empty_objects} empty objects and ${z.zero_bytes} zero-byte arguments. Restoring the adapter offline changed ${swap.changed30} of ${swap.requests30} responses and no task rewards. Removing it does not explain the gap. Without the adapter, ${a.version} responses triggered a ${swap.no_adapter18} on an empty string, yielding no valid score.`;
    $('tau14-task-title').textContent = zh?'逐题得分与首次生成差异':'Task rewards and first generation differences';
    const headings = zh?['题次','原成绩',a.version,z.version,'首处分叉（请求 / token）','消息数（旧 / 新）']
      : ['Task','Official',a.version,z.version,'First difference (request / token)','Messages (old / new)'];
    $('tau14-head').replaceChildren(...headings.map(s=>node('th',s)));
    $('tau14-tasks').replaceChildren(...tasks.map(v=>{
      const tr = node('tr'), th = node('th',v.episode);
      th.dataset.unit=headings[0];
      th.scope='row';
      tr.classList.toggle('changed',v.original!==v.reward30);
      tr.append(th,...[v.original,v.reward18,v.reward30,v.first_turn+' / '+v.first_token,v.messages18+' / '+v.messages30].map((n,i)=>{
        const td=node('td',n);
        td.dataset.unit=headings[i+1];
        return td;
      }));
      return tr;
    }));
    $('tau14-note').textContent = zh
      ? '请求、token 位置均从 1 起算。各题首次分叉时，输入 ID 都一致，双方该次输出均无工具调用。推理环境随版本变化，单轮小样本不足以判断版本总体优劣。'
      : 'Request and token positions start at 1. Each task first diverged on identical input IDs with no tool calls in either output. The runtime also changed. One small trial cannot rank the versions overall.';
    const errors = calls.filter(v=>v.error), malformed = calls.find(v=>!v.closed);
    const refs = errors.map(v=>'#'+v.id).join(zh?'、':' and ');
    const matched = x.requests-new Set(calls.filter(v=>!v.same_output).map(v=>v.request)).size;
    $('tau14-review').textContent = zh?`原记录的 ${calls.length} 次空参数从哪里来？`:`What caused the ${calls.length} empty arguments?`;
    $('tau14-origin').textContent = zh
      ? `历史运行只留了聚合结果和摘要。重建了 ${h.reconstructed}/${h.requests} 个请求，${a.version} 复测与历史聚合字段匹配 ${h.matched}/${h.requests}。本次保留了原始流式帧和 token ID。解码后 ${calls.length} 次都明确生成 {}，Hermes 却将空对象当成尚无参数，流式增量省略了参数键。兼容处理仅把零字节转回 {}。其中 ${calls.length-errors.length} 次为模拟用户的无参调用，${refs} 是代理误用模拟用户工具 ${errors[0].tool}，原有报错均保留。`
      : `Only aggregates and digests survived from the original run. We reconstructed ${h.reconstructed}/${h.requests} requests and matched historical fields in ${h.matched}/${h.requests} responses on ${a.version}. The rerun saved raw frames and token IDs. All ${calls.length} generated {} explicitly. Hermes treated the empty object as absent and omitted the argument key from the stream. The adapter restored only zero-byte arguments to {}. Of these calls, ${calls.length-errors.length} were parameterless simulator calls. Agent attempts ${refs} to use the simulator-only ${errors[0].tool} remained errors.`;
    $('tau14-fixed').textContent = zh
      ? `另用 ${x.requests} 个固定请求回放，不计分。两版输入 ID 全部一致，${matched} 个请求的生成 ID 一致。${z.version} 在 ${calls.length} 次目标调用中正确传出 ${y.empty_objects} 个 {}，另有 ${y.invalid} 个非法 JSON。该批次与新计分对话分开统计。`
      : `In a separate unscored replay of ${x.requests} fixed requests, all input IDs matched across versions and ${matched} requests also had identical output IDs. Of the ${calls.length} target calls, ${z.version} streamed ${y.empty_objects} valid empty objects and ${y.invalid} invalid JSON payload. These counts are separate from the scored conversations.`;
    $('tau14-tag').textContent = zh
      ? `第 ${malformed.id} 次 ${malformed.tool} 已生成完整 JSON，但漏了结束标签，后文去除首尾空白后还有 ${malformed.trailing} 个字符。${z.version} 将后文也拼进参数，形成 ${malformed.bytes30} 字节非法 JSON。只在诊断副本补上结束标签，${z.version} 即可解析该响应中的两个调用。${z.version} 的计分轨迹未出现这个异常。`
      : `Call #${malformed.id} (${malformed.tool}) had complete JSON but no closing tag, followed by ${malformed.trailing} characters after trimming whitespace. ${z.version} included trailing text in the ${malformed.bytes30}-byte invalid argument. Adding only the closing tag to a diagnostic copy restored both calls on ${z.version}. This did not occur in its scored run.`;
    $('tau14-calls-title').textContent = zh?`查看 ${calls.length} 次调用明细`:`Inspect all ${calls.length} calls`;
    const nonstream = calls.filter(v=>v.nonstream18==='empty_object').length;
    $('tau14-cpu').textContent = zh
      ? `将同一批 ${a.version} 生成 ID 交给两版 CPU 解析器。旧版流式全部漏传，新版与固定回放的结论逐条一致。两版非流式均恢复 ${nonstream} 个 {}，都未识别缺结束标签的那份响应中的两个调用。以下仅列脱敏复核结果，工具下标从 0 起算。`
      : `CPU controls used the same ${a.version} output IDs. Its streaming parser lost all empty objects. The newer parser matched the fixed replay call by call. Both non-streaming parsers recovered ${nonstream} empty objects, missing both calls in the response with the unclosed tag. De-identified results only. Tool indices start at 0.`;
    $('tau14-filter-title').textContent = zh?'筛选调用':'Filter calls';
    $('tau14-search-title').textContent = zh?'搜索工具名或调用序号':'Search tool name or call number';
    optionList('tau14-filter',zh
      ? [['all','全部调用'],['error','代理误用工具'],['tag','缺少结束标签'],['ids','生成 ID 不同']]
      : [['all','All calls'],['error','Agent tool errors'],['tag','Unclosed tag'],['ids','Output IDs differ']]);
    renderTauCalls();
    for (const [id,file] of Object.entries(tauTables)) {
      $(id).href='./downloads/reproduction/'+file+'?sha256='+kit.tables[file].sha256;
      $(id).textContent = file==='tau14_calls.csv' ? (zh?'下载逐条复核 · CSV':'Call review · CSV') : (zh?'下载逐题结果 · CSV':'Task results · CSV');
    }
  }

  function renderTauCalls() {
    if (!hasRetest) return;
    const zh = lang==='zh', {calls,run18:a,run30:z} = audit.tau14_retest;
    const filter = $('tau14-filter').value, term = $('tau14-search').value.trim().toLowerCase();
    const selected = calls.filter(v=>(filter==='all' || (filter==='error' && v.error) ||
      (filter==='tag' && !v.closed) || (filter==='ids' && !v.same_output)) &&
      (!term || v.tool.toLowerCase().includes(term) || String(v.id)===term.replace(/^#/,'')));
    $('tau14-count').textContent = selected.length ? selected.length+' / '+calls.length
      : zh?'没有匹配调用，请调整筛选或搜索词。':'No matching calls. Change the filter or search term.';
    const target = $('tau14-calls'), open = new Set([...target.querySelectorAll('details[open]')].map(el=>el.dataset.id));
    target.replaceChildren(...selected.map(v=>{
      const detail=node('details'), title=node('summary');
      detail.dataset.id=v.id;
      detail.open=open.has(String(v.id));
      const result = !v.closed ? (zh?'缺结束标签，参数非法':'Unclosed tag, invalid argument')
        : v.error ? (zh?'代理误用工具，保留报错':'Agent tool error retained')
        : zh?'模拟用户 · 无参调用':'Simulator · No arguments';
      title.append(node('span',`#${v.id} · ${v.tool}`),node('span',result));
      const same = v.same_output ? (zh?'相同':'matched') : (zh?'不同':'differed');
      const output = v.stream30==='empty_object' ? '{}' : (zh?'非法 JSON':'invalid JSON');
      detail.append(title,node('p',zh
        ? `第 ${v.episode} 题 · 消息 ${v.message} · 请求 ${v.request} · 工具下标 ${v.index}。两版均生成 {}，生成 ID ${same}（${v.tokens18} / ${v.tokens30} token）。${a.version} 流式未带参数键（${v.bytes18} 字节）。${z.version} 固定回放为 ${output}，共 ${v.fragments30} 个分片、${v.bytes30} 字节。`
        : `Task ${v.episode} · Message ${v.message} · Request ${v.request} · Tool index ${v.index}. Both generated {}. Output IDs ${same} (${v.tokens18} / ${v.tokens30} tokens). ${a.version} omitted the argument key (${v.bytes18} bytes). ${z.version} fixed replay yielded ${output} (${v.fragments30} fragments, ${v.bytes30} bytes).`));
      return detail;
    }));
  }
  $('tau14-filter').addEventListener('change',renderTauCalls);
  $('tau14-search').addEventListener('input',renderTauCalls);

  function renderHermes(zh) {
    const {date,model,tau:t,upstream:u,toolbench:b} = audit.hermes_audit;
    const name = model.toUpperCase(), task = 'ToolBench #'+b.id;
    $('hermes-title').textContent = zh
      ? `${name} · τ² 空参数与 ${task} 流式对照 · 原成绩不变`
      : `${name} · τ² empty arguments and ${task} streaming checks · Scores unchanged`;
    $('hermes-tau').replaceChildren(
      node('h4',zh?'τ² · 为什么会收到空字符串？':'τ² · Why was the argument string empty?'),
      node('p',zh
        ? `vLLM ${b.version} 的 Hermes 流式解析器把显式空对象 {} 当成尚无参数，跳过了参数片段。采集端拼接后留下空串，τ² 客户端按 JSON 解码时中断。非流式对照能返回 {}。`
        : `In vLLM ${b.version}, streaming Hermes treated an explicit {} as absent and skipped the argument fragment. The collector retained an empty string, so the τ² client failed to decode JSON. Non-streaming returned {} in the control.`),
      node('p',zh
        ? `适配器仅将零字节参数转成 {}。${t.calls} 次工具调用中有 ${t.empty_calls} 次空串，含 ${t.simulator_empty} 次模拟用户的无参调用。代理误调用户侧工具 ${t.tool} 的 ${t.agent_errors} 次仍判错。复算得分 ${t.reward}/${t.episodes}。`
        : `The adapter converted only zero-byte arguments to {}. Of ${t.calls} tool calls, ${t.empty_calls} had empty strings, including ${t.simulator_empty} parameterless simulator calls. The agent’s ${t.agent_errors} attempts to use the user-only ${t.tool} tool remained errors. Rescored reward ${t.reward}/${t.episodes}.`),
      node('p',zh
        ? '原始测试仅保存了聚合记录，未保存流式帧和生成 token ID。逐帧证据来自后续复测。'
        : 'The original test saved aggregates without raw frames or token IDs. Frame-level evidence comes from the later rerun.'));
    const link = (label,path) => {
      const a = node('a',label+' ↗');
      a.href = 'https://github.com/vllm-project/vllm/'+path;
      return a;
    };
    const parser = ref => 'blob/'+ref+'/vllm/tool_parsers/hermes_tool_parser.py';
    const total = u.chunk_counts.reduce((a,n)=>a+n,0);
    $('hermes-upstream').replaceChildren(
      node('h4',zh?'上游已修复显式空对象丢失':'Upstream fix for explicit empty objects'),
      node('p',zh
        ? `vLLM ${u.legacy.join('、')} 仍用旧逻辑。上游于 ${u.merged} 合入新版解析器，按参数文本长度发送增量，能保留 {}。${date} 已核对 ${u.fixed.join('、')} 及所列主分支提交。`
        : `vLLM ${u.legacy.join(' and ')} used the old logic. The parser rewrite merged on ${u.merged}. It sends deltas by argument text length, preserving {}. Checks on ${date} covered ${u.fixed.join(', ')} and the linked main revision.`),
      node('p',zh
        ? `CPU 解析器测试中，${u.stable} 与主分支分别有 ${u.stable_pass}/${total}、${u.main_pass}/${total} 种分片与非流式一致。该组测试仅使用合法输入，${u.stable} 和主分支仅在 CPU 上核验。缺少 arguments 字段和非法 JSON 需另行判断。`
        : `In CPU parser tests, ${u.stable} matched non-streaming on ${u.stable_pass}/${total} chunkings and main on ${u.main_pass}/${total}. These tests used valid inputs. The ${u.stable} and main checks ran on CPU only. Missing arguments and invalid JSON require separate checks.`),
      link('PR #'+u.pr,'pull/'+u.pr),
      link('v'+b.version,parser('v'+b.version)),
      link('v'+u.stable,parser(u.stable_commit)),
      link('main · '+u.main_commit.slice(0,7),parser(u.main_commit)));
    const issues = b.steps.filter(r=>!r.raw_valid);
    const matches = b.steps.length+'/'+b.steps.length;
    const same = b.steps.filter(r=>r.nonstream_historical_fields_match).length;
    $('hermes-task').textContent = task+(zh?' · 模型生成了未转义的换行':' · The model emitted unescaped line breaks');
    $('hermes-method').textContent = zh
      ? `在同型号的另一张 NPU 上，用 vLLM ${b.version} 重放存档前缀。含额外复跑和直接补全，共 ${b.requests} 次诊断请求。流式与非流式的输入及生成 token ID 逐一相同（${matches}）。历史流式回执未保存 token ID。按留存字段核对，本次流式全部匹配（${matches}），非流式仅前 ${same} 步匹配（${same}/${b.steps.length}）。异常步骤绕过解析器直接补全，生成 ID 仍相同，JSON 字符串中已有未转义的换行。`
      : `On another NPU of the same type, vLLM ${b.version} replayed archived prefixes. The ${b.requests} diagnostic requests include repeats and direct completions. Streaming and non-streaming input and output token IDs matched exactly (${matches}). The archived stream lacks token IDs. Streaming matched all saved fields on every step (${matches}). Non-streaming did so only on the first ${same} steps (${same}/${b.steps.length}). Direct completion bypassed the parser on the affected steps and produced identical IDs with unescaped line breaks inside JSON strings.`;
    const headings = zh
      ? ['步骤','输入 / 生成 token','原始 JSON','流式','非流式']
      : ['Step','Input / output tokens','Raw JSON','Streaming','Non-streaming'];
    $('hermes-head').replaceChildren(...headings.map(title=>node('th',title)));
    $('hermes-steps').replaceChildren(...b.steps.map(r=>{
      const tr = node('tr'), th = node('th',r.step);
      th.scope = 'row';
      th.dataset.unit = headings[0];
      const parsed = zh?'解析成功':'Parsed';
      const values = [
        r.inputs+' / '+r.outputs,
        r.raw_valid ? (zh?'合法':'Valid') : (zh?`${r.literal_lf} 个未转义换行`:`${r.literal_lf} unescaped LFs`),
        r.stream==='parsed' ? parsed : (zh?`Finish 参数被截短至 ${r.stream_chars} 个字符，解析失败`:`Finish cut to ${r.stream_chars} characters, invalid`),
        r.nonstream==='parsed' ? parsed : (zh?'普通文本，无工具调用':'Plain text, no call')
      ];
      tr.append(th,...values.map((value,i)=>{
        const td = node('td',value);
        td.dataset.unit = headings[i+1];
        return td;
      }));
      return tr;
    }));
    const chars = issues.map(r=>r.replay_stream_chars).join(zh?'、':' and ');
    const passed = issues.reduce((a,r)=>a+r.escape_pass,0);
    $('hermes-replay').textContent = zh
      ? `异常步骤均正常结束，未达到 ${b.max_tokens} token 上限。用 ${u.stable} 在 CPU 回放，流式分别保留 ${chars} 个参数字符，JSON 仍非法，非流式仍无调用。仅转义换行后，两版两种模式共 ${passed}/${issues.length*4} 次解析成功。这只验证格式。`
      : `The affected steps ended normally below the ${b.max_tokens}-token limit. In CPU replay, ${u.stable} streamed ${chars} argument characters respectively, still invalid. Non-streaming still returned no call. Escaping just the line breaks restored parsing in ${passed}/${issues.length*4} checks across both versions and modes. This tests syntax only.`;
    const g = b.grades.historic, escaped = b.grades.only_escape;
    $('hermes-score').textContent = zh
      ? `沿用其他题的原回执，原成绩与两种模式复算一致。工具名匹配 ${g.name_hits}/${g.tool_steps}，名称和参数严格匹配 ${g.exact_hits}/${g.tool_steps}，有效回答提交 ${g.finish_with_answer}/${g.tasks}，全轨迹匹配且提交回答 ${g.trajectory_and_finish}/${g.tasks}。第 ${issues[0].step} 步提前选择 Finish。仅转义换行可使有效提交变为 ${escaped.finish_with_answer}/${escaped.tasks}，全轨迹匹配且提交回答仍为 ${escaped.trajectory_and_finish}/${escaped.tasks}。此对照不计分，提交成功也不代表答案正确。`
      : `With the other traces held fixed, both modes reproduced the original scores. Tool names matched on ${g.name_hits}/${g.tool_steps} steps and exact calls on ${g.exact_hits}/${g.tool_steps}. Valid submissions were ${g.finish_with_answer}/${g.tasks}, full matches with answers ${g.trajectory_and_finish}/${g.tasks}. Step ${issues[0].step} chose Finish too early. Escaping line breaks alone would yield ${escaped.finish_with_answer}/${escaped.tasks} valid submissions and still ${escaped.trajectory_and_finish}/${escaped.tasks} full matches with answers. The control is excluded from scoring. Submission does not establish answer correctness.`;
    const table = kit.tables['hermes_diagnostics.csv'], download = $('hermes-download');
    download.hidden = !Number.isSafeInteger(table?.bytes) || table.bytes<=0 || !/^[a-f0-9]{64}$/.test(table.sha256);
    if (!download.hidden) {
      download.href = './downloads/reproduction/hermes_diagnostics.csv?sha256='+table.sha256;
      download.textContent = zh?'下载诊断对照 · CSV':'Download diagnostic checks · CSV';
    }
  }

  function specialistCard(row, names, labels, zh) {
    const card = node('article');
    const {model,dataset,status} = row;
    Object.assign(card.dataset,{model,dataset,status});
    const title = node('header');
    title.append(node('h4',model.toUpperCase()+' · '+dataset),node('span',labels[status]));
    const note = node('p',zh ? row.note_zh : row.note);
    note.className = 'specialist-note';
    card.append(title,note);
    if (relevantToHermes(row)) {
      const link = node('a',dataset==='tau2-bench'
        ? (zh?'空参数原因与上游修复':'Empty arguments and the upstream fix')
        : 'ToolBench #'+audit.hermes_audit.toolbench.id+(zh?' 流式与非流式对照':' streaming vs. non-streaming'));
      link.href = '#hermes-audit';
      link.addEventListener('click',()=>{ $('hermes-audit').open=true; });
      card.append(link);
      if (hasRetest && dataset==='tau2-bench') {
        const retest = node('a',zh?'同卡复测与逐条复核':'Same-device rerun and call review');
        retest.href = '#tau14-retest';
        retest.addEventListener('click',openRetest);
        card.append(retest);
      }
    }
    if (status==='unsupported') {
      const profile = node('p',row.profile);
      profile.className = 'specialist-profile fine';
      card.append(profile);
      return card;
    }
    const counts = node('p');
    counts.className = 'specialist-counts';
    const progress = {
      'hotpotqa-react-100': zh?'按协议结束':'Valid finishes',
      'syfi-coding-trace': zh?'完整回放会话':'Sessions replayed',
      'tau2-bench': zh?'已评分对话':'Episodes scored',
      toolbench: zh?'完整回放轨迹':'Traces replayed',
      visionarena: zh?'正常结束续写':'Continuations returned'
    };
    const tasks = node('span',progress[dataset]+' '+row.completed+'/'+row.planned);
    tasks.className = 'specialist-tasks';
    const calls = node('span',(zh?'成功请求 ':'Successful requests ')+row.success+'/'+row.calls);
    calls.className = 'specialist-calls';
    counts.append(tasks,calls);
    const metrics = node('dl');
    metrics.className = 'specialist-metrics';
    row.metrics.forEach((value,i)=>{
      const pair = node('div');
      const formatted = value===null ? '—' : value>0 && value<0.001 ? value.toPrecision(3) : value.toFixed(3);
      pair.append(node('dt',names[i]),node('dd',formatted));
      metrics.append(pair);
    });
    const details = node('details');
    const profile = node('p',row.profile);
    profile.className = 'specialist-profile';
    const digest = node('p',(zh?'任务结果 SHA-256  ':'Task result SHA-256  ')+row.sha256);
    const streams = node('p',(zh?'流式回执清单 SHA-256  ':'Stream manifest SHA-256  ')+row.stream_manifest_sha256);
    streams.className = 'specialist-digest';
    digest.className = 'specialist-digest';
    details.append(node('summary',zh?'服务配置与结果摘要':'Serving setup and result digest'),profile,digest,streams);
    card.append(counts,metrics,details);
    return card;
  }

  let hasSpecialists = false, hasHermes = false, hasRetest = false, hasFollowup = false;
  function showSpecialists(selectedRows,names,zh) {
    const active = $('audit-filter').value==='specialist';
    const section = $('specialist');
    $('specialist-jump').hidden = !hasSpecialists;
    $('audit-specialist').hidden = !hasSpecialists || active;
    $('audit-specialist').textContent = zh?'查看专项结果与不适用原因 →':'View specialist runs and exclusions →';
    section.hidden = $('audit-general').hidden = !active;
    const labels = zh ? {all:'全部专项',measured:'已实测',unsupported:'模型不支持'}
      : {all:'All groups',measured:'Measured',unsupported:'Unsupported model'};
    $('specialist-status').textContent = zh?'专项状态':'Specialist status';
    optionList('specialist-filter',Object.entries(labels));
    if (!active) return;
    $('audit-general').textContent = zh?'原表中的通用服务指标':'General serving metrics in the original table';
    $('specialist-title').textContent = zh?'专项评测结果':'Specialist evaluation results';
    $('specialist-summary').textContent = hasSpecialists
      ? (zh?'每组按各自的任务协议评测。各组进度和请求成功数只反映执行情况，任务得分和适用范围见各组说明。下方原表中的通用指标仍为不适用。'
           :'Each group follows its own protocol. Progress and successful request counts measure execution. See each group for scoring and limits. The original table keeps the general serving cells inapplicable.')
      : (zh?'当前发布包中没有可核验的专项清单。请查看下方原表说明。':'No verified specialist ledger is available in this release. See the original table below.');
    $('specialist-filter').closest('.audit-controls').hidden = !hasSpecialists;
    $('specialist-method').parentElement.hidden = !hasSpecialists;
    if (!hasSpecialists) return;
    const size = audit.metrics.length;
    const done = audit.specialist.filter(r=>r.status==='measured').length * size;
    const excluded = audit.specialist.length * size - done;
    const total = done + excluded;
    $('specialist-summary').prepend(zh
      ? '原表 '+total+' 格中，'+done+' 格已有对应专项实测，'+excluded+' 格因模型不支持而不适用。'
      : 'Of the original '+total+' cells, '+done+' have separate measurements and '+excluded+' are unsupported. ');
    const filter = $('specialist-filter').value;
    const rows = audit.specialist.filter(row =>
      selectedRows.some(g=>g.model===row.model && g.dataset===row.dataset) &&
      (filter==='all' || filter===row.status));
    const measured = rows.filter(row=>row.status==='measured').length;
    $('specialist-count').textContent = rows.length
      ? (zh?'当前 '+rows.length+' 组 · 已实测 '+measured+' 组 · 模型不支持 '+(rows.length-measured)+' 组'
           :rows.length+' groups · '+measured+' measured · '+(rows.length-measured)+' unsupported')
      : (zh?'没有匹配的专项。请调整筛选条件或搜索词。':'No matching specialist groups. Change the filters or search term.');
    const panel = $('hermes-audit');
    panel.hidden = !rows.some(relevantToHermes);
    if (!panel.hidden) renderHermes(zh);
    $('tau14-retest').hidden = !hasRetest || !rows.some(r=>r.model===audit.tau14_retest.model && r.dataset==='tau2-bench');
    if (!$('tau14-retest').hidden) renderRetest(zh);
    $('specialist-rows').replaceChildren(...rows.map(row=>specialistCard(row,names,labels,zh)));
    $('specialist-method').textContent = zh?'专项服务指标如何计算':'How specialist service metrics are calculated';
    $('specialist-formulas').textContent = zh
      ? '吞吐以成功请求及其 token 数除以首个请求发出至最后一个请求结束的总时间，耗时包含失败请求和调用间隔。TTFT 取成功请求从开始到首个有效输出的平均时间。TPOT 为各次成功请求中首个输出之后每个 token 的平均耗时，仅计输出至少两个 token 的请求。没有符合条件的请求时显示横线。成功率按请求次数计算。'
      : 'Throughput divides successful calls or their tokens by elapsed time from the first request to the last completion, including failed calls and gaps. TTFT averages time to first valid output across successful calls. TPOT averages per-call time per subsequent token across successful calls with at least two output tokens. A dash indicates no eligible calls. The success rate counts requests.';
    $('specialist-download').textContent = zh?'下载全部专项 · CSV':'Download all specialist results · CSV';
    $('specialist-download').href = './downloads/reproduction/specialist.csv?sha256='+kit.tables['specialist.csv'].sha256;
  }
  function optionList(id, pairs) {
    const el = $(id), prior = el.value;
    el.replaceChildren(...pairs.map(([key,label]) => new Option(label,key)));
    if (pairs.some(([key]) => key === prior)) el.value = prior;
  }
  function showAudit() {
    const zh = lang === 'zh';
    $('coverage-jump').textContent = zh ? '逐项查看数据集覆盖 ↓' : 'Explore dataset coverage ↓';
    $('specialist-jump').textContent = zh ? '专项评测结果 ↓' : 'Specialist evaluations ↓';
    if (!audit || !kit) return;
    $('tau14-jump').hidden = !hasRetest;
    if (hasRetest) $('tau14-jump').textContent = audit.tau14_retest.model.toUpperCase()+(zh?' τ² 补充实验 ↓':' τ² supplement ↓');
    const counts = kit.checks.serving_resolution;
    const labels = zh ? {all:'全部状态', reused:'已有基线', measured:'独立补测', specialist:'专项协议', missing:'缺少原件', restricted:'受限实测'}
      : {all:'All statuses', reused:'Linked control', measured:'New test', specialist:'Specialist protocol', missing:'Missing input', restricted:'Restricted'};
    const names = zh ? ['请求/s','输出 tok/s','总 tok/s','TTFT 毫秒','TPOT 毫秒','成功率 %'] : ['Req/s','Output tok/s','Total tok/s','TTFT ms','TPOT ms','Success %'];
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
    showSpecialists(selectedRows,names,zh);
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
      const evidence = node('td',labels[group.kind]);
      if (group.kind==='specialist' && hasSpecialists) {
        const link = node('a',zh?'查看专项':'View details');
        link.href = specialistLink(group);
        evidence.replaceChildren(link);
      }
      tr.append(th,evidence,...values.map((n,i)=>{
        const cell=node('td',n==null?'—':n.toFixed(2));
        cell.dataset.unit=names[i];
        return cell;
      }));
      const detail=node('tr'), cell=node('td'), sub=group.run||group;
      cell.colSpan=names.length+2;
      cell.className='audit-detail';
      const prefix = group.kind==='specialist' && hasSpecialists ? (zh?'原表适用范围 · ':'Original scope · ') : sub.planned ? sub.completed+'/'+sub.planned+(zh?' 次完成 · ':' completed · ') : '';
      cell.append(node('span',prefix+(zh ? group.note_zh : group.note)));
      detail.append(cell);
      content.append(tr,detail);
    });
    $('audit-rows').replaceChildren(content);
    $('audit-note').textContent = zh ?
      '各组只统计一次。已有基线可追溯到原配置。通用服务补测每组 200 次请求，不限制到达率，不与历史 B1 配对。TTFT 为含排队等待的平均首 token 延迟，TPOT 为后续每 token 的平均耗时。横线表示没有可公开的通用数值。受限实测仅公开配置、摘要和核验状态。下载 CSV 可看原精度和逐格依据。'
      : 'Each group is counted once. The supplementary runs do not establish any B1 pair. Each new general serving run sends 200 requests at an unbounded arrival rate. Mean TTFT includes queue time. TPOT is also a mean. A dash indicates no public serving value. Restricted runs include settings, digests and verification status only. Download the CSV for original precision and reasons.';
    $('audit-download').textContent = zh ? '下载逐格清单 · CSV' : 'Download cell ledger · CSV';
    $('audit-download').href = './downloads/reproduction/serving.csv?sha256='+kit.tables['serving.csv'].sha256;
    $('audit-evidence').textContent = zh ? '查看测试依据 · JSON' : 'View evidence · JSON';
    $('audit-matrix').textContent = zh ? '打开评测矩阵' : 'Open evaluation matrix';
    $('audit-matrix').href = './dataset-validation.html?model='+encodeURIComponent(audit.scenarios[$('audit-order').value==='14b'?'14b':'35b'])+'#validation-scenario';
    $('coverage').hidden=false;
  }
  const auditParams = {'audit-filter':'resolution', 'audit-order':'model', 'specialist-filter':'status'};
  function openRetest() {
    if (!hasRetest) return;
    $('audit-filter').value='specialist';
    if ($('audit-order').value!=='all') $('audit-order').value=audit.tau14_retest.model;
    if ($('specialist-filter').value==='unsupported') $('specialist-filter').value='all';
    $('audit-query').value='';
    $('tau14-retest').open=true;
    showAudit();
  }
  $('tau14-jump').addEventListener('click',openRetest);
  function readAuditLocation() {
    if (!audit) return;
    const query = new URLSearchParams(location.search);
    for (const [id,key] of Object.entries(auditParams)) {
      const el = $(id);
      const value = query.get(key);
      el.value = Array.from(el.options).some(o=>o.value===value) ? value : 'all';
    }
    if ((location.hash==='#tau14-retest' && hasRetest) ||
        (location.hash==='#hermes-followup' && hasFollowup)) return openRetest();
    if (location.hash==='#hermes-audit' && hasHermes) {
      $('audit-filter').value = 'specialist';
      $('hermes-audit').open = true;
    }
    $('audit-query').value = query.get('dataset') || '';
    showAudit();
  }
  function updateAuditLocation() {
    const url = new URL(location.href);
    url.search = '';
    url.hash = 'coverage';
    if ($('audit-filter').value!=='specialist') $('specialist-filter').value = 'all';
    for (const [key,param] of Object.entries(auditParams)) {
      if ($(key).value !== 'all') url.searchParams.set(param,$(key).value);
    }
    const dataset = $('audit-query').value.trim();
    if (dataset) url.searchParams.set('dataset',dataset);
    history.replaceState(history.state,'',url);
    showAudit();
  }
  $('audit-query').addEventListener('input',updateAuditLocation);
  for (const id of Object.keys(auditParams)) {
    $(id).addEventListener('change',updateAuditLocation);
  }
  async function loadAudit() {
    try {
      if (!kit || !publication.files.some(row=>row.website_path==='data/serving-coverage-v1.json')) throw Error('Missing coverage');
      const data = await verified('serving-coverage-v1.json','data/');
      const doc = JSON.parse(new TextDecoder().decode(data.bytes));
      if (doc.schema!=='serving-coverage/v1' || doc.groups.length*doc.metrics.length!==kit.checks.rows.serving ||
          !(kit.tables && kit.tables['serving.csv'])) throw Error('Invalid coverage');
      hasSpecialists=verifiedSpecialists(doc,kit.tables['specialist.csv']);
      hasHermes=hasSpecialists && verifiedHermes(doc);
      hasRetest=hasHermes && verifiedRetest(doc);
      hasFollowup=hasRetest && verifiedFollowup(doc);
      audit=doc;
      displayKit();
      readAuditLocation();
    } catch {
      audit=null;
      $('coverage').hidden=false;
      $('audit-title').textContent=lang==='zh'?'无法核对清单，请刷新页面。':'Could not verify the coverage file. Refresh the page.';
    }
  }

  const supplementFiles=['hermes_calls','hermes_segments','hermes_pairs','hermes_replay',
    'hermes_partitions','hotpot_runs','hotpot_items','historical_tails'];
  function displayExtra(zh) {
    const e=audit?.extra_checks;
    const target=$('additional-tests');
    target.hidden=$('extra-jump').hidden=true;
    if (e?.schema!==1 || e.scores_changed!==false || !e.bodies || !e.engine ||
        !supplementFiles.every(name=>/^[a-f0-9]{64}$/.test(kit.tables[name+'.csv']?.sha256)) ||
        e.pairs?.length!==kit.checks.rows.hermes_pairs || e.hotpot?.runs?.length!==kit.checks.rows.hotpot_runs ||
        e.candidates?.length!==kit.checks.rows.hermes_replay || e.engine.runs?.length!==kit.checks.rows.hermes_partitions) return;
    const runs=e.bodies.runs, labels=runs.map(v=>v.version);
    const sum=(rows,k)=>rows.reduce((s,r)=>s+Number(r[k]),0);
    const n=runs.reduce((s,r)=>s+r.entries.length,0);
    if (runs.length!==2 || !runs.every(v=>v.counts.responses_with_body===v.entries.length &&
        e.pairs.filter(p=>p.version===v.version).length===n &&
        e.hotpot.runs.filter(r=>r.version===v.version).length===6) ||
        !e.hotpot.runs.every(r=>sum(r.items,'em')===r.em && r.items.filter(x=>x.status==='completed').length===r.completed)) return;
    const t=(cn,en)=>zh?cn:en;
    const link=(txt,url)=>{
      const a=node('a',txt);
      a.href=url;
      return a;
    };
    const downloads=(...names)=>{
      const links=node('div');
      links.className='study-files';
      for(const name of names){
        const file=name+'.csv', digest=kit.tables[file].sha256;
        const a=link(file+' ↓','./downloads/reproduction/'+file+'?sha256='+digest);
        a.download=file;
        links.append(a);
      }
      return links;
    };
    const table=(id,head,rows)=>{
      const el=node('table'), thead=node('thead'), tr=node('tr'), body=node('tbody');
      el.setAttribute('aria-labelledby',id);
      tr.append(...head.map(label=>node('th',label)));
      thead.append(tr);
      for(const [name,...values] of rows){
        const row=node('tr'), th=node('th',name);
        th.scope='row';
        row.append(th);
        values.forEach((v,i)=>{
          const td=node('td',v);
          td.dataset.unit=head[i+1];
          row.append(td);
        });
        body.append(row);
      }
      el.append(thead,body);
      return el;
    };
    const heading=(id,title)=>{
      const h=node('h3',title);
      h.id=id;
      return h;
    };
    $('extra-jump').textContent=t('补测与时延复核 ↓','New experiments and latency checks ↓');
    $('extra-title').textContent=t('14B 补充实验与历史时延复核','14B experiments and historical latency checks');
    $('extra-summary').textContent=e.date+t(' · 正式成绩不变。点击下方各节查看数据与下载表格。',' · Original scores remain unchanged. Expand each section for evidence and downloads.');
    const ratio=(a,b)=>a+'/'+b;
    const closed=sum(runs.map(r=>r.counts),'segments');
    const total=sum(runs.map(r=>r.counts),'responses');
    const series=runs.map(v=>{
      const p=e.pairs.filter(x=>x.version===v.version);
      return [v.version, ratio(v.counts.segments_kept,v.counts.segments),
        ratio(p.filter(x=>x.same_prompt&&x.same_output).length,p.length),
        ratio(sum(p,'stream_kept'),sum(p,'stream_segments')),ratio(sum(p,'full_kept'),sum(p,'full_segments'))];
    });
    $('body-title').textContent=t('τ² · 工具调用之间和之后的正文去了哪里？','τ² · What happened to text between or after tool calls?');
    $('body-panel').replaceChildren(
      node('p',t(`检查 ${total} 条计分响应，${n} 条在完整结束标签后还有正文，共 ${closed} 段。计分时两版对话不同。另在同一张 910B2 上，逐个复用这 ${n} 条请求，分别请求流式和非流式输出。相同 ID 指输入和生成 ID 均一致。`,
        `Of ${total} scored responses, ${n} had ${closed} nonblank spans following complete closing tags. The two scored runs differed. We replayed those ${n} requests serially on one 910B2 in both modes. Matching IDs require identical prompt and output IDs within each pair.`)),
      table('body-title',t(['版本','计分流式保留','同 ID 对数','复测流式保留','复测非流式保留'],['Version','Scored stream','Matching IDs','Stream replay','Non-stream replay']),series),
      node('p',t('按非空正文段统计，忽略首尾空白。两个版本的分母分别取自实际生成。同版逐对比较，输入与生成 ID 都相同。跨版本只有 20/23 对生成 ID 相同。唯一降分题没有这类正文，不能据此解释分差。缺结束标签的异常另行统计。',
        'Counts are nonblank spans, ignoring surrounding whitespace. Within each version both modes produced identical IDs. Only 20/23 generations matched across versions. This issue did not occur in the only episode with a lower reward. Missing closing tags are counted separately.')),
      node('p',t('两种模式在每个版本都返回了 28 次工具调用。0.18 流式逐字保留了全部正文。另三种组合均只留下第一个调用前的文字。原计分轨迹另有 31 次工具执行报错，其中 26 次因角色用错工具，单独计入 hermes_calls.csv。','Both modes returned 28 calls per version. The 0.18 stream preserved all text exactly. The other three combinations kept only the prefix. Of 31 tool execution errors in the original logs, 26 involved tools for the other role. See hermes_calls.csv.')),
      downloads('hermes_segments','hermes_calls','hermes_pairs'),
      heading('cpu-boundary',t('同一批 token 的 CPU 解析回放','CPU parser replay of the same tokens')),
      node('p',t('仅回放 Python 解析器，0.18 直调，其余版本经委派入口，简化外围依赖。下表逐 token 输入，组合行以首个 PR 为底，另加相应引擎改动。候选代码未合入，未在 NPU 上验证。','Python parser replay with simplified dependencies and one token per delta. We called 0.18 directly and used the adapter for later versions. Each combination applies the indicated engine changes to the first PR. The candidates are unmerged and have no device validation here.')),
      table('cpu-boundary',t(['代码版本','流式保留','非流式保留','流式调用匹配','非流式调用匹配'],['Code','Stream spans','Non-stream spans','Stream calls','Non-stream calls']),e.candidates.filter(x=>x.mode==='stream').map(s=>{
        const f=e.candidates.find(r=>r.ref===s.ref && r.mode==='nonstream');
        return [s.ref.replaceAll('+',' + '),ratio(s.kept,s.segments),ratio(f.kept,f.segments),ratio(s.matched,s.calls),ratio(f.matched,f.calls)];
      })),
      node('p',t('0.36.0 和主分支另测了全部二分切点和每条 7 种步长。各自 2,057 次均只保留首个调用前的正文。流式与非流式均如此。空对象必须实际传出 {} 才算调用匹配。', 'For 0.36.0 and main, all 2,057 checks per mode across two-way splits and seven strides per response retained only the prefix. Empty arguments must decode to {} to count as a call match.')),
      node('p',t('保留正文还需检查顺序。以下将同一响应在每个内部 token 边界切为两块，逐次核对。合成样例按行输入两块，中间不插入换行，最后单独送入 EOS，预期正文为 A12D。分片次数不能当作独立题数。',
        'Order matters too. Each response was split at each internal token boundary. Feed each line as one chunk with no newline between them, then a separate EOS. Expect A12D. Splits are repeated checks of the same responses.')),
      node('pre',e.sample.join('\n')),
      node('p',t('离线包内的 replay/hermes-51937.patch 仅添加合成测试，用法见 README。','The optional replay/hermes-51937.patch in the offline kit adds one synthetic test. See README for instructions.')),
      table('cpu-boundary',t(['在迁移版上叠加','正文调序','精确匹配','样例流式','样例非流式'],['On migration PR','Reordered','Exact match','Stream','Non-stream']),e.engine.runs.map(v=>[
        v.prs.slice(1).map(i=>'#'+i).join(' + ')||t('无','None'),ratio(v.splits.permuted,v.splits.tests),ratio(v.splits.exact,v.splits.tests),v.synthetic_stream,v.synthetic_full])),
      downloads('hermes_replay','hermes_partitions'),
      node('p',t('一次早期并发试跑中，0.18 在 Hermes 初始化时出现 Already borrowed，返回 HTTP 500。另做 4 并发、每版两轮各 8 对请求，均未复现。上游 #38168 已移除这处编码调用，其他并发路径仍需单独验证。','One early 0.18 concurrency probe returned HTTP 500 with Already borrowed during Hermes initialization. Two more rounds per version with eight pairs and four workers did not reproduce it. Upstream #38168 removed this encode call. This check covers only that path.')),
      link(t('查看上游 PR 进展 →','See upstream PRs →'),'./achievements.html#upstream-followup'));
    $('hot-title').textContent=t('HotpotQA · 增加输出长度和修改提示是否有效？','HotpotQA · Do longer outputs or format reminders help?');
    const rows=[];
    for(const version of labels){
      const byPhase=Object.fromEntries(e.hotpot.runs.filter(r=>r.version===version).map(r=>[r.phase,r]));
      for(const [x,y] of ['ad','bc','ef']){
        const pair=[byPhase[x],byPhase[y]], both=f=>pair.map(f).join(' / ');
        const kind=pair[0].limit+(x==='e'?t(' · 格式提醒',' · Reminder'):t(' · 原提示',' · Original'));
        rows.push([version+' · '+kind,both(r=>r.completed),both(r=>r.em),both(r=>(r.f1*100).toFixed(2)),both(r=>r.items.filter(i=>i.failure_kind==='lookup').length)]);
      }
    }
    const size=e.hotpot.runs[0].items.length;
    $('hot-panel').replaceChildren(
      node('p',t(`同一批 ${size} 题，每个条件重复两次，按运行顺序用斜线分开。保持固定检索菜单与原评分器，未完成计零。完成题数和完全匹配题数分开列出。`,
        `The same ${size} tasks were run twice per condition. Slashes separate repeats in run order. The frozen menu and grader were unchanged. Unfinished tasks count as zero. Completion and exact match are separate.`)),
      table('hot-title',t(['版本 · 上限 · 提示','完成题数','完全匹配','词级 F1 %','误用 Lookup'],['Version · cap · prompt','Completed','Exact match','Token F1 %','Invalid Lookup']),rows),
      node('p',t('第 42 题两版均从 96 token 截断变为 122 token 正常结束，但命令后仍追加了解释。只接受 Read[n] 和 Finish[answer]。直接发出菜单标签 Lookup 或在命令后追加解释都违反原协议。格式提醒组仅在系统提示末尾追加以下文字。','On task 42 both versions went from truncation at 96 tokens to a stop at 122, still with an extra explanation. Only Read[n] and Finish[answer] are valid. Direct Lookup commands or appended explanations violate the protocol. The reminder condition appends just this text to the system message.')),
      node('pre',e.hotpot.reminder),
      ...labels.map(version=>{
        const phases=e.hotpot.runs.filter(r=>r.version===version);
        const changes=[];
        for(const [a,b] of ['ae','df']){
          const first=phases.find(r=>r.phase===a).items, second=phases.find(r=>r.phase===b).items;
          const up=first.filter((q,i)=>!q.em&&second[i].em).length;
          const down=first.filter((q,i)=>q.em&&!second[i].em).length;
          changes.push(t("新增 "+up+" 题、失去 "+down+" 题",up+" gained and "+down+" lost"));
        }
        return node('p', version+t(' · 加提醒后，第一轮完全匹配',' · Exact matches with the reminder. First run, ')+changes.join(t('。第二轮','. Second run, '))+t('。','.'));
      }),
      downloads('hotpot_runs','hotpot_items'));
    $('history-title').textContent=t('B0/B1 · 历史请求时延分位数','B0/B1 · Historical latency percentiles');
    $('history-panel').replaceChildren(
      node('p',t(`按封存请求时钟复算 ${kit.checks.rows.historical_tails} 组 TTFT 与 TPOT 的 P95、P99。C8 原版 0.18 沿用历史窗口，不能与 R11 作为同卡配对。`,
        `Recomputed TTFT and TPOT P95 and P99 for ${kit.checks.rows.historical_tails} groups from archived request clocks. The 0.18 C8 window is historical and cannot be paired with R11 as a same-device run.`)),
      downloads('historical_tails'),link(t('查看 B0/B1 对照 →','View the B0/B1 comparison →'),'./b0-b1.html'));
    target.hidden=$('extra-jump').hidden=false;
  }


  function showSupplement() {
    if ($('additional-tests').hidden) return;
    const id=location.hash.slice(1);
    if (['hermes-content','hotpot-recheck','tail-recovery'].includes(id)) {
      $(id).open=true;
      $(id).scrollIntoView();
    } else if (id==='additional-tests') $('additional-tests').scrollIntoView();
    else return false;
    return true;
  }
  window.addEventListener('hashchange',showSupplement);
  function displayKit() {
    if (!kit) return;
    const count = kit.checks.rows;
    const zh = lang === 'zh';
    const mib = (kit.bytes/1048576).toFixed(2) + ' MiB';
    const states = kit.checks.validation_status;
    showAudit();
    displayExtra(zh);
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
    if (hasSpecialists) {
      $('kit-scope').append(zh ? ' 专项结果另见 specialist.csv。' : ' See specialist.csv for separate task results.');
    }
    if (hasHermes && kit.tables['hermes_diagnostics.csv']) {
      const task = 'ToolBench #' + audit.hermes_audit.toolbench.id;
      const link = node('a', audit.hermes_audit.model.toUpperCase() + (zh ? ' τ² 空参数与 ' + task + ' 流式对照' : ' τ² empty arguments and ' + task + ' streaming checks'));
      link.href = './reproduce.html?resolution=specialist#hermes-audit';
      $('kit-scope').append(' ', link, zh ? ' 见 hermes_diagnostics.csv 和 README.md。' : ' · See hermes_diagnostics.csv and README.md.');
    }
    if (hasRetest) {
      const link = node('a',audit.tau14_retest.model.toUpperCase()+(zh?' τ² 同卡补充实验':' τ² same-device supplement'));
      link.href='#tau14-retest';
      link.addEventListener('click',openRetest);
      $('kit-scope').append(' ',link,zh?' 见 tau14_tasks.csv 和 tau14_calls.csv。':' · See tau14_tasks.csv and tau14_calls.csv.');
    }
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
    if (showSupplement()) return;
    if (location.hash === '#offline') $('offline').scrollIntoView();
    else if (location.hash === '#hermes-followup' && hasFollowup) $('hermes-followup').scrollIntoView();
    else if (location.hash === '#tau14-retest' && hasRetest) $('tau14-retest').scrollIntoView();
    else if (location.hash === '#hermes-audit' && !$('hermes-audit').hidden) $('hermes-audit').scrollIntoView();
    else if (location.hash === '#coverage' || location.hash === '#hermes-audit') $('coverage').scrollIntoView();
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
