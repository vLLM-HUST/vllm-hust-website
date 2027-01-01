(function () {
    const DEFAULT_DATA_URL = './data/dataset_validation_v1.empty.json';
    const STATUS_ORDER = ['not_tested', 'baseline_only', 'queued', 'running', 'passed', 'failed', 'not_applicable', 'restricted'];
    const TREND_ORDER = ['improved', 'regressed', 'unchanged', 'not_comparable'];
    const STATUS_LABELS = {
        en: { restricted: 'Restricted', not_tested: 'Not tested', baseline_only: 'Control only', queued: 'Queued', running: 'Running', passed: 'Passed', failed: 'Failed', not_applicable: 'N/A' },
        zh: { restricted: '实测受限', not_tested: '未测试', baseline_only: '仅对照', queued: '排队中', running: '运行中', passed: '通过', failed: '失败', not_applicable: '不适用' },
    };
    const TEXT = {
        en: { all: 'All statuses', noValue: 'No result', filtered: 'Filtered', allDatasets: 'All datasets', searchDataset: 'Search datasets', page: 'Page', of: 'of', previous: 'Previous', next: 'Next', noDataTitle: 'No dataset results yet', noDataBody: 'The validation service has not published a result for this scenario. Empty cells are intentionally shown as Not tested.', sourcePending: 'Awaiting validation service artifact', sourceCellEvidence: 'Cell-level evidence in details', detailTitle: 'Cell detail', baseline: 'Recorded control', current: 'Current', delta: 'Delta', reason: 'Reason', note: 'Note', tracking: 'Tracking', updated: 'Updated', model: 'Model', hardware: 'Hardware', provenance: 'Provenance', candidates: 'B1 candidates', selected: 'Selected', exercised: 'Exercised', notExercised: 'Not exercised', notRecorded: 'Not recorded', viewSource: 'View report', notProvided: 'Not provided', timestampUnavailable: 'Timestamp unavailable', freshPrefix: 'Updated', stalePrefix: 'Stale' },
        zh: { all: '全部状态', noValue: '暂无结果', filtered: '已筛选', allDatasets: '全部数据集', searchDataset: '搜索数据集', page: '第', of: '/', previous: '上一页', next: '下一页', noDataTitle: '当前还没有数据集结果', noDataBody: '验证服务尚未为该场景发布结果。空单元格会明确显示为“未测试”。', sourcePending: '等待验证服务产物', sourceCellEvidence: '证据见单元格详情', detailTitle: '单元格详情', baseline: '已记录对照', current: '当前值', delta: '变化', reason: '原因', note: '说明', tracking: '跟踪', updated: '更新时间', model: '模型', hardware: '硬件', provenance: '来源', candidates: 'B1 候选', selected: '已选为 B1', exercised: '已执行控制动作', notExercised: '未执行控制动作', notRecorded: '未记录控制动作', viewSource: '查看报告', notProvided: '未提供', timestampUnavailable: '缺少时间戳', freshPrefix: '更新时间', stalePrefix: '结果已过期' },
    };

    const state = { data: null, index: null, program: null, scenarioId: null, status: 'all', selected: null, query: '', group: 'all', page: 1, pageSize: 20 };
    const $ = (id) => document.getElementById(id);
    const lang = () => window.vllmHustSite?.getCurrentLang?.() || 'en';
    const t = (key) => TEXT[lang()][key] || TEXT.en[key] || key;
    const statusLabel = (status) => STATUS_LABELS[lang()][status] || STATUS_LABELS.en[status] || status;

    function escapeHtml(value) {
        return String(value ?? '').replace(/[&<>"']/g, (char) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[char]);
    }

    function normalize(data) {
        if (!data || data.contract_version !== 'dataset-validation-v1' || !Array.isArray(data.datasets) || !Array.isArray(data.metrics) || !Array.isArray(data.results)) {
            throw new Error('Unsupported dataset validation contract');
        }
        const datasetIds = new Set();
        data.datasets.forEach((dataset) => {
            if (!dataset || typeof dataset.id !== 'string' || !dataset.id || datasetIds.has(dataset.id)) throw new Error('Invalid or duplicate dataset id');
            datasetIds.add(dataset.id);
        });
        const metricIds = new Set();
        data.metrics.forEach((metric) => {
            if (!metric || typeof metric.id !== 'string' || !metric.id || metricIds.has(metric.id)) throw new Error('Invalid or duplicate metric id');
            metricIds.add(metric.id);
        });
        const results = new Map();
        data.results.forEach((item) => {
            if (!item || !datasetIds.has(item.dataset_id) || !metricIds.has(item.metric_id)) throw new Error('Result references an undeclared dataset or metric');
            if (item.status !== undefined && !STATUS_ORDER.includes(item.status)) throw new Error(`Unsupported result status: ${item.status}`);
            if (item.comparison?.trend !== undefined && !TREND_ORDER.includes(item.comparison.trend)) throw new Error(`Unsupported comparison trend: ${item.comparison.trend}`);
            const key = `${item.dataset_id}:${item.metric_id}`;
            if (results.has(key)) throw new Error(`Duplicate result cell: ${key}`);
            if (item.candidate_values !== undefined) {
                if (!Array.isArray(item.candidate_values) || item.candidate_values.length === 0) throw new Error(`Invalid candidate values: ${key}`);
                const candidateIds = new Set();
                item.candidate_values.forEach((candidate) => {
                    if (!candidate || typeof candidate.candidate_id !== 'string' || !candidate.candidate_id || candidateIds.has(candidate.candidate_id) || !Number.isFinite(Number(candidate.value)) || typeof candidate.provenance?.repository !== 'string' || typeof candidate.provenance?.report_url !== 'string') {
                        throw new Error(`Invalid or duplicate candidate: ${key}`);
                    }
                    candidateIds.add(candidate.candidate_id);
                });
                const selected = item.candidate_values.find((candidate) => candidate.candidate_id === item.selected_candidate_id);
                if (!selected || Number(selected.value) !== Number(item.current_value ?? item.value)) throw new Error(`Selected candidate mismatch: ${key}`);
            }
            results.set(key, { ...item, status: item.status || 'not_tested' });
        });
        return { ...data, results };
    }

    function normalizeIndex(data) {
        if (!data || data.contract_version !== 'dataset-validation-index-v1' || !Array.isArray(data.scenarios) || data.scenarios.length === 0) {
            throw new Error('Unsupported dataset validation index');
        }
        const ids = new Set();
        data.scenarios.forEach((scenario) => {
            if (!scenario || typeof scenario.id !== 'string' || !scenario.id || ids.has(scenario.id) || typeof scenario.data_url !== 'string' || !scenario.data_url) {
                throw new Error('Invalid or duplicate validation scenario');
            }
            ids.add(scenario.id);
        });
        if (!ids.has(data.default_scenario_id) || typeof data.program_url !== 'string' || !data.program_url) throw new Error('Invalid default validation scenario or dataset program');
        return data;
    }

    function normalizeProgram(data) {
        const expected = ['mmlu-pro', 'hle-verified', 'swe-bench-pro', 'frontierscience', 'terminal-bench-2.1'];
        if (!data || data.contract_version !== 'dataset-program-v1' || !Array.isArray(data.primary_datasets) || data.primary_datasets.map((item) => item.id).join('|') !== expected.join('|')) {
            throw new Error('Unsupported dataset program contract');
        }
        if (!data.designation || data.designation.id !== 'pujiang-specified-dataset-scope' || data.designation.scope_status !== 'names-only') {
            throw new Error('Dataset program lacks the project designation');
        }
        if (!data.test_plan || data.test_plan.test_plan_version !== 'V5.5' || data.test_plan.mandatory_model !== 'Qwen/Qwen3.5-35B-A3B' || data.test_plan.formal_precision !== 'BF16' || data.test_plan.baseline_roles?.join('|') !== 'B0|B1' || typeof data.test_plan.contract_url !== 'string' || !data.test_plan.contract_url.startsWith('https://') || typeof data.test_plan.evidence_boundary !== 'string' || typeof data.test_plan.evidence_boundary_zh !== 'string') {
            throw new Error('Dataset program lacks the V5.5 acceptance contract');
        }
        const receiptGate = data.test_plan.b0_receipt_gate;
        if (!receiptGate || receiptGate.owner !== 'release-and-evaluation-engineering' || receiptGate.producer !== 'release-and-evaluation-engineering-process' || receiptGate.value_source !== 'actual-release-artifacts-and-actual-runtime' || receiptGate.prefill_actual_values !== false || receiptGate.infer_actual_values !== false || receiptGate.required_materials?.join('|') !== 'signed_release_manifest|b0_oci_repo_digest|b1_oci_repo_digest|complete_server_argv|complete_client_contract|effective_runtime_receipt|startup_receipt') {
            throw new Error('Dataset program lacks the V5.5 B0 receipt gate');
        }
        const readiness = new Set(['executable', 'asset-frozen', 'material-unfrozen', 'missing']);
        if (data.primary_datasets.some((item) => typeof item.primary_metric_zh !== 'string' || !item.primary_metric_zh || typeof item.source_url !== 'string' || !item.source_url.startsWith('https://') || !item.readiness || !readiness.has(item.readiness.status))) {
            throw new Error('Dataset program metadata is incomplete');
        }
        return data;
    }

    function renderProgram() {
        if (!state.program) return;
        const statusText = {
            en: { 'serving-evidence-only': 'Serving evidence only', 'subset-measured': 'Subset quality measured', 'contract-pending': 'Contract pending', ready: 'Ready', running: 'Running', measured: 'Measured' },
            zh: { 'serving-evidence-only': '仅有服务侧证据', 'subset-measured': '子集质量已实测', 'contract-pending': '合同待冻结', ready: '可执行', running: '执行中', measured: '已实测' },
        };
        const classText = {
            en: { 'knowledge-reasoning': 'Knowledge & reasoning', 'agentic-engineering': 'Agentic engineering', 'scientific-reasoning': 'Scientific reasoning' },
            zh: { 'knowledge-reasoning': '知识与推理', 'agentic-engineering': '智能体工程', 'scientific-reasoning': '科学推理' },
        };
        const readinessText = {
            en: { executable: 'Landed and executable', 'asset-frozen': 'Source snapshot frozen; execution contract pending', 'material-unfrozen': 'Material exists; version not frozen', missing: 'Missing' },
            zh: { executable: '已落地且可执行', 'asset-frozen': '源快照已冻结，执行合同待完成', 'material-unfrozen': '已有材料但版本未冻结', missing: '缺失' },
        };
        const designation = state.program.designation;
        const plan = state.program.test_plan;
        const receiptGate = plan.b0_receipt_gate;
        const receiptSummary = lang() === 'zh'
            ? `B0 配置与来源回执：${receiptGate.owner_zh} · 实际发布工件与实际运行`
            : 'B0 configuration and provenance receipt: release and evaluation engineering · actual release artifacts and runs';
        $('dataset-program-kicker').textContent = lang() === 'zh' ? '项目指定范围' : 'Project-designated scope';
        $('dataset-program-title').textContent = lang() === 'zh' ? '项目指定数据集' : 'Project-designated datasets';
        $('dataset-program-lede').textContent = lang() === 'zh' ? designation.scope_note_zh.replaceAll('浦江指定', '项目指定') : designation.scope_note.replaceAll('Pujiang-specified', 'Project-designated');
        $('dataset-program-contract').innerHTML = `<a href="${escapeHtml(plan.contract_url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(plan.test_plan_version)}</a><span>${escapeHtml(plan.mandatory_model)} · ${escapeHtml(plan.formal_precision)} · ${escapeHtml(plan.baseline_roles.join(' + '))}</span><span>${escapeHtml(lang() === 'zh' ? plan.optional_status_zh : plan.optional_status)}</span><span>${escapeHtml(lang() === 'zh' ? plan.evidence_boundary_zh : plan.evidence_boundary)}</span><span>${escapeHtml(receiptSummary)}</span>`;
        $('dataset-program-list').innerHTML = state.program.primary_datasets.map((dataset) => {
            let note = lang() === 'zh' ? dataset.note_zh : dataset.note;
            const handoff = dataset.id === 'mmlu-pro'
                ? `<p><a href="#midterm-native-paired-quality">${lang() === 'zh' ? '查看同环境200题开发栈质量配对及原始证据' : 'View development-stack 200-task quality results and evidence'}</a></p><p><a href="#mmlu-pro-handoff">${lang() === 'zh' ? '查看 10 月 12 日准确率与性能实测（非正式验收）' : 'View October 12 accuracy and performance measurements (not formal acceptance)'}</a></p>`
                : dataset.id === 'hle-verified'
                    ? '<p><a href="#hle-verified-handoff">' + (lang() === 'zh' ? '查看 Gold、Revision 与图文压测实测（非正式验收）' : 'View Gold, Revision and text/image load tests (not formal acceptance)') + '</a></p>'
                : dataset.id === 'frontierscience'
                    ? '<p><a href="#frontierscience-handoff">' + (lang() === 'zh' ? '查看 10 月 13 日 Olympiad、Research 与性能实测（非正式验收）' : 'View October 13 Olympiad, Research and performance measurements (not formal acceptance)') + '</a></p>'
                    : '';
            if (handoff && dataset.status !== 'subset-measured') note = (lang() === 'zh' ? '正式计划登记状态（不含下方新增实测）：' : 'Formal program record (excluding the new handoff below): ') + note;
            const metric = lang() === 'zh' ? dataset.primary_metric_zh : dataset.primary_metric;
            const contractStatus = statusText[lang()][dataset.status] || dataset.status;
            const currentReadiness = readinessText[lang()][dataset.readiness.status] || dataset.readiness.status;
            return `<article class="dataset-program-item"><div><span>${escapeHtml(classText[lang()][dataset.evaluation_class] || dataset.evaluation_class)}</span><h3><a href="${escapeHtml(dataset.source_url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(dataset.label)}</a></h3><p>${escapeHtml(note)}</p>${handoff}</div><div class="dataset-program-meta"><strong>${escapeHtml(currentReadiness)}</strong><small>${escapeHtml(contractStatus)} · ${escapeHtml(metric)}</small></div></article>`;
        }).join('');
        const policy = state.program.supplementary_material;
        $('dataset-supplementary-copy').textContent = lang() === 'zh' ? policy.rule_zh : policy.rule;
    }

    function selectScenario(index, requestedId) {
        return index.scenarios.find((scenario) => scenario.id === requestedId)
            || index.scenarios.find((scenario) => scenario.id === index.default_scenario_id);
    }

    function selectableScenarios(index, currentId) {
        return index.scenarios.filter((scenario) => scenario.selector_visible !== false || scenario.id === currentId);
    }

    function getCell(dataset, metric) {
        return state.data.results.get(`${dataset.id}:${metric.id}`) || { dataset_id: dataset.id, metric_id: metric.id, status: 'not_tested' };
    }

    function formatValue(cell, metric) {
        const rawValue = cell.current_value ?? cell.value;
        if (rawValue === null || rawValue === undefined || rawValue === '') return t('noValue');
        const value = Number(rawValue);
        if (!Number.isFinite(value)) return escapeHtml(rawValue);
        const digits = metric.unit === '%' ? 2 : value >= 100 ? 1 : 2;
        return `${value.toFixed(digits)} ${escapeHtml(cell.unit || metric.unit || '')}`.trim();
    }

    function formatBaselineValue(cell, metric) {
        const rawValue = cell.baseline_value;
        if (rawValue === null || rawValue === undefined || rawValue === '') return t('noValue');
        const value = Number(rawValue);
        if (!Number.isFinite(value)) return escapeHtml(rawValue);
        const digits = metric.unit === '%' ? 2 : value >= 100 ? 1 : 2;
        return `${value.toFixed(digits)} ${escapeHtml(cell.unit || metric.unit || '')}`.trim();
    }

    function formatDelta(cell) {
        if (cell.delta_pct === null || cell.delta_pct === undefined || cell.delta_pct === '') return '';
        const value = Number(cell.delta_pct);
        return Number.isFinite(value) ? `${value > 0 ? '+' : ''}${value.toFixed(2)}%` : escapeHtml(cell.delta_pct);
    }

    function detailMetadata(cell, data) {
        const provenance = cell.provenance || {};
        return {
            model: cell.model || data.scenario?.model || t('notProvided'),
            hardware: cell.hardware || data.scenario?.hardware || t('notProvided'),
            provenance: provenance.job_url || provenance.screenshot || provenance.report_url || provenance.artifact || data.source?.artifact_url || t('notProvided'),
        };
    }

    function provenanceHtml(value) {
        try {
            const url = new URL(value);
            if (url.protocol === 'https:') return `<a href="${escapeHtml(url.href)}" target="_blank" rel="noopener noreferrer">${t('viewSource')}</a>`;
        } catch (_) { return escapeHtml(value); }
        return escapeHtml(value);
    }

    function candidateValuesHtml(cell, metric) {
        if (!Array.isArray(cell.candidate_values) || cell.candidate_values.length === 0) return '';
        const effectivenessLabel = (value) => ({ exercised: t('exercised'), 'not-exercised': t('notExercised'), 'not-recorded': t('notRecorded') })[value] || value;
        const items = cell.candidate_values.map((candidate) => {
            const selected = candidate.candidate_id === cell.selected_candidate_id;
            const delta = formatDelta(candidate);
            const value = formatValue(candidate, metric);
            const report = candidate.provenance?.report_url ? provenanceHtml(candidate.provenance.report_url) : '';
            return `<li class="validation-candidate${selected ? ' validation-candidate--selected' : ''}"><div><strong>${escapeHtml(candidate.label)}</strong>${selected ? `<span>${t('selected')}</span>` : ''}</div><div class="validation-candidate-value">${value}${delta ? ` · ${escapeHtml(delta)}` : ''}</div><small>${escapeHtml(effectivenessLabel(candidate.runtime_effectiveness))}${report ? ` · ${report}` : ''}</small></li>`;
        }).join('');
        return `<dt>${t('candidates')}</dt><dd><ul class="validation-candidate-list">${items}</ul></dd>`;
    }

    function detailNote(cell) {
        return lang() === 'zh' ? cell.note_zh || cell.note : cell.note;
    }

    function allCells() {
        const cells = [];
        state.data.datasets.forEach((dataset) => state.data.metrics.forEach((metric) => cells.push(getCell(dataset, metric))));
        return cells;
    }

    function filteredDatasets() {
        const query = state.query.trim().toLowerCase();
        return state.data.datasets.filter((dataset) => {
            const matchesGroup = state.group === 'all' || dataset.group === state.group;
            const haystack = `${dataset.id} ${dataset.label} ${dataset.description || ''}`.toLowerCase();
            return matchesGroup && (!query || haystack.includes(query));
        });
    }

    function coverageSummary(cells) {
        const hasValue = (value) => value !== null && value !== undefined && value !== '';
        const counts = Object.fromEntries(STATUS_ORDER.map((status) => [status, 0]));
        cells.forEach((cell) => { counts[cell.status] += 1; });
        return {
            total: cells.length,
            baseline: cells.filter((cell) => hasValue(cell.baseline_value)).length,
            paired: cells.filter((cell) => hasValue(cell.baseline_value) && hasValue(cell.current_value ?? cell.value)).length,
            awaiting: counts.not_tested + counts.queued + counts.running,
            failed: counts.failed,
            notApplicable: counts.not_applicable,
        };
    }

    function renderSummary() {
        const summary = coverageSummary(allCells());
        $('validation-stat-total').textContent = summary.total;
        $('validation-stat-baseline').textContent = summary.baseline;
        $('validation-stat-paired').textContent = summary.paired;
        $('validation-stat-awaiting').textContent = summary.awaiting;
        $('validation-stat-failed').textContent = summary.failed;
        $('validation-stat-not-applicable').textContent = summary.notApplicable;
    }

    function renderMatrix() {
        const header = $('validation-table-head');
        const body = $('validation-table-body');
        const datasets = filteredDatasets();
        const pageCount = Math.max(1, Math.ceil(datasets.length / state.pageSize));
        state.page = Math.min(state.page, pageCount);
        const pageStart = (state.page - 1) * state.pageSize;
        const pageDatasets = datasets.slice(pageStart, pageStart + state.pageSize);
        header.innerHTML = `<th scope="col">${lang() === 'zh' ? '数据集' : 'Dataset'}</th>${state.data.metrics.map((metric) => `<th scope="col">${escapeHtml(metric.label)}<small>${escapeHtml(metric.unit || '')}</small></th>`).join('')}`;
        body.innerHTML = pageDatasets.map((dataset) => `<tr><th scope="row" class="validation-dataset"><strong>${escapeHtml(dataset.label)}</strong><small>${escapeHtml(dataset.description || '')}</small></th>${state.data.metrics.map((metric) => {
            const cell = getCell(dataset, metric);
            const delta = formatDelta(cell);
            const key = `${dataset.id}:${metric.id}`;
            const hidden = state.status !== 'all' && cell.status !== state.status;
            if (hidden) return `<td class="validation-cell" data-filtered="true"><span class="validation-filtered-cell">${t('filtered')}</span></td>`;
            const trend = TREND_ORDER.includes(cell.comparison?.trend) ? cell.comparison.trend : 'not_comparable';
            const trendText = cell.comparison?.trend ? `${cell.comparison.trend}${delta ? ` ${delta}` : ''}` : delta;
            return `<td class="validation-cell"><button class="validation-cell-button" type="button" data-cell="${escapeHtml(key)}" aria-label="${escapeHtml(dataset.label)} ${escapeHtml(metric.label)}"><span class="validation-cell-pair"><span><small>${cell.coverage==='measured'?(lang()==='zh'?'独立补测':'New test'):cell.coverage==='reused'?(lang()==='zh'?'已有基线':'Linked B0'):'Native'}</small>${formatBaselineValue(cell, metric)}</span><span><small>B1</small>${formatValue(cell, metric)}</span></span>${trendText ? `<span class="validation-cell-delta validation-trend--${trend}">${escapeHtml(trendText)}</span>` : ''}<span class="validation-status validation-status--${cell.status}">${statusLabel(cell.status)}</span></button></td>`;
        }).join('')}</tr>`).join('');
        const visible = [...body.querySelectorAll('[data-cell]')];
        if (state.selected && !visible.some(button => button.dataset.cell === state.selected)) state.selected = null;
        visible.forEach((button) => button.addEventListener('click', () => { state.selected = button.dataset.cell; renderDetail(); }));
        renderPagination(datasets.length, pageCount);
    }

    function renderPagination(total, pageCount) {
        const node = $('validation-pagination');
        if (!node) return;
        const start = total ? ((state.page - 1) * state.pageSize) + 1 : 0;
        const end = Math.min(state.page * state.pageSize, total);
        node.innerHTML = `<span>${escapeHtml(`${start}-${end} / ${total}`)}</span><button type="button" class="action-button" data-page="prev" ${state.page <= 1 ? 'disabled' : ''}>${t('previous')}</button><span>${escapeHtml(`${t('page')} ${state.page} ${t('of')} ${pageCount}`)}</span><button type="button" class="action-button" data-page="next" ${state.page >= pageCount ? 'disabled' : ''}>${t('next')}</button>`;
        node.querySelector('[data-page="prev"]')?.addEventListener('click', () => { state.page -= 1; render(); });
        node.querySelector('[data-page="next"]')?.addEventListener('click', () => { state.page += 1; render(); });
    }

    function specialistLink(cell) {
        if (cell.coverage!=='specialist' || !cell.coverageModel) return '';
        const zh = lang()==='zh';
        const href = './reproduce.html?resolution=specialist&model='+encodeURIComponent(cell.coverageModel)+
            '&dataset='+encodeURIComponent(cell.dataset_id)+'#coverage';
        return '<dt>'+(zh?'专项协议':'Specialist protocol')+'</dt><dd><a href="'+escapeHtml(href)+'">'+
            (zh?'查看这组专项结果与适用范围':'View this group’s results and scope')+'</a></dd>';
    }

    function renderDetail() {
        const panel = $('validation-detail');
        if (!state.selected) { panel.hidden = true; return; }
        const [datasetId, metricId] = state.selected.split(':');
        const dataset = state.data.datasets.find((item) => item.id === datasetId);
        const metric = state.data.metrics.find((item) => item.id === metricId);
        if (!dataset || !metric) { panel.hidden = true; return; }
        const cell = getCell(dataset, metric);
        const metadata = detailMetadata(cell, state.data);
        $('validation-detail-title').textContent = `${dataset.label} / ${metric.label}`;
        $('validation-detail-status').className = `validation-status validation-status--${cell.status}`;
        $('validation-detail-status').textContent = statusLabel(cell.status);
        $('validation-detail-description').textContent = `${dataset.description || ''} - ${metric.unit || ''}`;
        const reason = cell.reason ? `<dt>${t('reason')}</dt><dd>${escapeHtml(cell.reason)}</dd>` : '';
        const noteText = detailNote(cell);
        const note = noteText ? `<dt>${t('note')}</dt><dd>${escapeHtml(noteText)}</dd>` : '';
        const specialist = specialistLink(cell);
        const tracking = cell.tracking_url ? `<dt>${t('tracking')}</dt><dd>${escapeHtml(cell.tracking_url)}</dd>` : '';
        $('validation-detail-meta').innerHTML = `<dt>${t('baseline')}</dt><dd>${escapeHtml(cell.baseline_value ?? t('notProvided'))}</dd><dt>${t('current')}</dt><dd>${escapeHtml(cell.current_value ?? cell.value ?? t('noValue'))}</dd><dt>${t('delta')}</dt><dd>${escapeHtml(formatDelta(cell) || t('notProvided'))}</dd>${candidateValuesHtml(cell, metric)}${reason}${note}${specialist}${tracking}<dt>${t('updated')}</dt><dd>${escapeHtml(cell.updated_at || (cell.coverage ? '' : state.data.generated_at) || t('notProvided'))}</dd><dt>${t('model')}</dt><dd>${escapeHtml(metadata.model)}</dd><dt>${t('hardware')}</dt><dd>${escapeHtml(metadata.hardware)}</dd><dt>${t('provenance')}</dt><dd>${provenanceHtml(metadata.provenance)}</dd>`;
        panel.hidden = false;
    }

    function render() {
        if (!state.data) return;
        const scenario = state.data.scenario || {};
        const hasResults = state.data.results.size !== 0;
        const hasCellEvidence = [...state.data.results.values()].some((cell) =>
            ['baseline_only', 'passed'].includes(cell.status) &&
            (cell.provenance?.report_url || cell.provenance?.job_url || cell.provenance?.artifact)
        );
        $('validation-scenario').textContent = scenario.label || scenario.id || t('notProvided');
        $('validation-source').innerHTML = state.data.source?.commit
            ? `${escapeHtml(state.data.source.service)} · <strong>${escapeHtml(state.data.source.commit)}</strong>`
            : hasCellEvidence ? t('sourceCellEvidence') : t('sourcePending');
        renderFreshness();
        showReview();
        for (const selector of ['.validation-summary', '.validation-toolbar', '.validation-legend', '.validation-table-wrap', '.validation-pagination']) {
            document.querySelector(selector).hidden = !hasResults;
        }
        if (hasResults) {
            renderDatasetControls();
            renderSummary();
            renderMatrix();
            renderDetail();
        } else {
            state.selected = null;
            $('validation-detail').hidden = true;
        }
        $('validation-empty').hidden = hasResults;
    }

    function renderScenarioOptions() {
        const select = $('validation-model-select');
        select.innerHTML = selectableScenarios(state.index, state.scenarioId).map((scenario) => `<option value="${escapeHtml(scenario.id)}">${escapeHtml(scenario.label || scenario.model || scenario.id)}</option>`).join('');
        select.value = state.scenarioId;
        select.disabled = false;
    }

    function fetchJson(url) {
        return fetch(url, { cache: 'no-cache' }).then((response) => {
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            return response.json();
        });
    }

    function applyCoverage(data, doc) {
        if (doc.schema !== 'serving-coverage/v1') throw Error('Unexpected coverage schema');
        const id = data.scenario?.id;
        const named = id === doc.reference;
        const key = named ? '35b' : Object.keys(doc.scenarios).find(k => doc.scenarios[k] === id);
        if (!key || data.scenario.model !== doc.profiles[key].model) throw Error('Wrong coverage model');
        const metrics = new Set(data.metrics.map(row => row.id));
        if (doc.metrics.length !== 6 || new Set(doc.metrics).size !== 6 || doc.metrics.some(k => !metrics.has(k))) throw Error('Wrong metric set');
        const cells = new Map(data.results.map(cell => [cell.dataset_id+':'+cell.metric_id,cell]));
        const datasets = data.datasets.slice();
        const items = new Set(datasets.map(row => row.id));
        const pending = new Set(data.results.filter(r => r.status==='not_tested').map(r=>r.dataset_id+':'+r.metric_id));
        const used = new Set();
        for (const row of doc.groups.filter(row => row.model === key)) {
            if (used.has(row.dataset)) throw Error('Duplicate coverage group');
            used.add(row.dataset);
            const added = row.kind === 'measured';
            const linked = row.kind === 'reused';
            if ((added || linked) && (!Array.isArray(row.values) || row.values.length!==doc.metrics.length || !row.values.every(Number.isFinite))) throw Error('Missing measurement');
            if (!added && !linked && row.values !== undefined) throw Error('Unexpected value in an unmeasured cell');
            const controlled = row.kind === 'restricted' && row.profile === id;
            if (named && !added && !linked && !controlled) continue;
            if (named && (added || controlled) && !items.has(row.dataset)) {
                datasets.push({id:row.dataset,label:row.label,group:row.section,description:row.dataset});
                items.add(row.dataset);
            }
            if (!items.has(row.dataset)) throw Error('Unregistered dataset');
            doc.metrics.forEach((metric, pos) => {
                const address = row.dataset+':'+metric;
                const prior = cells.get(address);
                if (named && linked) {
                    if (prior?.baseline_value !== row.values[pos]) throw Error('Linked measurement changed');
                    return;
                }
                if (named ? prior : !pending.delete(address)) throw Error('Cannot replace an existing result');
                const status = {specialist:'not_applicable', missing:'not_tested', restricted:'restricted', measured:'baseline_only', reused:'baseline_only'}[row.kind];
                if (!status) throw Error('Unknown resolution');
                cells.set(address, {dataset_id:row.dataset,metric_id:metric,status,baseline_value:row.values?.[pos]??null,value:null,
                    coverage:row.kind,coverageModel:key,note:row.note,note_zh:row.note_zh,updated_at:row.run?.end||row.date,
                    provenance:{artifact:'serving-coverage-v1.json · '+row.profile}});
            });
        }
        if (pending.size) throw Error('Incomplete coverage');
        return {...data, datasets, results:[...cells.values()], reviewed:true};
    }

    async function reviewed(data) {
        if (new URLSearchParams(window.location.search).get('archive') === '1') return data;
        if (!['qwen35-35b-a3b-bf16-tp2-dataset-matrix-v1','qwen25-14b-instruct-fp16-ascend-single',
            'qwen35-35b-a3b-bf16-tp2-ep-on-ctx32k-apc-off-full-decode-only-inf-out256'].includes(data.scenario?.id)) return data;
        const path = 'data/serving-coverage-v1.json';
        const manifest = await fetchJson('./data/benchmark-source-manifest.json');
        const entry = manifest.files.find(f=>f.website_path===path);
        if (!entry) return data;
        const response = await fetch('./'+path,{cache:'no-cache'});
        if (!response.ok || response.redirected) throw Error('Unavailable coverage');
        const bytes = await response.arrayBuffer();
        const digest = await crypto.subtle.digest('SHA-256',bytes);
        if (bytes.byteLength!==entry.bytes || Array.from(new Uint8Array(digest), b=>b.toString(16).padStart(2,'0')).join('')!==entry.sha256) throw Error('Unverified coverage');
        return applyCoverage(data,JSON.parse(new TextDecoder().decode(bytes)));
    }

    function showReview() {
        const zh = lang()==='zh';
        $('matrix-serving-link').textContent = zh ? '逐项核对服务性能与缺项' : 'Review serving metrics and gaps';
        $('matrix-specialist-link').textContent = zh ? '专项评测结果与适用范围' : 'Specialist results and scope';
        $('validation-specialist').textContent = zh ? '查看专项评测' : 'View specialist evaluations';
        $('matrix-detail-link').textContent = zh ? '展开实测矩阵与历史配置' : 'View measurements and archived configurations';
        const count = [...state.data.results.values()].filter(c=>c.status==='restricted').length;
        const toggle = $('validation-archive');
        const url = new URL(window.location.href);
        url.searchParams.set('model',state.scenarioId);
        const archived = url.searchParams.get('archive')==='1';
        toggle.hidden = !state.data.reviewed && !archived;
        if (archived) url.searchParams.delete('archive'); else url.searchParams.set('archive','1');
        url.hash='validation-scenario';
        toggle.href=url.href;
        toggle.textContent = archived ? (zh?'查看补测':'Include new runs') : (zh?'仅看历史原表':'Original matrix');
        $('validation-overview').textContent = zh ? '35B 完整覆盖表' : 'All 35B datasets';
        $('validation-coverage').textContent = zh ? '查看逐项核对与下载' : 'Coverage and downloads';
        $('validation-review').textContent = state.data.reviewed ? (zh ?
            '含独立服务补测。点开单元格查看版本和条件。历史候选仍按原规则配对。受限指标 '+count+' 格。' :
            'Includes independent serving runs. Select a cell for the version and conditions. Original pairing rules apply. Restricted cells: '+count+'.') : '';
    }


    let latestLoad = 0;
    function loadScenario(scenario, updateUrl = false) {
        const load = ++latestLoad;
        state.scenarioId = scenario.id;
        state.data = null;
        state.selected = null;
        state.page = 1;
        $('validation-loading').hidden = false;
        $('validation-content').hidden = true;
        $('validation-error').hidden = true;
        renderScenarioOptions();
        if (updateUrl) {
            const url = new URL(window.location.href);
            url.searchParams.set('model', scenario.id);
            window.history.replaceState(null, '', url);
        }
        return fetchJson(scenario.data_url).then(reviewed).then((data) => {
            if (load !== latestLoad) return;
            const demo = new URLSearchParams(window.location.search).get('demo') === '1';
            const payload = demo && Array.isArray(data._demo_results) ? { ...data, results: data._demo_results } : data;
            if (payload.scenario?.id && payload.scenario.id !== scenario.id) throw new Error('Validation scenario identity mismatch');
            state.data = normalize(payload);
            if (!updateUrl && new URLSearchParams(window.location.search).has('model') && !window.location.hash) {
                const fold = $('validation-scenario').closest('details');
                if (fold) fold.open = true;
            }
            $('validation-loading').hidden = true;
            $('validation-content').hidden = false;
            render();
        }).catch(error => {
            if (load === latestLoad) throw error;
        });
    }

    function renderFreshness() {
        const node = $('validation-freshness');
        if (state.data.reviewed) {
            const zh = lang()==='zh';
            const latest = [...state.data.results.values()].filter(c=>c.coverage==='measured'||c.coverage==='restricted').map(c=>c.updated_at).filter(Boolean).sort().pop();
            node.dataset.state = 'unknown';
            node.textContent = (zh?'原表日期 ':'Archive ')+state.data.generated_at.slice(0,10)+(latest?(zh?' · 最新补测 ':' · Latest additional run ')+latest.slice(0,10)+' UTC':'');
            $('validation-source').textContent = zh?'历史原表与分配置补测，证据见各单元格':'Original observations and independent controls. See each cell for evidence.';
            return;
        }
        const timestamp = Date.parse(state.data.generated_at || '');
        if (!Number.isFinite(timestamp)) {
            node.textContent = t('timestampUnavailable');
            node.dataset.state = 'unknown';
            return;
        }
        const ageHours = Math.max(0, Date.now() - timestamp) / 3600000;
        node.textContent = `${ageHours > 24 ? t('stalePrefix') : t('freshPrefix')}: ${new Date(timestamp).toISOString()}`;
        node.dataset.state = ageHours > 24 ? 'stale' : 'fresh';
    }

    function renderDatasetControls() {
        const groupSelect = $('validation-group-filter');
        $('validation-legend-b0').textContent = lang() === 'zh' ? '已记录版本对照（不自动视为 B0）' : 'Recorded version control (not automatically B0)';
        $('validation-legend-b1').textContent = lang() === 'zh' ? '当前已实测最优的vLLM-HUST优化方案' : 'Currently best measured vLLM-HUST optimization solution';
        $('validation-legend-improved').textContent = lang() === 'zh' ? '性能提升' : 'Improved';
        $('validation-legend-regressed').textContent = lang() === 'zh' ? '性能回退' : 'Regressed';
        $('validation-group-label').textContent = lang() === 'zh' ? '分组' : 'Group';
        $('validation-search-label').textContent = lang() === 'zh' ? '数据集' : 'Dataset';
        $('validation-dataset-search').placeholder = t('searchDataset');
        const groups = [...new Set(state.data.datasets.map((dataset) => dataset.group).filter(Boolean))];
        groupSelect.innerHTML = `<option value="all">${t('allDatasets')}</option>${groups.map((group) => `<option value="${escapeHtml(group)}">${escapeHtml(group)}</option>`).join('')}`;
        groupSelect.value = groups.includes(state.group) ? state.group : 'all';
        state.group = groupSelect.value;
        $('validation-dataset-count').textContent = `${filteredDatasets().length} / ${state.data.datasets.length}`;
    }

    function init() {
        const select = $('validation-status-filter');
        STATUS_ORDER.forEach((status) => { const option = document.createElement('option'); option.value = status; option.textContent = statusLabel(status); select.appendChild(option); });
        select.addEventListener('change', () => { state.status = select.value; render(); });
        $('validation-dataset-search').addEventListener('input', (event) => { state.query = event.target.value; state.page = 1; render(); });
        $('validation-group-filter').addEventListener('change', (event) => { state.group = event.target.value; state.page = 1; render(); });
        document.addEventListener('click', (event) => { if (event.target.closest('[data-close-detail]')) { state.selected = null; renderDetail(); } });
        $('validation-model-select').addEventListener('change', (event) => {
            const scenario = selectScenario(state.index, event.target.value);
            loadScenario(scenario, true).catch(showLoadError);
        });
        const config = window.vllmHustDatasetValidationConfig || {};
        const indexPromise = config.indexUrl
            ? fetchJson(config.indexUrl).then(normalizeIndex)
            : Promise.resolve(normalizeIndex({ contract_version: 'dataset-validation-index-v1', default_scenario_id: 'default', scenarios: [{ id: 'default', label: 'Default', data_url: config.dataUrl || DEFAULT_DATA_URL }] }));
        indexPromise.then((index) => {
            state.index = index;
            return fetchJson(index.program_url).then(normalizeProgram);
        }).then((program) => {
            state.program = program;
            renderProgram();
            const requestedId = new URLSearchParams(window.location.search).get('model');
            return loadScenario(selectScenario(state.index, requestedId));
        }).catch(showLoadError);
        window.addEventListener('vllm-hust:langchange', () => { renderProgram(); if (state.data) { select.innerHTML = `<option value="all">${t('all')}</option>`; STATUS_ORDER.forEach((status) => { const option = document.createElement('option'); option.value = status; option.textContent = statusLabel(status); select.appendChild(option); }); select.value = state.status; render(); } });
    }

    function showLoadError(error) {
        console.error(error);
        $('validation-loading').hidden = true;
        $('validation-content').hidden = true;
        $('validation-error').hidden = false;
        $('validation-error-body').textContent = error.message || 'Unable to load validation artifact';
    }

    document.addEventListener('DOMContentLoaded', init);
})();
