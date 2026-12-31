(function () {
    const I18N = {
        en: {
            navHome: 'Home',
            navArchive: 'Archive',
            navDatasetGuide: '1. Designated datasets',
            navComparison: '2. B0/B1 results',
            navReproduce: 'Public evidence',
            navLeaderboard: 'Benchmarks',
            navPerformanceCurves: 'Performance tests',
            navFixedTarget: 'Fixed-target registry',
            navDatasetValidation: 'Dataset evaluation',
            navDatasetMatrixV1: 'Dataset matrix v1',
            navCapabilityCoverage: 'Capability coverage',
            navAchievements: 'Papers & achievements',
            navServingPlan: '3. Capacity & cost',
            navContributors: 'Contributors',
            navMembers: 'Organization members',
            navCourses: 'Courses',
            navProducts: 'Products',
            navEngine: 'Engine',
            navRequestThrottling: 'Request Throttling Controller',
            navControlPlane: 'Control Plane',
            navContinuum: 'Agent Workspace',
            navPlugins: 'MOD catalog',
            navBonus: 'Additional task MODs',
            navPerformance: 'Performance data',
            navCommunity: 'Community',
            navResources: 'Resources',
            navComputeResources: '910B2 compute clusters',
            navVersions: 'Versions',
            navGithub: 'GitHub',
            navMenu: 'Open navigation',
            navMenuClose: 'Close navigation',
            footerNavigation: 'Footer navigation',
            brandSubtitle: 'Domestic-compute inference engine',
            langToggle: 'ZH',
            langToggleLabel: '切换为中文',
        },
        zh: {
            navHome: '首页',
            navArchive: '历史归档',
            navDatasetGuide: '1. 指定数据集测试',
            navComparison: '2. B0/B1 大纲对比',
            navReproduce: '公开复核资料',
            navLeaderboard: '评测',
            navPerformanceCurves: '性能测试',
            navFixedTarget: '固定目标注册表',
            navDatasetValidation: '数据集评测',
            navDatasetMatrixV1: '数据集矩阵 v1',
            navCapabilityCoverage: '能力覆盖表',
            navAchievements: '论文与成果',
            navServingPlan: '3. 产能与成本',
            navContributors: '贡献者',
            navMembers: '组织成员',
            navCourses: '课程',
            navProducts: '产品',
            navEngine: '引擎',
            navRequestThrottling: '请求限流组件',
            navControlPlane: '控制面',
            navContinuum: '智能体工作环境',
            navPlugins: 'MOD 目录',
            navBonus: '扩展任务 MOD',
            navPerformance: '性能数据',
            navCommunity: '社区',
            navResources: '资源',
            navComputeResources: '910B2 算力集群',
            navVersions: '版本',
            navGithub: 'GitHub',
            navMenu: '打开导航',
            navMenuClose: '关闭导航',
            footerNavigation: '页脚导航',
            brandSubtitle: '面向国产算力的推理引擎',
            langToggle: 'EN',
            langToggleLabel: 'Switch to English',
        },
    };

    // Public-link audit, 2026-11-01. Keep catalog entries and measurements visible.
    const RESTRICTED_REPOSITORIES = new Set([
        'demo-repository', 'fcs-domestic-chip-llm-recsys', 'llm-serving-workloads',
        'quality-bounded-inference-plugin', 'request-throttling-controller',
        'vllm-ascend-quantized-kv-cache-hust', 'vllm-hust-clm-lifecycle',
        'vllm-hust-dla', 'vllm-hust-maintenance', 'vllm-hust-opfuse', 'vllm-hust-internlumina-u2',
    ]);

    // Keep direct links usable for signed-in readers. Some historic links are
    // aliases, so check the linked path before GitHub redirects it.
    const SIGN_IN_REQUIRED = new Set([
        'ride-lab/sage',
        'intellistream/cccf-domestic-inference-engine-survey',
        'vllm-hust/extension-manager',
        'vllm-hust/pegaflow-hust',
        'vllm-hust/vllm-ascend-mapped-kv-offload-hust',
        'vllm-hust/vllm-hust-bidkv',
        'vllm-hust/vllm-hust-colonels-moe',
        'vllm-hust/vllm-hust-engine',
        'vllm-hust/vllm-hust-kv-materialization-arrival-control',
        'vllm-hust/vllm-hust-kv-transfer-observability',
        'vllm-hust/vllm-hust-opset',
        'vllm-hust/vllm-hust-prefill-microflow',
        'vllm-hust/vllm-hust-request-lifecycle-profiler',
        'vllm-hust/vllm-hust-scheduler-policy-lab',
    ]);

    // Only rewrite exact, byte-verified profiles in the rendered UI. Source
    // manifests and exported receipts keep their original repository URLs.
    const engineBlob = 'https://github.com/vLLM-HUST/vllm-hust-engine/blob/';
    const frozen = engineBlob + 'bd5448c9f266cc0301c3d4cef2a10b9ab98f7205/'; // pragma: allowlist secret - public commit
    const earlier = engineBlob + '29ed9a834eef377d52ec710fbedbcafb7e19c3c6/'; // pragma: allowlist secret - public commit
    const publicKit = 'https://github.com/DeepLinkNext/DLEngine/blob/1771470e02709804c4f61d710ffe2e82a13c185b/benchmark/one-click-kit/'; // pragma: allowlist secret - public commit
    const publicFiles = new Map();
    for (const path of ['engines/b0-vllm-v018.json', 'mods/active-stack-r8.json', 'engines/b1-r8-overlay.json']) {
        publicFiles.set(frozen + path, publicKit + path);
    }
    for (const path of ['engines/b1-r4.json', 'engines/b1-r6-overlay.json']) {
        publicFiles.set(earlier + path, publicKit + path);
    }
    const r9Evidence = 'r9-qwen-completed-evidence-projection-20261121-v1.tar.gz';
    publicFiles.set('https://github.com/vLLM-HUST/vllm-hust-engine/releases/download/full-answer-b1-20261119-r9/' + r9Evidence,
        './data/r9-qwen-run29-20261121/' + r9Evidence);
    publicFiles.set('https://github.com/vLLM-HUST/vllm-hust-engine/releases/download/performance-exploration-20261115-r1/r8-context-tenant-publication-v1.json',
        './data/r8-context-tenant-20261119/summary-public-v1.json');
    publicFiles.set('https://github.com/vLLM-HUST/vllm-hust-engine/releases/download/full-answer-b1-20261124-r10/qwen35b-paired-full-acceptance-20261125.json',
        'https://github.com/vLLM-HUST/llm-workloads-and-benchmarks/blob/409761e8cafb1a2519b08b795272f778b11da597/reports/r10-35b-paired-full-20261125/summary.json'); // pragma: allowlist secret - public commit
    const tools = 'https://github.com/DeepLinkNext/DLEngine/releases/download/r8-runtime-dependencies-20261119-v1/tools-r4.tar.gz';
    const archivedFiles = new Map([[frozen + 'engines/b1-r8.json', 'engines/b1-r8.json']]);

    function updatePublicFile(link, zh) {
        const file = archivedFiles.get(link.href);
        if (file) {
            link.href = tools;
            link.dataset.archiveMember = file;
        } else if (publicFiles.has(link.href)) {
            link.href = publicFiles.get(link.href);
        }
        if (!link.dataset.archiveMember) return;
        let note = link.querySelector('.archive-member');
        if (link.href !== tools) {
            delete link.dataset.archiveMember;
            note?.remove();
            return;
        }
        if (!note) {
            note = document.createElement('span');
            note.className = 'archive-member';
            link.append(note);
        }
        const path = 'vllm-hust-engine/' + link.dataset.archiveMember;
        const text = (zh ? ' · 下载工具包，解压后查看 ' : ' · Download tools and extract ') + path;
        if (note.textContent !== text) note.textContent = text;
    }

    function updateCommandAccess(zh) {
        const text = zh
            ? '此命令需要仓库权限。请先在终端配置 GitHub 访问凭据，网页登录不会自动授权命令行。'
            : 'Repository access required. Authenticate the command line separately from your GitHub browser session.';
        document.querySelectorAll('pre').forEach((pre) => {
            const matches = pre.textContent.matchAll(/github\.com[/:]([\w.-]+)\/([\w.-]+)/gi);
            const restricted = Array.from(matches).some(([, owner, name]) => {
                const repo = name.toLowerCase().replace(/\.git$/, '');
                const slug = owner.toLowerCase() + '/' + repo;
                return SIGN_IN_REQUIRED.has(slug) || slug === 'vllm-hust/llm-serving-cost-pricing-model'
                    || (owner.toLowerCase() === 'vllm-hust' && RESTRICTED_REPOSITORIES.has(repo));
            });
            let note = pre.previousElementSibling;
            if (!note?.classList.contains('command-access-note')) note = null;
            if (!restricted) {
                note?.remove();
                return;
            }
            if (!note) {
                note = document.createElement('span');
                note.className = 'command-access-note';
                pre.before(note);
            }
            if (note.textContent !== text) note.textContent = text;
        });
    }

    // The public catalog stores only the digest of each already-linked URL.
    // Never pass a repository path or signed URL in a public query string.
    const publicNotes = new WeakMap();
    function updateEvidenceLink(link, restricted, zh) {
        const old = publicNotes.get(link);
        const url = link.href.split('#')[0];
        if (old && (!restricted || old.url !== url || (old.note && old.note.previousElementSibling !== link))) {
            old.note?.remove();
            publicNotes.delete(link);
        }
        if (!restricted || !window.crypto?.subtle) return;
        const label = zh ? '公开复核资料' : 'Public evidence';
        const cached = publicNotes.get(link);
        if (cached) {
            cached.label = label;
            if (cached.note && cached.note.textContent !== label) cached.note.textContent = label;
            return;
        }
        const state = { url, label };
        publicNotes.set(link, state);
        crypto.subtle.digest('SHA-256', new TextEncoder().encode(url)).then(bytes => {
            if (publicNotes.get(link) !== state || !link.isConnected || link.href.split('#')[0] !== url) {
                if (publicNotes.get(link) === state) publicNotes.delete(link);
                return;
            }
            const key = Array.from(new Uint8Array(bytes), b => b.toString(16).padStart(2, '0')).join('');
            const note = document.createElement('a');
            note.className = 'public-evidence-link';
            note.href = './reproduce.html?ref=' + key;
            note.textContent = state.label;
            state.note = note;
            link.after(note);
        });
    }

    function updateRepositoryAccess() {
        document.querySelectorAll('.public-evidence-link').forEach(note => {
            if (publicNotes.get(note.previousElementSibling)?.note !== note) note.remove();
        });
        const zh = getCurrentLang() === 'zh';
        const label = zh ? '需仓库权限' : 'Repository access required';
        const repository = zh ? '需登录 GitHub 并获仓库授权' : 'GitHub sign-in and repository access required';
        const login = zh ? '需登录 GitHub' : 'GitHub sign-in required';
        const cluster = zh ? '需 Coder 账号及集群权限' : 'Coder account and cluster access required';
        document.querySelectorAll('a[href], a[data-sign-in-note]').forEach((link) => {
            updatePublicFile(link, zh);
            const target = new URL(link.href, location.href);
            const parts = target.pathname.split('/').filter(Boolean);
            let hint = '';
            if (target.hostname === 'github.com') {
                let repo = parts.slice(0, 2).join('/').toLowerCase().replace(/\.git$/, '');
                if (repo === 'vllm-hust/cccf-domestic-inference-engine-survey') {
                    target.pathname = target.pathname.replace(/^\/vllm-hust\//i, '/intellistream/');
                    repo = 'intellistream/cccf-domestic-inference-engine-survey';
                    if (link.href !== target.href) link.href = target.href;
                }
                if (repo === 'vllm-hust/vllm-hust-benchmark' && parts[2] === 'issues') {
                    target.pathname = target.pathname.replace('/vllm-hust-benchmark/', '/llm-workloads-and-benchmarks/');
                    if (link.href !== target.href) link.href = target.href;
                }
                if (SIGN_IN_REQUIRED.has(repo)) hint = repository;
                else if (parts[2] === 'issues' && parts[3] === 'new') hint = login;
            } else if (['coder-9443.sage.org.ai', 'coder-9450.sage.org.ai'].includes(target.hostname)) {
                hint = cluster;
            }
            updateEvidenceLink(link, hint === repository, zh);
            if (hint) {
                if (!link.dataset.signInNote && link.title) link.dataset.originalTitle = link.title;
                if (link.dataset.signInNote !== hint) link.dataset.signInNote = hint;
                if (link.title !== hint) link.title = hint;
                // CSS-generated text alone is masked by explicit accessible names.
                link.setAttribute('aria-description', hint);
            } else if (link.dataset.signInNote) {
                if (link.title === link.dataset.signInNote) {
                    if (link.dataset.originalTitle) link.title = link.dataset.originalTitle;
                    else link.removeAttribute('title');
                }
                if (link.getAttribute('aria-description') === link.dataset.signInNote) link.removeAttribute('aria-description');
                delete link.dataset.originalTitle;
                delete link.dataset.signInNote;
            }
            if (target.hostname !== 'github.com' || parts[0]?.toLowerCase() !== 'vllm-hust'
                || !RESTRICTED_REPOSITORIES.has(parts[1]?.toLowerCase())) return;
            link.dataset.repositoryUrl = link.getAttribute('href');
            link.removeAttribute('href');
            link.removeAttribute('target');
            link.setAttribute('aria-disabled', 'true');
            link.dataset.repositoryAccess = 'required';
        });
        document.querySelectorAll('[data-repository-access="required"]').forEach((link) => {
            let note = link.querySelector('.repository-access-note');
            if (!note) {
                note = document.createElement('span');
                note.className = 'repository-access-note';
                link.append(note);
            }
            const text = ' · ' + label;
            if (note.textContent !== text) note.textContent = text;
            if (link.title !== label) link.title = label;
            link.setAttribute('aria-description', repository);
        });
        updateCommandAccess(zh);
    }

    function initRepositoryAccess() {
        updateRepositoryAccess();
        const observer = new MutationObserver(updateRepositoryAccess);
        observer.observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ['href'] });
    }

    const PAGE_COPY = {
        'reproduce.html': {
            en: { title: 'Public evidence · vLLM-HUST', 'footer-copy': 'Public measurement records and offline checks.' },
            zh: { title: '公开复核资料 · vLLM-HUST', 'footer-copy': '脱敏测量记录与离线复算工具。' },
        },
        'betterscale.html': {
            en: { title: 'BetterScale · vLLM-HUST', 'footer-copy': 'BetterScale · Measurements: September 2026.' },
            zh: { title: 'BetterScale · vLLM-HUST', 'footer-copy': 'BetterScale · 测量时间：2026 年 9 月。' },
        },
        'traceloom.html': {
            en: { title: 'TraceLoom · vLLM-HUST', 'footer-copy': 'TraceLoom · September 2026.' },
            zh: { title: 'TraceLoom · vLLM-HUST', 'footer-copy': 'TraceLoom · 2026 年 9 月。' },
        },
        'index.html': {
            en: { title: 'vLLM-HUST | Inference Engine for Domestic Compute', 'footer-copy': 'Inference for domestic compute.' },
            zh: { title: 'vLLM-HUST | 面向国产算力的推理引擎', 'footer-copy': '面向国产算力的推理服务。' },
        },
        'report-history.html': {
            en: { title: 'Report archive · vLLM-HUST', 'footer-copy': 'Historical reports and original evidence.' },
            zh: { title: '历史报告 · vLLM-HUST', 'footer-copy': '历史报告与原始证据。' },
        },
        'b0-b1-legacy.html': {
            en: { title: 'Historical B0/B1 material · vLLM-HUST', 'footer-copy': 'Historical reports and original evidence.' },
            zh: { title: '历史 B0/B1 资料 · vLLM-HUST', 'footer-copy': '历史报告与原始证据。' },
        },
        'b0-b1.html': {
            en: { title: 'B0/B1 results · vLLM-HUST', 'footer-copy': 'Tests, results and cost.' },
            zh: { title: 'B0/B1 大纲对比 · vLLM-HUST', 'footer-copy': '测试、结果与成本。' },
        },
        'dataset-introductions.html': {
            en: { title: 'Designated dataset tests · vLLM-HUST', 'footer-copy': 'Dataset sources, test instructions and evaluation tools.' },
            zh: { title: '指定数据集测试 · vLLM-HUST', 'footer-copy': '数据集来源、测试说明与评测工具。' },
        },
        'bonus.html': {
            en: {
                title: 'Additional task MODs · vLLM-HUST', 'bonus-title': 'Additional task MODs',
                'bonus-lead': 'These MODs support tasks beyond the national research project’s inference requirements.',
            },
            zh: {
                title: '扩展任务 MOD · vLLM-HUST', 'bonus-title': '扩展任务 MOD',
                'bonus-lead': '仅收录国重大项目指南之外的任务专用 MOD。',
            },
        },
        'serving-plan.html': {
            en: { 'footer-copy': 'Capacity & cost · Inputs stay in your browser.' },
            zh: { 'footer-copy': '产能与成本 · 输入仅在当前浏览器内计算。' },
        },
    };

    function detectDefaultLang() {
        try {
            const stored = localStorage.getItem('vllm-hust_lang');
            if (stored === 'zh' || stored === 'en') return stored;
        } catch {
            // Blocked site storage still allows a browser-language default.
        }
        const nav = (navigator.language || 'en').toLowerCase();
        return nav.startsWith('zh') ? 'zh' : 'en';
    }

    function getCurrentLang() {
        return (window['vllm-hustCurrentLang'] || document.documentElement.lang || 'en').startsWith('zh') ? 'zh' : 'en';
    }

    function setText(id, text) {
        const node = document.getElementById(id);
        if (node && typeof text === 'string') {
            if (node instanceof HTMLInputElement || node instanceof HTMLTextAreaElement) {
                node.placeholder = text;
            } else {
                node.textContent = text;
            }
        }
    }

    function applyPageI18n(lang) {
        const pageDict = window.vllmHustPageDict || {};
        const filename = window.location.pathname.split('/').pop() || 'index.html';
        const dict = { ...(PAGE_COPY[filename]?.[lang] || {}), ...(pageDict[lang] || pageDict.en || {}) };
        Object.entries(dict).forEach(([key, value]) => {
            if (key === 'title') {
                document.title = value;
                return;
            }
            setText(key, value);
        });
    }

    function setLang(lang) {
        const common = I18N[lang] || I18N.en;
        const pageDict = window.vllmHustPageDict || {};
        const mergedI18n = {
            en: { ...I18N.en, ...(pageDict.en || {}) },
            zh: { ...I18N.zh, ...(pageDict.zh || {}) },
        };
        document.documentElement.lang = lang;
        window['vllm-hustCurrentLang'] = lang;
        window['vllm-hustPageI18n'] = mergedI18n;
        try {
            localStorage.setItem('vllm-hust_lang', lang);
        } catch {
            // A quota or privacy restriction must not interrupt the current switch.
        }

        setText('nav-home', common.navHome);
        setText('nav-archive', common.navArchive);
        setText('nav-leaderboard', common.navLeaderboard);
        setText('nav-achievements', common.navAchievements);
        setText('nav-contributors', common.navContributors);
        setText('nav-members', common.navMembers);
        setText('nav-courses', common.navCourses);
        setText('nav-products', common.navProducts);
        setText('nav-engine', common.navEngine);
        setText('nav-plugins', common.navPlugins);
        setText('nav-performance', common.navPerformance);
        setText('nav-community', common.navCommunity);
        setText('nav-resources', common.navResources);
        setText('nav-versions', common.navVersions);
        document.querySelectorAll('[data-i18n-common]').forEach((node) => {
            const key = node.dataset.i18nCommon;
            if (key && typeof common[key] === 'string') node.textContent = common[key];
        });
        setText('langToggleText', common.langToggle);
        const languageButton = document.getElementById('langToggle');
        if (languageButton) {
            languageButton.setAttribute('aria-label', common.langToggleLabel);
            languageButton.setAttribute('title', common.langToggleLabel);
        }
        const menuButton = document.getElementById('navToggle');
        if (menuButton) {
            const isOpen = menuButton.getAttribute('aria-expanded') === 'true';
            menuButton.setAttribute('aria-label', isOpen ? common.navMenuClose : common.navMenu);
        }
        document.querySelectorAll('.brand-copy small').forEach((node) => {
            node.textContent = common.brandSubtitle;
        });
        applyPageI18n(lang);
        updateRepositoryAccess();
        document.querySelector('.site-directory-links')?.setAttribute('aria-label', common.footerNavigation);
        window.dispatchEvent(new CustomEvent('vllm-hust:langchange', { detail: { lang } }));
    }

    const NAV_GROUPS = [
        {
            id: 'products',
            label: 'navProducts',
            pages: ['engine', 'control-plane', 'controlplane', 'continuum'],
            links: [
                ['engine', './engine.html', 'navEngine'],
                ['control-plane', './control-plane.html', 'navControlPlane'],
                ['continuum', './continuum.html', 'navContinuum'],
            ],
        },
        {
            id: 'performance',
            label: 'navPerformance',
            pages: ['dataset-entrypoints', 'dataset-standard', 'dataset-validation', 'leaderboard-v2', 'test-plan', 'b0-b1', 'serving-plan', 'bonus'],
            links: [
                ['dataset-entrypoints', './dataset-introductions.html', 'navDatasetGuide'],
                ['b0-b1', './b0-b1.html', 'navComparison'],
                ['serving-plan', './serving-plan.html', 'navServingPlan'],
                ['bonus', './bonus.html', 'navBonus'],
            ],
        },
        {
            id: 'community',
            label: 'navCommunity',
            pages: ['achievements', 'members', 'contributors', 'courses'],
            links: [
                ['achievements', './achievements.html', 'navAchievements'],
                ['members', './members.html', 'navMembers'],
                ['contributors', './contributors.html', 'navContributors'],
                ['courses', './courses.html', 'navCourses'],
            ],
        },
        {
            id: 'resources',
            label: 'navResources',
            pages: ['resources', 'versions', 'archive'],
            links: [
                ['resources', './resources.html', 'navComputeResources'],
                ['versions', './versions.html', 'navVersions'],
                ['archive', './archive.html', 'navArchive'],
                ['', 'https://github.com/vLLM-HUST', 'navGithub', true],
            ],
        },
    ];

    const MOD_LINK = ['plugins', './plugins.html', 'navPlugins'];

    function navLink(page, href, key, external) {
        const attrs = external ? ' target="_blank" rel="noopener noreferrer"' : '';
        const pageAttr = page ? ` data-nav-page="${page}"` : '';
        const emphasis = page === 'plugins' ? ' nav-plugin-link' : '';
        return `<a class="nav-link${emphasis}"${pageAttr} href="${href}" data-i18n-common="${key}"${attrs}>${I18N.en[key]}</a>`;
    }

    function renderNavigation() {
        const nav = document.querySelector('.site-nav');
        nav?.classList.add('site-nav--shared');
        const inner = nav?.querySelector('.site-nav-inner');
        const links = nav?.querySelector('.nav-links');
        if (!nav || !inner || !links) return;

        links.id = 'site-navigation';
        const groups = NAV_GROUPS.map((group) => `
            <details class="nav-group" data-nav-group="${group.id}">
                <summary class="nav-group-label" id="nav-${group.id}" data-i18n-common="${group.label}">${I18N.en[group.label]}</summary>
                <div class="nav-group-menu">
                    ${group.links.map((link) => navLink(...link)).join('')}
                </div>
            </details>
        `);
        links.innerHTML = [
            groups[0],
            navLink(...MOD_LINK),
            ...groups.slice(1),
        ].join('');

        const button = document.createElement('button');
        button.id = 'navToggle';
        button.className = 'nav-toggle';
        button.type = 'button';
        button.setAttribute('aria-controls', links.id);
        button.setAttribute('aria-expanded', 'false');
        button.innerHTML = '<span></span><span></span><span></span>';
        inner.insertBefore(button, links);
        const languageButton = document.getElementById('langToggle');
        if (languageButton) inner.appendChild(languageButton);
        nav.classList.add('enhanced');

        const mobile = window.matchMedia('(max-width: 860px)');
        const setOpen = (open) => {
            nav.classList.toggle('nav-open', open);
            document.body.classList.toggle('nav-menu-open', open);
            button.setAttribute('aria-expanded', String(open));
            links.querySelectorAll('.nav-group').forEach((group) => {
                group.open = open && mobile.matches && group.classList.contains('active');
            });
            const common = I18N[getCurrentLang()] || I18N.en;
            button.setAttribute('aria-label', open ? common.navMenuClose : common.navMenu);
        };
        button.addEventListener('click', () => setOpen(!nav.classList.contains('nav-open')));
        mobile.addEventListener('change', () => setOpen(false));
        links.addEventListener('click', (event) => {
            if (event.target.closest('a')) setOpen(false);
        });
        links.querySelectorAll('.nav-group').forEach((group) => {
            group.addEventListener('toggle', () => {
                if (!group.open) return;
                links.querySelectorAll('.nav-group').forEach((other) => {
                    if (other !== group) other.open = false;
                });
            });
        });
        const closeOutside = (event) => {
            if (!nav.contains(event.target) &&
                (nav.classList.contains('nav-open') || links.querySelector('.nav-group[open]'))) {
                setOpen(false);
            }
        };
        document.addEventListener('click', closeOutside);
        // Never leave keyboard focus hidden behind the full-height mobile menu.
        document.addEventListener('focusin', closeOutside);
        document.addEventListener('keydown', (event) => {
            if (event.key !== 'Escape') return;
            const openGroup = links.querySelector('.nav-group[open]');
            if (openGroup && !nav.classList.contains('nav-open')) {
                openGroup.open = false;
                openGroup.querySelector('summary')?.focus();
                return;
            }
            if (!nav.classList.contains('nav-open')) return;
            setOpen(false);
            button.focus();
        });
    }

    function renderFooter() {
        const footer = document.querySelector('.site-footer, .execution-footer');
        if (!footer) return;
        const summaryId = footer.querySelector('span[id]')?.id || 'footer-copy';
        const summary = footer.querySelector('#footer-copy')?.textContent
            || footer.textContent.replace(/vllm-hust/ig, '').replace(/·/g, '').trim()
            || 'Inference for domestic compute.';
        footer.classList.add('site-footer', 'site-directory');
        footer.innerHTML = `
            <div class="site-directory-inner">
                <div class="site-directory-brand">
                    <strong>vLLM-HUST</strong>
                    <span id="${summaryId}">${summary}</span>
                </div>
                <nav class="site-directory-links" aria-label="Footer navigation">
                    ${NAV_GROUPS.map(({ id, label, links }) => {
                        const entries = id === 'products' ? [...links, MOD_LINK]
                              : id === 'performance' ? [...links, ['reproduce', './reproduce.html', 'navReproduce']] : links;
                        const items = entries.map(([, href, key, external]) => {
                            const attrs = external ? ' target="_blank" rel="noopener noreferrer"' : '';
                            return `<a href="${href}" data-i18n-common="${key}"${attrs}>${I18N.en[key]}</a>`;
                        });
                        return `<div><strong data-i18n-common="${label}">${I18N.en[label]}</strong>${items.join('')}</div>`;
                    }).join('')}
                </nav>
            </div>`;
    }

    function updateNavigationState() {
        const archived = /\/(report-history|b0-b1-legacy|engine-r8-development)\.html$/.test(location.pathname);
        const currentPage = archived ? 'archive' : document.body?.dataset?.page || 'home';
        const normalizePath = (path) => path.replace(/\/$/, '/index.html');
        const pathname = normalizePath(window.location.pathname);
        document.querySelectorAll('.nav-links a, .benchmark-tabs a').forEach((link) => {
            const target = new URL(link.href, window.location.href);
            const productParent = currentPage === 'controlplane'
                && link.dataset.navPage === 'control-plane';
            const current = target.origin === window.location.origin
                && (normalizePath(target.pathname) === pathname || productParent)
                && (!target.hash || target.hash === window.location.hash);
            link.classList.toggle('active', current);
            if (current) link.setAttribute('aria-current', target.hash ? 'location' : 'page');
            else link.removeAttribute('aria-current');
        });
        NAV_GROUPS.forEach((group) => {
            const node = document.querySelector(`[data-nav-group="${group.id}"]`);
            node?.classList.toggle('active', group.pages.includes(currentPage));
        });
    }

    function initNav() {
        updateNavigationState();
        window.addEventListener('hashchange', updateNavigationState);
        const button = document.getElementById('langToggle');
        if (button) {
            button.addEventListener('click', () => {
                setLang(getCurrentLang() === 'zh' ? 'en' : 'zh');
            });
        }
    }

    function initCosmicBackground() {
        const canvas = document.getElementById('cosmic-background');
        if (!canvas || window.matchMedia?.('(prefers-reduced-motion: reduce)').matches) return;
        const ctx = canvas.getContext('2d');
        if (!ctx) return;
        const stars = [];
        let width = 0;
        let height = 0;
        let frame = 0;

        function reset() {
            const dpr = Math.min(window.devicePixelRatio || 1, 2);
            width = document.documentElement.clientWidth || window.innerWidth;
            height = window.innerHeight;
            canvas.width = Math.floor(width * dpr);
            canvas.height = Math.floor(height * dpr);
            canvas.style.width = `${width}px`;
            canvas.style.height = `${height}px`;
            ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
            stars.length = 0;
            const count = Math.max(80, Math.floor((width * height) / 11500));
            for (let i = 0; i < count; i += 1) {
                stars.push({
                    x: Math.random() * width,
                    y: Math.random() * height,
                    z: 0.3 + Math.random() * 1.4,
                    r: 0.7 + Math.random() * 1.8,
                    a: 0.28 + Math.random() * 0.58,
                });
            }
        }

        function draw() {
            frame += 1;
            ctx.clearRect(0, 0, width, height);
            const gradient = ctx.createRadialGradient(width * 0.5, height * 0.48, 0, width * 0.5, height * 0.48, Math.max(width, height) * 0.68);
            gradient.addColorStop(0, 'rgba(14, 165, 233, 0.16)');
            gradient.addColorStop(0.45, 'rgba(15, 23, 42, 0.18)');
            gradient.addColorStop(1, 'rgba(3, 7, 18, 0.92)');
            ctx.fillStyle = gradient;
            ctx.fillRect(0, 0, width, height);

            stars.forEach((star, index) => {
                star.y += 0.06 * star.z;
                star.x += Math.sin((frame + index) * 0.006) * 0.035 * star.z;
                if (star.y > height + 8) star.y = -8;
                const pulse = 0.65 + Math.sin(frame * 0.018 + index) * 0.35;
                ctx.beginPath();
                ctx.arc(star.x, star.y, star.r * pulse, 0, Math.PI * 2);
                ctx.fillStyle = `rgba(191, 219, 254, ${star.a})`;
                ctx.fill();
            });

            const cx = width * 0.5;
            const cy = height * 0.52;
            ctx.save();
            ctx.translate(cx, cy);
            ctx.rotate(frame * 0.0012);
            ctx.strokeStyle = 'rgba(56, 189, 248, 0.20)';
            ctx.lineWidth = 1;
            for (let i = 0; i < 4; i += 1) {
                ctx.beginPath();
                ctx.ellipse(0, 0, 160 + i * 86, 58 + i * 31, i * 0.5, 0, Math.PI * 2);
                ctx.stroke();
            }
            ctx.restore();

            requestAnimationFrame(draw);
        }

        reset();
        window.addEventListener('resize', reset);
        requestAnimationFrame(draw);
    }

    document.addEventListener('DOMContentLoaded', () => {
        renderNavigation();
        renderFooter();
        initRepositoryAccess();
        initNav();
        initCosmicBackground();
        setLang(detectDefaultLang());
    });

    window.vllmHustSite = {
        getCurrentLang,
        setLang,
    };
})();
