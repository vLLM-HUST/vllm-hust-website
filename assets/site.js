(function () {
    const I18N = {
        en: {
            navHome: 'Home',
            navDatasetGuide: '1. Designated datasets',
            navComparison: '2. B0/B1 results',
            navLeaderboard: 'Benchmarks',
            navPerformanceCurves: 'Performance tests',
            navFixedTarget: 'Fixed-target registry',
            navDatasetValidation: 'Dataset evaluation',
            navDatasetMatrixV1: 'Dataset matrix v1',
            navCapabilityCoverage: 'Capability coverage',
            navAchievements: 'Papers & achievements',
            navServingPlan: '3. Capacity & cost',
            navNews: 'News',
            navContributors: 'Contributors',
            navMembers: 'Organization members',
            navConferences: 'Conferences',
            navCourses: 'Courses',
            navIssues: 'Issues',
            navProducts: 'Products',
            navEngine: 'Engine',
            navRequestThrottling: 'Request Throttling Controller',
            navControlPlane: 'Control Plane',
            navContinuum: 'Agent Workspace',
            navPlugins: 'MOD catalog',
            navBonus: 'Bonus support',
            navPublications: 'Papers & news',
            navPerformance: 'Performance data',
            navCommunity: 'Community',
            navResources: 'Resources',
            navComputeResources: '910B2 compute clusters',
            navCluster9443: 'Cluster console · 9443',
            navCluster9450: 'Cluster console · 9450',
            navVersions: 'Versions',
            navGithub: 'GitHub',
            navMenu: 'Open navigation',
            navMenuClose: 'Close navigation',
            footerBuild: 'Build',
            footerPublications: 'Papers & news',
            footerPerformance: 'Performance data',
            footerCommunity: 'Community',
            footerNavigation: 'Footer navigation',
            brandSubtitle: 'Domestic-compute inference engine',
            langToggle: 'ZH',
            langToggleLabel: '切换为中文',
        },
        zh: {
            navHome: '首页',
            navDatasetGuide: '1. 指定数据集测试',
            navComparison: '2. B0/B1 大纲对比',
            navLeaderboard: '评测',
            navPerformanceCurves: '性能测试',
            navFixedTarget: '固定目标注册表',
            navDatasetValidation: '数据集评测',
            navDatasetMatrixV1: '数据集矩阵 v1',
            navCapabilityCoverage: '能力覆盖表',
            navAchievements: '论文与成果',
            navServingPlan: '3. 产能与成本',
            navNews: '新闻',
            navContributors: '贡献者',
            navMembers: '组织成员',
            navConferences: '会议',
            navCourses: '课程',
            navIssues: '议题',
            navProducts: '产品',
            navEngine: '引擎',
            navRequestThrottling: '请求限流组件',
            navControlPlane: '控制面',
            navContinuum: '智能体工作环境',
            navPlugins: 'MOD 目录',
            navBonus: 'Bonus 扩展支持',
            navPublications: '论文与新闻',
            navPerformance: '性能数据',
            navCommunity: '社区',
            navResources: '资源',
            navComputeResources: '910B2 算力集群',
            navCluster9443: '集群入口 · 9443',
            navCluster9450: '集群入口 · 9450',
            navVersions: '版本',
            navGithub: 'GitHub',
            navMenu: '打开导航',
            navMenuClose: '关闭导航',
            footerBuild: '构建',
            footerPublications: '论文与新闻',
            footerPerformance: '性能数据',
            footerCommunity: '社区',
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

    function updateRepositoryAccess() {
        const label = getCurrentLang() === 'zh' ? '需仓库权限' : 'Repository access required';
        document.querySelectorAll('a[href]').forEach((link) => {
            const target = new URL(link.href, location.href);
            const parts = target.pathname.split('/').filter(Boolean);
            if (target.hostname !== 'github.com' || parts[0]?.toLowerCase() !== 'vllm-hust'
                || !RESTRICTED_REPOSITORIES.has(parts[1])) return;
            link.dataset.repositoryUrl = link.getAttribute('href');
            link.removeAttribute('href');
            link.removeAttribute('target');
            link.setAttribute('aria-disabled', 'true');
            link.dataset.repositoryAccess = 'required';
            const note = document.createElement('span');
            note.className = 'repository-access-note';
            link.append(note);
        });
        document.querySelectorAll('[data-repository-access="required"]').forEach((link) => {
            let note = link.querySelector('.repository-access-note');
            if (!note) {
                note = document.createElement('span');
                note.className = 'repository-access-note';
                link.append(note);
            }
            const text = ` · ${label}`;
            if (note.textContent !== text) note.textContent = text;
            if (link.title !== label) link.title = label;
        });
    }

    function initRepositoryAccess() {
        updateRepositoryAccess();
        const observer = new MutationObserver(updateRepositoryAccess);
        observer.observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ['href'] });
    }

    const PAGE_COPY = {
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
                title: 'Bonus support · vLLM-HUST', 'bonus-title': 'Bonus support',
                'bonus-lead': 'Explore additional models and tasks beyond the test guide. These results are separate from B0/B1 release comparisons.',
            },
            zh: {
                title: 'Bonus 扩展支持 · vLLM-HUST', 'bonus-title': 'Bonus 扩展支持',
                'bonus-lead': '这里收录测试指南之外的模型和任务，展示用例、运行条件与专项实测。结果不计入 B0/B1 正式版本对照。',
            },
        },
        'serving-plan.html': {
            en: { 'footer-copy': 'Capacity & cost · Inputs stay in your browser.' },
            zh: { 'footer-copy': '产能与成本 · 输入仅在当前浏览器内计算。' },
        },
    };

    function detectDefaultLang() {
        const stored = localStorage.getItem('vllm-hust_lang');
        if (stored === 'zh' || stored === 'en') return stored;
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
        localStorage.setItem('vllm-hust_lang', lang);

        setText('nav-home', common.navHome);
        setText('nav-leaderboard', common.navLeaderboard);
        setText('nav-achievements', common.navAchievements);
        setText('nav-news', common.navNews);
        setText('nav-contributors', common.navContributors);
        setText('nav-members', common.navMembers);
        setText('nav-conferences', common.navConferences);
        setText('nav-courses', common.navCourses);
        setText('nav-issues', common.navIssues);
        setText('nav-products', common.navProducts);
        setText('nav-engine', common.navEngine);
        setText('nav-plugins', common.navPlugins);
        setText('nav-publications', common.navPublications);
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
            pages: ['home', 'engine', 'control-plane', 'controlplane', 'continuum'],
            links: [
                ['home', './index.html', 'navHome'],
                ['engine', './engine.html', 'navEngine'],
                ['control-plane', './control-plane.html', 'navControlPlane'],
                ['continuum', './continuum.html', 'navContinuum'],
            ],
        },
        {
            id: 'publications',
            label: 'navPublications',
            pages: ['achievements', 'news'],
            links: [
                ['achievements', './achievements.html', 'navAchievements'],
                ['news', './news.html', 'navNews'],
            ],
        },
        {
            id: 'performance',
            label: 'navPerformance',
            pages: ['dataset-entrypoints', 'b0-b1', 'serving-plan', 'bonus'],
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
            pages: ['members', 'contributors', 'conferences', 'courses'],
            links: [
                ['members', './members.html', 'navMembers'],
                ['contributors', './contributors.html', 'navContributors'],
                ['conferences', './conferences.html', 'navConferences'],
                ['courses', './courses.html', 'navCourses'],
            ],
        },
        {
            id: 'resources',
            label: 'navResources',
            pages: ['resources', 'versions', 'issues'],
            links: [
                ['resources', './resources.html', 'navComputeResources'],
                ['', 'https://coder.sage.org.ai:9443/login?redirect=%2Fworkspaces%3Ffilter%3D', 'navCluster9443', true],
                ['', 'https://coder.sage.org.ai:9450/login?redirect=%2Fworkspaces%3Ffilter%3D', 'navCluster9450', true],
                ['versions', './versions.html', 'navVersions'],
                ['issues', './issues.html', 'navIssues'],
                ['', 'https://github.com/vLLM-HUST', 'navGithub', true],
            ],
        },
    ];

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
            navLink('plugins', './plugins.html', 'navPlugins'),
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

        const setOpen = (open) => {
            nav.classList.toggle('nav-open', open);
            document.body.classList.toggle('nav-menu-open', open);
            button.setAttribute('aria-expanded', String(open));
            if (open && window.matchMedia('(max-width: 860px)').matches) {
                links.querySelectorAll('.nav-group').forEach((group) => {
                    group.open = group.classList.contains('active');
                });
            }
            const common = I18N[getCurrentLang()] || I18N.en;
            button.setAttribute('aria-label', open ? common.navMenuClose : common.navMenu);
        };
        button.addEventListener('click', () => setOpen(!nav.classList.contains('nav-open')));
        links.addEventListener('click', (event) => {
            if (event.target.closest('a')) {
                setOpen(false);
                links.querySelectorAll('.nav-group').forEach((group) => { group.open = false; });
            }
        });
        links.querySelectorAll('.nav-group').forEach((group) => {
            group.addEventListener('toggle', () => {
                if (!group.open) return;
                links.querySelectorAll('.nav-group').forEach((other) => {
                    if (other !== group) other.open = false;
                });
            });
        });
        document.addEventListener('click', (event) => {
            if (nav.contains(event.target)) return;
            links.querySelectorAll('.nav-group').forEach((group) => { group.open = false; });
        });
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
                    <div><strong data-i18n-common="footerBuild">Build</strong><a href="./index.html" data-i18n-common="navProducts">Products</a><a href="./engine.html" data-i18n-common="navEngine">Engine</a><a href="./control-plane.html" data-i18n-common="navControlPlane">Control Plane</a><a href="./continuum.html" data-i18n-common="navContinuum">Continuum</a><a href="./plugins.html" data-i18n-common="navPlugins">Plugins</a><a href="./versions.html" data-i18n-common="navVersions">Versions</a></div>
                    <div><strong data-i18n-common="footerPerformance">Performance data</strong><a href="./dataset-introductions.html" data-i18n-common="navDatasetGuide">1. Designated datasets</a><a href="./b0-b1.html" data-i18n-common="navComparison">2. B0/B1 results</a><a href="./serving-plan.html" data-i18n-common="navServingPlan">Capacity &amp; cost</a><a href="./bonus.html" data-i18n-common="navBonus">Bonus support</a></div>
                    <div><strong data-i18n-common="footerPublications">Papers & news</strong><a href="./achievements.html" data-i18n-common="navAchievements">Papers & achievements</a><a href="./news.html" data-i18n-common="navNews">News</a></div>
                    <div><strong data-i18n-common="footerCommunity">Community</strong><a href="./members.html" data-i18n-common="navMembers">Members</a><a href="./contributors.html" data-i18n-common="navContributors">Contributors</a><a href="./conferences.html" data-i18n-common="navConferences">Conferences</a><a href="./courses.html" data-i18n-common="navCourses">Courses</a><a href="https://github.com/vLLM-HUST" target="_blank" rel="noopener noreferrer" data-i18n-common="navGithub">GitHub</a></div>
                    <div><strong data-i18n-common="navResources">Resources</strong><a href="./resources.html" data-i18n-common="navComputeResources">910B2 compute clusters</a><a href="./versions.html" data-i18n-common="navVersions">Versions</a><a href="./issues.html" data-i18n-common="navIssues">Issues</a></div>
                </nav>
            </div>`;
    }

    function updateNavigationState() {
        const currentPage = document.body?.dataset?.page || 'home';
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
