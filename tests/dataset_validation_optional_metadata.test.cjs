'use strict';

const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const SCRIPT_PATH = path.join(__dirname, '..', 'assets', 'dataset-validation.js');
const SOURCE = fs.readFileSync(SCRIPT_PATH, 'utf8').replace(
    /\}\)\(\);\s*$/,
    'window.__datasetValidationTest = { applyCoverage, specialistLink, normalize, normalizeIndex, normalizeProgram, selectScenario, selectableScenarios, coverageSummary, detailMetadata, provenanceHtml, detailNote, candidateValuesHtml };\n})();'
);

function loadTestApi(locale = 'en') {
    const sandbox = {
        window: { vllmHustSite: { getCurrentLang: () => locale } },
        document: { addEventListener() {} },
        console,
        URL,
    };
    vm.createContext(sandbox);
    vm.runInContext(SOURCE, sandbox, { filename: 'dataset-validation.js' });
    return sandbox.window.__datasetValidationTest;
}

test('accepted artifacts may omit scenario and source metadata', () => {
    const api = loadTestApi();
    const data = api.normalize({
        contract_version: 'dataset-validation-v1',
        datasets: [{ id: 'sharegpt', label: 'ShareGPT' }],
        metrics: [{ id: 'tpot', label: 'TPOT' }],
        results: [{ dataset_id: 'sharegpt', metric_id: 'tpot', status: 'passed' }],
    });
    const cell = data.results.get('sharegpt:tpot');

    assert.deepStrictEqual(
        JSON.parse(JSON.stringify(api.detailMetadata(cell, data))),
        { model: 'Not provided', hardware: 'Not provided', provenance: 'Not provided' }
    );
});

test('cell metadata overrides optional scenario and source defaults', () => {
    const api = loadTestApi();
    const data = {
        scenario: { model: 'scenario-model', hardware: 'scenario-hardware' },
        source: { artifact_url: 'scenario-artifact' },
    };
    const cell = {
        model: 'cell-model',
        hardware: 'cell-hardware',
        provenance: { job_url: 'cell-job' },
    };

    assert.deepStrictEqual(
        JSON.parse(JSON.stringify(api.detailMetadata(cell, data))),
        { model: 'cell-model', hardware: 'cell-hardware', provenance: 'cell-job' }
    );
});

test('report provenance and bilingual cell notes remain visible', () => {
    const cell = {
        note: 'Candidate timeout was adjudicated as unresolved.',
        note_zh: '候选补丁超时按未解决计。',
        provenance: {
            report_url: 'https://github.com/example/report.json',
            artifact: 'https://github.com/example/archive.tar.gz',
        },
    };
    const english = loadTestApi('en');
    const chinese = loadTestApi('zh');
    assert.equal(english.detailMetadata(cell, {}).provenance, cell.provenance.report_url);
    assert.equal(english.detailNote(cell), cell.note);
    assert.equal(chinese.detailNote(cell), cell.note_zh);
    assert.match(chinese.provenanceHtml(cell.provenance.report_url), /查看报告/);
    assert.match(english.provenanceHtml(cell.provenance.report_url), /rel="noopener noreferrer"/);
    assert.doesNotMatch(english.provenanceHtml('javascript:alert(1)'), /href=/);
});

test('model index selects requested scenarios and falls back to the declared default', () => {
    const api = loadTestApi();
    const index = api.normalizeIndex({
        contract_version: 'dataset-validation-index-v1',
        program_url: './dataset_program_v1.json',
        default_scenario_id: 'qwen25',
        scenarios: [
            { id: 'qwen25', label: 'Qwen2.5-14B', data_url: './qwen25.json' },
            { id: 'qwen35', label: 'Qwen3.5-35B', data_url: './qwen35.json' },
        ],
    });

    assert.equal(api.selectScenario(index, 'qwen35').id, 'qwen35');
    assert.equal(api.selectScenario(index, 'unknown').id, 'qwen25');
});

test('selector hides planning scenarios unless a legacy URL selects one directly', () => {
    const api = loadTestApi();
    const index = api.normalizeIndex({
        contract_version: 'dataset-validation-index-v1',
        program_url: './dataset_program_v1.json',
        default_scenario_id: 'results',
        scenarios: [
            { id: 'results', label: 'Paired B0/B1', data_url: './results.json' },
            { id: 'planning', label: 'Coverage planning', data_url: './planning.json', selector_visible: false },
        ],
    });

    assert.deepEqual(Array.from(api.selectableScenarios(index, 'results'), (scenario) => scenario.id), ['results']);
    assert.deepEqual(Array.from(api.selectableScenarios(index, 'planning'), (scenario) => scenario.id), ['results', 'planning']);
});

