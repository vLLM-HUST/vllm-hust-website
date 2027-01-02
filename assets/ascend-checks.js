(() => {
    'use strict';
    const panel = document.getElementById('ascend-checks');
    if (!panel) return;
    const path = 'data/ascend-pr-checks-v1.json';
    const registrationPath = 'data/ascend-op-registration-v1.json';
    const startupPath = 'data/ascend-op-startup-v1.json';
    const fragment = /^#(?:ascend-checks|device-\d+|op-(?:registration|startup)-12316)$/;
    const repository = 'https://github.com/vLLM-HUST/llm-workloads-and-benchmarks';
    let publication;

    const bilingual = value => ['en', 'zh'].every(lang => typeof value?.[lang] === 'string' && value[lang].trim());

    async function readVerified(manifest, filePath) {
        const entries = manifest.files.filter(file => file.website_path === filePath);
        if (entries.length !== 1 || entries[0].benchmark_path !== 'website-publication/' + filePath) {
            throw Error('Unverified source');
        }
        const response = await fetch('./' + filePath, { cache: 'no-cache' });
        if (!response.ok) throw Error('Missing publication');
        const raw = await response.arrayBuffer();
        const digest = await crypto.subtle.digest('SHA-256', raw);
        const hash = Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2, '0')).join('');
        if (raw.byteLength !== entries[0].bytes || hash !== entries[0].sha256) throw Error('Wrong revision');
        return { data: JSON.parse(new TextDecoder().decode(raw)), hash };
    }

    function validSupplement(item, kind, previous) {
        return item?.schema === 'ascend-op-' + kind + '/v1' && item.category === 'supplementary' &&
            item.number === 12316 && item.prior_sha256 === previous.hash && item.prior_head === previous.head &&
            /^[a-f0-9]{40}$/.test(item.head) &&
            new RegExp('^reports/ascend-op-' + kind + '-[0-9]{8}$').test(item.report) &&
            /^\d{4}-\d{2}-\d{2}$/.test(item.date) && /^[a-f0-9]{64}$/.test(item.evidence_sha256) &&
            [item.method, item.finding, item.scope].every(bilingual) &&
            Array.isArray(item.cases) && item.cases.length > 0 &&
            item.cases.every(row => bilingual(row?.label) && bilingual(row?.result));
    }

    async function load() {
        const source = await fetch('./data/benchmark-source-manifest.json', { cache: 'no-cache' });
        if (!source.ok) throw Error('Missing manifest');
        const manifest = await source.json();
        if (manifest.repository !== 'vLLM-HUST/vllm-hust-benchmark' || manifest.status !== 'published-source' ||
            !/^[a-f0-9]{40}$/.test(manifest.commit)) throw Error('Unverified manifest');
        // Verify each report against its predecessor. Retain earlier reports on a later failure.
        const [{ data, hash }, second, third] = await Promise.all([
            readVerified(manifest, path),
            readVerified(manifest, registrationPath).catch(() => null),
            readVerified(manifest, startupPath).catch(() => null)
        ]);
        if (data.schema !== 'ascend-pr-checks/v1' || data.category !== 'supplementary' ||
            !/^reports\/ascend-pr-checks-\d{8}$/.test(data.report) || !/^\d{4}-\d{2}-\d{2}$/.test(data.date) ||
            !bilingual(data.environment) || data.checks.map(row => row.number).sort().join() !== '12316,15543,15544' ||
            data.checks.some(row => ![row.base, row.head].every(sha => /^[a-f0-9]{40}$/.test(sha)) ||
                row.base === row.head || ![row.title, row.method, row.before, row.after, row.scope].every(bilingual))) {
            throw Error('Incomplete comparison');
        }
        const prior = data.checks.find(row => row.number === 12316);
        const registration = validSupplement(second?.data, 'registration', { hash, head: prior.head }) &&
            second.data.head !== prior.head ? second.data : null;
        const startup = registration && validSupplement(third?.data, 'startup', {
            hash: second.hash, head: registration.head
        }) && validComparisons(third.data.comparisons) ? third.data : null;
        return { data, commit: manifest.commit, registration, startup };
    }

    function append(parent, tag, text = '', cls = '') {
        const el = document.createElement(tag);
        if (cls) el.className = cls;
        el.textContent = text;
        parent.append(el);
        return el;
    }

    function reveal() {
        if (!fragment.test(location.hash)) return;
        const target = document.getElementById(location.hash.slice(1)) || panel;
        target.scrollIntoView({ block: 'start' });
    }

    const metrics = {
        ready: ['启动至首次算子完成', 'Launch through first call'],
        extension: ['导入扩展', 'Extension import'],
        first: ['首次调用与同步', 'First call and synchronization'],
        extension_plus_first: ['导入扩展和首次调用之和', 'Import plus first call'],
        repeat_mean: ['后续逐次同步的单次均值', 'Later synchronized calls']
    };
    let selectedMetric = 'ready';

    function validComparisons(rows) {
        return Array.isArray(rows) && rows.length === 4 && rows.every(row =>
            bilingual(row?.label) && Object.keys(metrics).every(key => {
                const values = row.values?.[key];
                return Array.isArray(values) && values.length === 3 &&
                    values.every(Number.isFinite) && values[1] <= values[2];
            })
        );
    }

    function renderComparisons(section, rows, zh, t) {
        const box = append(section, 'div', '', 'startup-comparisons');
        const label = append(box, 'label', zh ? '查看计时项' : 'Timing metric');
        const select = append(label, 'select');
        for (const [value, names] of Object.entries(metrics)) {
            append(select, 'option', names[zh ? 0 : 1]).value = value;
        }
        select.value = selectedMetric;
        const table = append(box, 'table');
        const caption = append(table, 'caption');
        caption.setAttribute('aria-live', 'polite');
        const head = append(append(table, 'thead'), 'tr');
        const headings = zh ? ['比较', '配对中位差', '95% 置信区间'] : ['Comparison', 'Paired median', '95% interval'];
        for (const title of headings) append(head, 'th', title).scope = 'col';
        const body = append(table, 'tbody');
        function update() {
            selectedMetric = select.value;
            const micros = selectedMetric === 'repeat_mean';
            const unit = micros ? 'µs' : 'ms';
            caption.textContent = metrics[selectedMetric][zh ? 0 : 1] + ' (' + unit + ')' +
                (zh ? ' · 正值表示减号左侧耗时更长。' : ' · Positive means the left side took longer.');
            const format = value => {
                const n = micros ? value * 1000 : value;
                const sign = n > 0 ? '+' : n < 0 ? '−' : '';
                return sign + Math.abs(n).toLocaleString(zh ? 'zh-CN' : 'en', {
                    maximumSignificantDigits: 4, useGrouping: false
                });
            };
            body.replaceChildren();
            for (const row of rows) {
                const [change, lower, upper] = row.values[selectedMetric].map(format);
                const group = append(body, 'tr');
                append(group, 'th', t(row.label)).scope = 'row';
                append(group, 'td', change);
                append(group, 'td', '[' + lower + ', ' + upper + ']');
            }
        }
        select.addEventListener('change', update);
        update();
    }

    function renderSupplement(card, zh, t, kind, filePath, title) {
        const section = append(card, 'section', '', 'ascend-supplement');
        section.id = 'op-' + kind + '-12316';
        append(section, 'h4', title);
        const item = publication[kind];
        if (!item) {
            append(section, 'p', zh ? '暂时无法核对补充验证的来源。' : 'Could not verify the follow-up source.');
            return;
        }
        append(section, 'p', item.date + ' · ' + t(item.method));
        append(section, 'p', t(item.finding), kind + '-finding');
        if (kind === 'startup') {
            append(section, 'p', zh
                ? '历史实验。下表中的去重库会跳过整次重复登记。厂商的 simplifiedKeyMode 不同时，这可能改变最后生效的模式。'
                : 'Historical experiment. The deduplicated build below skipped repeated registration. This can change the final mode if vendors specify different simplifiedKeyMode values.',
                'startup-context');
            append(section, 'a', zh ? '查看 CANN 修订方案' : 'See the revised CANN approach').href = '#followup-cann-opbase';
            renderComparisons(section, item.comparisons, zh, t);
        }
        const list = append(section, 'dl');
        for (const row of item.cases) {
            const group = append(list, 'div');
            append(group, 'dt', t(row.label));
            append(group, 'dd', t(row.result));
        }
        append(section, 'p', t(item.scope), kind + '-scope');
        append(section, 'a', zh ? '补充报告与复现方法' : 'Follow-up report and reproduction steps')
            .href = repository + '/tree/' + publication.commit + '/' + item.report;
        append(section, 'a', zh ? '补充数据' : 'Follow-up data').href = './' + filePath;
        append(section, 'a', zh ? '补充验证链接' : 'Follow-up permalink').href = '#' + section.id;
    }

    function render() {
        const zh = window.vllmHustSite?.getCurrentLang?.() === 'zh';
        const t = value => value[zh ? 'zh' : 'en'];
        panel.replaceChildren();
        append(panel, 'h2', zh ? '昇腾实机验证' : 'On-device checks on Ascend').id = 'ascend-checks-title';
        if (!publication) {
            append(panel, 'p', zh ? '暂时无法核对实测来源。请稍后重试。' : 'Could not verify the source. Please retry later.');
            return;
        }
        const { data, commit } = publication;
        append(panel, 'p', data.date + ' · ' + t(data.environment));
        append(panel, 'p', zh ? '以下补充实验与上游 CI 分开记录，原有 B0/B1 正式成绩不变。'
            : 'These supplementary checks are separate from upstream CI. Official B0/B1 scores are unchanged.', 'device-scope');
        append(panel, 'a', (zh ? '实测报告与复现方法' : 'Report and reproduction steps') + ' · ' + commit.slice(0, 8))
            .href = repository + '/tree/' + commit + '/' + data.report;
        append(panel, 'a', zh ? '对照数据' : 'Comparison data').href = './' + path;
        append(panel, 'a', zh ? '来源与 SHA256' : 'Source and SHA256').href = './data/benchmark-source-manifest.json';
        for (const row of data.checks) {
            const card = append(panel, 'article');
            card.id = 'device-' + row.number;
            append(card, 'h3', '#' + row.number + ' · ' + t(row.title));
            if (row.number === 12316) {
                const first = (zh ? '首轮实测' : 'Initial test') + ' · ' + row.head.slice(0, 8);
                append(card, 'strong', first, 'initial-ascend-check');
            }
            append(card, 'p', t(row.method));
            const pair = append(card, 'div', '', 'device-pair');
            for (const [label, sha, result] of [
                [zh ? '修复前' : 'Before', row.base, row.before],
                [zh ? '修复后' : 'After', row.head, row.after]
            ]) {
                const arm = append(pair, 'p');
                append(arm, 'strong', label + ' · ' + sha.slice(0, 8)).title = sha;
                arm.append(t(result));
            }
            append(card, 'p', t(row.scope), 'device-scope');
            append(card, 'a', zh ? '查看 PR 正文' : 'Read the PR').href = 'https://github.com/vllm-project/vllm-ascend/pull/' + row.number;
            append(card, 'a', zh ? '回看评审和 CI' : 'Review and CI').href = '#followup-' + row.number;
            append(card, 'a', zh ? '本条链接' : 'Permalink').href = '#' + card.id;
            if (row.number === 12316) {
                renderSupplement(card, zh, t, 'registration', registrationPath,
                    zh ? '第二轮 · 未设置算子路径时的 EZ1009' : 'Second check · EZ1009 without an operator path');
                renderSupplement(card, zh, t, 'startup', startupPath,
                    zh ? '第三轮 · 启动开销与默认厂商索引' : 'Third check · Startup cost and the default vendor index');
            }
        }
    }

    document.addEventListener('DOMContentLoaded', () => {
        let started = false;
        let observer;
        async function showChecks() {
            if (started) return;
            started = true;
            observer?.disconnect();
            try {
                publication = await load();
            } catch {
                publication = null;
            }
            render();
            panel.setAttribute('aria-busy', 'false');
            reveal();
            window.addEventListener('vllm-hust:langchange', () => {
                render();
                reveal();
            });
        }

        function onFragment() {
            if (!fragment.test(location.hash)) return;
            if (!started) showChecks();
            else if (panel.getAttribute('aria-busy') === 'false') reveal();
        }

        // Keep the rest of the achievements page usable without data requests.
        window.addEventListener('hashchange', onFragment);
        onFragment();
        if (!started && 'IntersectionObserver' in window) {
            observer = new IntersectionObserver(entries => {
                if (entries.some(entry => entry.isIntersecting)) showChecks();
            });
            observer.observe(panel);
        } else if (!started) {
            showChecks();
        }
    });
})();
