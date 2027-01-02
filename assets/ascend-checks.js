(() => {
    'use strict';
    const panel = document.getElementById('ascend-checks');
    if (!panel) return;
    const path = 'data/ascend-pr-checks-v1.json';
    const registrationPath = 'data/ascend-op-registration-v1.json';
    const fragment = /^#(?:ascend-checks|device-\d+|op-registration-12316)$/;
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

    async function load() {
        const source = await fetch('./data/benchmark-source-manifest.json', { cache: 'no-cache' });
        if (!source.ok) throw Error('Missing manifest');
        const manifest = await source.json();
        if (manifest.repository !== 'vLLM-HUST/vllm-hust-benchmark' || manifest.status !== 'published-source' ||
            !/^[a-f0-9]{40}$/.test(manifest.commit)) throw Error('Unverified manifest');
        // The original comparisons remain useful if the supplementary publication is unavailable.
        const [{ data, hash }, extra] = await Promise.all([
            readVerified(manifest, path),
            readVerified(manifest, registrationPath).then(result => result.data).catch(() => null)
        ]);
        if (data.schema !== 'ascend-pr-checks/v1' || data.category !== 'supplementary' ||
            !/^reports\/ascend-pr-checks-\d{8}$/.test(data.report) || !/^\d{4}-\d{2}-\d{2}$/.test(data.date) ||
            !bilingual(data.environment) || data.checks.map(row => row.number).sort().join() !== '12316,15543,15544' ||
            data.checks.some(row => ![row.base, row.head].every(sha => /^[a-f0-9]{40}$/.test(sha)) ||
                row.base === row.head || ![row.title, row.method, row.before, row.after, row.scope].every(bilingual))) {
            throw Error('Incomplete comparison');
        }
        const prior = data.checks.find(row => row.number === 12316);
        const valid = extra?.schema === 'ascend-op-registration/v1' && extra.category === 'supplementary' &&
            extra.number === prior.number && extra.prior_sha256 === hash && extra.prior_head === prior.head &&
            /^[a-f0-9]{40}$/.test(extra.head) && extra.head !== prior.head &&
            /^reports\/ascend-op-registration-\d{8}$/.test(extra.report) && /^\d{4}-\d{2}-\d{2}$/.test(extra.date) &&
            /^[a-f0-9]{64}$/.test(extra.evidence_sha256) &&
            [extra.method, extra.finding, extra.scope].every(bilingual) &&
            Array.isArray(extra.cases) && extra.cases.length > 0 &&
            extra.cases.every(row => bilingual(row?.label) && bilingual(row?.result));
        return { data, commit: manifest.commit, registration: valid ? extra : null };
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

    function renderRegistration(card, zh, t) {
        const section = append(card, 'section');
        section.id = 'op-registration-12316';
        append(section, 'h4', zh ? '补充验证 · 未设置算子路径时的 EZ1009' : 'Follow-up · EZ1009 without an operator path');
        const { registration, commit } = publication;
        if (!registration) {
            append(section, 'p', zh ? '暂时无法核对补充验证的来源。' : 'Could not verify the follow-up source.');
            return;
        }
        append(section, 'p', registration.date + ' · ' + t(registration.method));
        append(section, 'p', t(registration.finding), 'registration-finding');
        const list = append(section, 'dl');
        for (const row of registration.cases) {
            const group = append(list, 'div');
            append(group, 'dt', t(row.label));
            append(group, 'dd', t(row.result));
        }
        append(section, 'p', t(registration.scope), 'registration-scope');
        append(section, 'a', zh ? '补充报告与复现方法' : 'Follow-up report and reproduction steps')
            .href = repository + '/tree/' + commit + '/' + registration.report;
        append(section, 'a', zh ? '补充数据' : 'Follow-up data').href = './' + registrationPath;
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
            if (row.number === 12316) renderRegistration(card, zh, t);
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