test('coverage summary does not count measured B0-only cells as pending', () => {
    const api = loadTestApi();
    const summary = api.coverageSummary([
        { status: 'baseline_only', baseline_value: 10, value: null },
        { status: 'passed', baseline_value: 10, value: 12 },
        { status: 'not_tested', baseline_value: null, value: null },
        { status: 'not_applicable', baseline_value: null, value: null },
        { status: 'failed', baseline_value: 10, value: null },
    ]);

    assert.deepEqual(JSON.parse(JSON.stringify(summary)), {
        total: 5,
        baseline: 3,
        paired: 1,
        awaiting: 1,
        failed: 1,
        notApplicable: 1,
    });
});

test('model index rejects duplicate scenarios and missing defaults', () => {
    const api = loadTestApi();
    assert.throws(() => api.normalizeIndex({
        contract_version: 'dataset-validation-index-v1',
        program_url: './dataset_program_v1.json',
        default_scenario_id: 'missing',
        scenarios: [{ id: 'qwen25', data_url: './qwen25.json' }],
    }), /Invalid default/);
    assert.throws(() => api.normalizeIndex({
        contract_version: 'dataset-validation-index-v1',
        program_url: './dataset_program_v1.json',
        default_scenario_id: 'qwen25',
        scenarios: [{ id: 'qwen25', data_url: './one.json' }, { id: 'qwen25', data_url: './two.json' }],
    }), /Invalid or duplicate/);
});

test('dataset program accepts exactly the five primary datasets', () => {
    const api = loadTestApi();
    const program = api.normalizeProgram({
        contract_version: 'dataset-program-v1',
        test_plan: {
            test_plan_version: 'V5.5',
            contract_url: 'https://github.com/vLLM-HUST/vllm-hust-benchmark/blob/main/docs/ACCEPTANCE_V5_5.md',
            mandatory_model: 'Qwen/Qwen3.5-35B-A3B',
            formal_precision: 'BF16',
            baseline_roles: ['B0', 'B1'],
            evidence_boundary: 'Existing BF16 evidence is supplementary.',
            evidence_boundary_zh: '现有 BF16 证据仅作补充材料。',
            b0_receipt_gate: {
                owner: 'release-and-evaluation-engineering',
                owner_zh: '课题组（发布与评测工程）',
                producer: 'release-and-evaluation-engineering-process',
                required_materials: ['signed_release_manifest', 'b0_oci_repo_digest', 'b1_oci_repo_digest', 'complete_server_argv', 'complete_client_contract', 'effective_runtime_receipt', 'startup_receipt'],
                value_source: 'actual-release-artifacts-and-actual-runtime',
                prefill_actual_values: false,
                infer_actual_values: false,
            },
        },
        designation: {
            id: 'pujiang-specified-dataset-scope',
            scope_status: 'names-only',
        },
        primary_datasets: [
            'mmlu-pro',
            'hle-verified',
            'swe-bench-pro',
            'frontierscience',
            'terminal-bench-2.1',
        ].map((id) => ({ id, primary_metric_zh: '主指标', source_url: 'https://example.com', readiness: { status: 'asset-frozen' } })),
    });
    assert.equal(program.primary_datasets.length, 5);
    assert.equal(program.test_plan.test_plan_version, 'V5.5');
    assert.equal(program.test_plan.b0_receipt_gate.owner, 'release-and-evaluation-engineering');
    assert.throws(() => api.normalizeProgram({
        contract_version: 'dataset-program-v1',
        primary_datasets: [{ id: 'mmlu-pro' }],
    }), /Unsupported dataset program/);
    const wrongDesignation = structuredClone(program);
    wrongDesignation.designation.id = 'generic-primary-datasets';
    assert.throws(() => api.normalizeProgram(wrongDesignation), /project designation/);
});

test('candidate sets are validated and rendered without hiding non-selected MODs', () => {
    const api = loadTestApi();
    const artifact = {
        contract_version: 'dataset-validation-v1',
        datasets: [{ id: 'swe-c1', label: 'SWE C1' }],
        metrics: [{ id: 'output', label: 'Output', unit: 'token/s' }],
        results: [{
            dataset_id: 'swe-c1',
            metric_id: 'output',
            status: 'passed',
            value: 12,
            selected_candidate_id: 'second',
            candidate_values: [
                { candidate_id: 'first', label: 'First MOD', value: 11, delta_pct: 10, runtime_effectiveness: 'not-recorded', provenance: { repository: 'org/first', report_url: 'https://example.com/first' } },
                { candidate_id: 'second', label: 'Second MOD', value: 12, delta_pct: 20, runtime_effectiveness: 'exercised', provenance: { repository: 'org/second', report_url: 'https://example.com/second' } },
            ],
        }],
    };
    const normalized = api.normalize(artifact);
    const cell = normalized.results.get('swe-c1:output');
    const html = api.candidateValuesHtml(cell, artifact.metrics[0]);
    assert.match(html, /First MOD/);
    assert.match(html, /Second MOD/);
    assert.match(html, /validation-candidate--selected/);
    assert.match(html, /Not recorded/);
    assert.match(html, /Exercised/);

    artifact.results[0].selected_candidate_id = 'missing';
    assert.throws(() => api.normalize(artifact), /Selected candidate mismatch/);
});

