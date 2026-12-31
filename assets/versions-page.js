(function () {
    'use strict';
    let currentMeta = null;
    let failed = false;
    let published = null;
    const COPY = {
        en: {
            policy: 'The cards show dated main branch snapshots. Check the deployment guide for supported combinations.',
            published: 'Benchmark data on this site',
            manifest: 'File checksums',
            noSource: 'Published benchmark revision unavailable.',
            emptyCore: 'No core repositories recorded.', emptyInfra: 'No integration repositories recorded.',
            error: 'Version data could not be loaded. Use the source runbook above; do not infer a supported version.',
            commit: 'Exact commit', sourceDate: 'Source updated',
        },
        zh: {
            policy: '下方各仓库卡片记录核验时的 main 快照。生产兼容组合请查阅部署指南。',
            published: '本站评测数据来源',
            manifest: '文件校验清单',
            noSource: '暂时无法核对本站评测数据的发布版本。',
            emptyCore: '暂无核心仓库记录。', emptyInfra: '暂无集成仓库记录。',
            error: '版本数据加载失败。请查阅上方来源部署文档，不要据此推断支持的版本。',
            commit: '精确提交', sourceDate: '源码更新',
        },
    };
    function currentLanguage() {
        return window.vllmHustSite?.getCurrentLang?.() === 'zh' ? 'zh' : 'en';
    }
    function escapeHtml(value) {
        return String(value ?? '').replace(/[&<>"']/g, (char) => ({
            '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
        })[char]);
    }
    function sourceLink(url, label) {
        try {
            const parsed = new URL(url);
            if (parsed.protocol !== 'https:' || !['github.com', 'pypi.org'].includes(parsed.hostname)
                || parsed.username || parsed.password) return '';
            return `<a href="${escapeHtml(parsed.href)}" target="_blank" rel="noopener noreferrer">${escapeHtml(label)}</a>`;
        } catch { return ''; }
    }
    function packageCard(pkg, text) {
        return `<article class="package-item">
            <h3 class="package-name">${escapeHtml(pkg.name)}</h3>
            <div class="package-version">${escapeHtml(pkg.version)}</div>
            <div class="package-meta">${text.sourceDate}: ${escapeHtml(pkg.source_updated_at || '—')}</div>
            <div class="package-links">${sourceLink(pkg.repo, 'GitHub')}${sourceLink(pkg.source_commit_url, text.commit)}</div>
        </article>`;
    }
    function renderSource() {
        const node = document.getElementById('versions-source');
        if (published === null) return;
        const text = COPY[currentLanguage()];
        if (!published) {
            node.textContent = text.noSource;
            return;
        }
        node.innerHTML = sourceLink(
            'https://github.com/vLLM-HUST/llm-workloads-and-benchmarks/tree/' + published + '/website-publication',
            text.published + ' · ' + published.slice(0, 8),
        ) + '<a href="./data/benchmark-source-manifest.json">' + text.manifest + '</a>';
    }
    async function loadSource() {
        try {
            const response = await fetch('./data/benchmark-source-manifest.json', { cache: 'no-cache' });
            if (!response.ok) throw new Error('Missing manifest');
            const data = await response.json();
            if (data.status !== 'published-source' || !/^[a-f0-9]{40}$/.test(data.commit)
                || !['vLLM-HUST/vllm-hust-benchmark', 'vLLM-HUST/llm-workloads-and-benchmarks'].includes(data.repository)
                || !Array.isArray(data.files) || !data.files.some((file) => file.website_path === 'data/version_meta.json')) {
                throw new Error('Unpublished benchmark metadata');
            }
            published = data.commit;
        } catch {
            published = '';
        }
        renderSource();
    }
    function render() {
        renderSource();
        const lang = currentLanguage();
        const text = COPY[lang];
        for (const [group, id, empty] of [['core', 'core', text.emptyCore], ['infrastructure', 'infra', text.emptyInfra]]) {
            const items = (currentMeta?.packages || []).filter((pkg) => pkg.group === group);
            document.getElementById(`${id}-packages`).innerHTML = items.map((pkg) => packageCard(pkg, text)).join('');
            const loading = document.getElementById(`${id}-loading`);
            loading.hidden = items.length > 0;
            if (failed || currentMeta) loading.textContent = failed ? text.error : empty;
        }
        if (!currentMeta) return;
        document.getElementById('versions-policy').textContent = text.policy;
        window.vllmHustSnapshot.render(document.getElementById('versions-verified'), currentMeta.updated_at, lang);
    }
    document.addEventListener('DOMContentLoaded', loadSource);
    document.addEventListener('DOMContentLoaded', async () => {
        try {
            const response = await fetch('./data/version_meta.json', { cache: 'no-cache' });
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            const meta = await response.json();
            if (!meta || !Array.isArray(meta.packages)) throw new Error('Invalid package metadata');
            currentMeta = meta;
        } catch (error) {
            failed = true;
            console.warn('[versions-page] failed:', error.message);
        }
        render();
    });
    window.addEventListener('vllm-hust:langchange', render);
})();