test('review links only empty cells and keeps the archive and independent controls separate', () => {
    const api = loadTestApi('zh');
    const keys = ['a','b','c','d','e','f'];
    const data = {
        scenario:{id:'legacy',model:'test'},
        datasets:[{id:'sample'}],
        metrics:keys.map(id=>({id})),
        results:keys.map(metric_id=>({dataset_id:'sample',metric_id,status:'not_tested',value:null,baseline_value:null})),
    };
    const doc = {
        schema:'serving-coverage/v1',scenarios:{key:'legacy'},profiles:{key:{model:'test'}},
        metrics:keys,groups:[{model:'key',dataset:'sample',kind:'measured',values:[1,2,3,4,5,6]}],
    };
    const result = api.applyCoverage(data, doc);
    assert.equal(result.results.length, keys.length);
    assert.ok(result.results.every((r,i)=>r.status==='baseline_only' && r.value===null && r.baseline_value===i+1));
    assert.ok(data.results.every(r=>r.status==='not_tested' && r.baseline_value===null));
    assert.throws(()=>api.applyCoverage(result,doc),/replace/);
    assert.throws(()=>api.applyCoverage(data,{...doc,groups:[]}),/Incomplete/);
    assert.throws(()=>api.applyCoverage(data,{...doc,groups:[...doc.groups,...doc.groups]}),/Duplicate/);
    for (const [kind,status] of Object.entries({restricted:'restricted',missing:'not_tested',specialist:'not_applicable'})) {
        const groups=[{model:'key',dataset:'sample',kind}];
        const reviewed=api.applyCoverage(data,{...doc,groups});
        assert.ok(reviewed.results.every(r=>r.status===status && r.baseline_value===null && r.value===null));
        assert.ok(reviewed.results.every(r=>Boolean(api.specialistLink(r))===(kind==='specialist')));
        assert.throws(()=>api.applyCoverage(data,{...doc,groups:[{...groups[0],values:[0,0,0,0,0,0]}]}),/Unexpected value/);
    }
});

test('specialist links keep model and dataset scoped without supplying general scores', () => {
    const zh = loadTestApi('zh');
    const en = loadTestApi('en');
    const cell = {coverage:'specialist',coverageModel:'14b',dataset_id:'visionarena'};
    assert.match(zh.specialistLink(cell), /查看这组专项结果/);
    assert.match(en.specialistLink(cell), /resolution=specialist&amp;model=14b&amp;dataset=visionarena#coverage/);
    const unsafe = {...cell,dataset_id:'a"><img src=x>&id=3',coverageModel:'35b#p?'};
    const markup = en.specialistLink(unsafe);
    assert.ok(!markup.includes('<img') && !markup.includes('&id=3'));
    assert.match(markup, /35b%23p%3F&amp;dataset=a%22%3E%3Cimg%20src%3Dx%3E%26id%3D3/);
    assert.equal(en.specialistLink({...cell,coverage:'reused'}),'');
    assert.equal(en.specialistLink({...cell,coverageModel:null}),'');
});

test('named scenario shows matching restricted receipts and preserves blank values', () => {
    const api = loadTestApi('en');
    const keys = ['a','b','c','d','e','f'];
    const data = {scenario:{id:'named',model:'test'},datasets:[],metrics:keys.map(id=>({id})),results:[]};
    const row = {model:'35b',dataset:'controlled',kind:'restricted',profile:'named',date:'2027-01-01T00:00:00+00:00'};
    const doc = {schema:'serving-coverage/v1',reference:'named',profiles:{'35b':{model:'test'}},metrics:keys,
        groups:[row,{...row,dataset:'other',profile:'different'}]};
    const result = api.applyCoverage(data, doc);
    assert.equal(result.results.length,6);
    assert.equal(result.datasets.length,1);
    assert.ok(result.results.every(c=>c.dataset_id===row.dataset && c.status==='restricted' &&
        c.updated_at===row.date && c.value===null && c.baseline_value===null));
    assert.equal(data.results.length,0);
});
