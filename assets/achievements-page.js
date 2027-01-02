(function () {
    // Inclusion policy: list team-owned accepted publications and project releases,
    // merged upstream work, and externally verified community or industry impact
    // attributable to our members. External projects that we mirror, integrate, validate, or adapt are not achievements.
    const ACHIEVEMENTS = [
        {
            sortDate: '2026-08-31',
            date: { en: 'Aug 31, 2026', zh: '2026 年 8 月 31 日' },
            category: 'publication',
            kind: { en: 'Journal article', zh: '期刊论文' },
            status: { en: 'Published online', zh: '网络首发' },
            title: {
                en: 'BidKV: KV Cache Reclamation for Memory-Constrained Inference',
                zh: 'BidKV：显存受限推理的 KV 缓存回收机制',
            },
            body: {
                en: 'Yanbo Chen, Mingqi Wang and Shuhao Zhang. ZTE Technology Journal, 2026, 32(4), pp. 3–8. DOI 10.12142/ZTETJ.202604002',
                zh: '陈彦博、王明琪、张书豪。《中兴通讯技术》2026 年第 32 卷第 4 期，第 3–8 页。DOI 10.12142/ZTETJ.202604002',
            },
            links: [{
                label: { en: 'Journal PDF', zh: '期刊原文' },
                href: 'https://www.zte.com.cn/content/dam/zte-site/res-www-zte-com-cn/mediares/magazine/publication/com_cn/pdf/202604.pdf#page=7',
            }],
        },
        {
            sortDate: '2026-08-25',
            date: { en: 'Aug 25, 2026', zh: '2026 年 8 月 25 日' },
            category: 'community',
            kind: { en: 'Community recognition', zh: '社区认可' },
            status: { en: 'Featured', zh: '已发布' },
            title: {
                en: 'Mao Yancan credited in Anyscale’s 10,000-node Ray scaling story',
                zh: '毛言粲参与的 Ray 万卡规模优化获 Anyscale 社区博客报道',
            },
            body: {
                en: 'Anyscale’s engineering blog thanked Mao Yancan (ByteDance) for contributions, benchmarks, and reviews behind Ray Core improvements for batch inference and training clusters scaling to 10,000 nodes and 40,000 actors.',
                zh: 'Anyscale 工程博客明确致谢毛言粲（ByteDance）在 Ray Core 优化中的技术贡献、基准测试与评审；该项工作支撑批量推理与训练集群扩展到 10,000 节点、40,000 actors。',
            },
            tags: [
                { en: 'Ray Core', zh: 'Ray Core' },
                { en: '10,000 nodes', zh: '10,000 节点' },
                { en: 'Large-scale AI systems', zh: '大规模 AI 系统' },
            ],
            links: [
                {
                    label: { en: 'Read the Anyscale blog', zh: '阅读 Anyscale 博客' },
                    href: 'https://www.anyscale.com/blog/how-we-scaled-ray-from-batch-inference-to-10000-node-training-clusters',
                },
                {
                    label: { en: 'Member profile', zh: '成员主页' },
                    href: 'https://github.com/yancanmao',
                },
            ],
        },
        {
            sortDate: '2026-07-25',
            date: { en: 'Jul 25, 2026', zh: '2026 年 7 月 25 日' },
            category: 'community',
            kind: { en: 'Upstream contribution', zh: '上游贡献' },
            status: { en: 'Merged', zh: '已合入' },
            title: {
                en: 'Inline-math recognition fix merged into Qwen Code',
                zh: '行内公式识别修复合入 Qwen Code',
            },
            body: {
                en: 'Jingyuan Tian unified bounded inline-math recognition across Qwen Code CLI prose, tables, source copying, and streaming measurement, aligning single-character formulas with escaped-dollar, code-span, and currency safeguards.',
                zh: '田景远为 Qwen Code CLI 的正文、表格、源码复制与流式测量统一了有长度边界的行内公式识别契约，使单字符公式识别与转义美元符号、代码段及货币防护保持一致。',
            },
            tags: [
                { en: 'Qwen', zh: 'Qwen' },
                { en: 'CLI rendering', zh: 'CLI 渲染' },
                { en: 'Merged PR', zh: '已合入 PR' },
            ],
            links: [
                {
                    label: { en: 'QwenLM/qwen-code #7701', zh: 'QwenLM/qwen-code #7701' },
                    href: 'https://github.com/QwenLM/qwen-code/pull/7701',
                },
            ],
        },
        {
            sortDate: '2026-11-01',
            date: { en: 'November 2026', zh: '2026 年 11 月' },
            category: 'publication',
            kind: { en: 'Publication', zh: '论文' },
            status: { en: 'Published · SC 2026', zh: '已收录 · SC 2026' },
            title: {
                en: 'DiffSpec: Accelerating Long Sequence Generation with Differential Speculative Decoding',
                zh: 'DiffSpec：用差分投机解码加速长序列生成',
            },
            body: {
                en: 'Zhongcheng Du, Yu Huang, Qihang Qiu, Yi Zhang, Deting Chen, Chencheng Ye, Xiaofei Liao and Hai Jin.',
                zh: '杜忠承为第一作者，黄禹指导研究。完整作者名单见 SC26 论文集。',
            },
            tags: [
                { en: 'SC 2026', zh: 'SC 2026' },
                { en: 'Speculative decoding', zh: '投机解码' },
                { en: 'Long context', zh: '长序列' },
            ],
            links: [
                {
                    label: { en: 'SC26 proceedings', zh: 'SC26 论文集' },
                    href: 'https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap547.html',
                },
                {
                    label: { en: 'Conference program', zh: '会议议程' },
                    href: 'https://sc26.conference-program.com/presentation/?id=pap547&sess=sess230',
                },
                {
                    label: { en: 'Ascend integration', zh: '昇腾适配' },
                    href: 'https://github.com/vLLM-HUST/vllm-ascend-hust-diffspec',
                },
            ],
        },
        {
            sortDate: '2026-11-01',
            date: { en: 'November 2026', zh: '2026 年 11 月' },
            category: 'publication',
            kind: { en: 'Publication', zh: '论文' },
            status: { en: 'Published · SC 2026', zh: '已收录 · SC 2026' },
            title: {
                en: 'BidKV: Utility-Guided Preemption Scheduling for KV-Pressure LLM Serving',
                zh: 'BidKV：KV 压力下大模型服务的效用引导抢占调度',
            },
            body: {
                en: 'Yanbo Chen, Mingqi Wang, Shuhao Zhang, Xiaofei Liao, and Hai Jin. The public artifact implements utility-guided KV-cache reclamation and preemption scheduling for vLLM.',
                zh: '作者：陈彦博、王明琪、张书豪、廖小飞、金海。公开制品实现了面向 vLLM 的效用引导 KV Cache 回收与抢占调度。',
            },
            tags: [
                { en: 'SC 2026', zh: 'SC 2026' },
                { en: 'KV cache', zh: 'KV Cache' },
                { en: 'LLM serving', zh: '推理服务' },
            ],
            links: [
                {
                    label: { en: 'SC26 proceedings', zh: 'SC26 论文集' },
                    href: 'https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap1108.html',
                },
                {
                    label: { en: 'Conference program', zh: '会议议程' },
                    href: 'https://sc26.conference-program.com/presentation/?id=pap1108&sess=sess210',
                },
                {
                    label: { en: 'Open PDF', zh: '查看 PDF' },
                    href: './assets/papers/bidkv-sc2026.pdf',
                },
                {
                    label: { en: 'Public artifact', zh: '公开成果仓库' },
                    href: 'https://github.com/CGCL-codes/BidKV',
                },
            ],
        },
        {
            sortDate: '2026-06-18',
            date: { en: 'Jun 18, 2026', zh: '2026 年 6 月 18 日' },
            category: 'community',
            kind: { en: 'Upstream contribution', zh: '上游贡献' },
            status: { en: 'Merged', zh: '已合入' },
            title: {
                en: 'Plan-gate fix merged into Qwen Code',
                zh: 'Plan-gate 修复合入 Qwen Code',
            },
            body: {
                en: 'Jingyuan Tian contributed an AbortSignal isolation fix for the plan gate, and the Qwen community merged it into the official qwen-code repository.',
                zh: 'Jingyuan Tian 提交了 plan gate 的 AbortSignal 隔离修复，并由 Qwen 社区合入 qwen-code 官方仓库。',
            },
            tags: [
                { en: 'Qwen', zh: 'Qwen' },
                { en: 'qwen-code', zh: 'qwen-code' },
                { en: 'Merged PR', zh: '已合入 PR' },
            ],
            links: [
                {
                    label: { en: 'QwenLM/qwen-code #5185', zh: 'QwenLM/qwen-code #5185' },
                    href: 'https://github.com/QwenLM/qwen-code/pull/5185',
                },
            ],
        },
        {
            sortDate: '2026-03-24',
            date: { en: 'Mar 24, 2026', zh: '2026 年 3 月 24 日' },
            category: 'technical',
            kind: { en: 'Benchmark release', zh: '评测发布' },
            status: { en: 'Public', zh: '已公开' },
            title: {
                en: 'Reproducible vLLM-HUST benchmark workflow',
                zh: 'vLLM-HUST 可复现评测流程',
            },
            body: {
                en: 'The public benchmark repository standardizes baselines, aligned-configuration runs, result submission, schema validation, and leaderboard publication.',
                zh: '公开 benchmark 仓统一了基线、同配置运行、结果提交、Schema 验证与排行榜发布流程。',
            },
            tags: [
                { en: 'Benchmark', zh: 'Benchmark' },
                { en: 'Reproducibility', zh: '可复现性' },
                { en: 'Ascend', zh: 'Ascend' },
            ],
            links: [
                {
                    label: { en: 'Repository', zh: '仓库' },
                    href: 'https://github.com/vLLM-HUST/vllm-hust-benchmark',
                },
                {
                    label: { en: 'Benchmarks', zh: '评测' },
                    href: './leaderboard-runs.html',
                },
            ],
        },
        {
            sortDate: '2026-03-19',
            date: { en: 'Mar 19, 2026', zh: '2026 年 3 月 19 日' },
            category: 'technical',
            kind: { en: 'Platform release', zh: '平台发布' },
            status: { en: 'Public', zh: '已公开' },
            title: {
                en: 'vLLM-HUST public runtime repository',
                zh: 'vLLM-HUST 推理运行时公开仓库',
            },
            body: {
                en: 'The upstream-compatible inference engine opened for domestic compute, while also serving as the integration and validation ground for maintained branches, reusable mechanisms, benchmarks, and serving experiments.',
                zh: '兼容上游、面向国产算力的推理引擎公开，同时承担适配分支、可复用机制、Benchmark 与服务实验的集成和验证试验场。',
            },
            tags: [
                { en: 'Runtime', zh: '推理运行时' },
                { en: 'Open source', zh: '开源' },
                { en: 'Domestic hardware', zh: '国产硬件' },
            ],
            links: [
                {
                    label: { en: 'Repository', zh: '仓库' },
                    href: 'https://github.com/vLLM-HUST/vllm-hust',
                },
            ],
        },
    ];

    // Refreshed from the GitHub Pull Request API. Keep merged history and
    // relevant open/draft work; exclude closed-unmerged, superseded, internal
    // synchronization, and legacy-source entries from this current list.
    const UPSTREAM_VERIFIED_AT = '2027-01-02T06:06:04Z';
    const UPSTREAM_PULL_REQUESTS = [
        {
            repository: 'vLLM',
            number: 49504,
            title: '[Perf][Structured Output] Cache Guidance grammar serialization',
            status: 'open',
            author: 'ShuhaoZhangTony',
            updatedAt: '2027-01-01T16:47:16Z',
            headRepository: 'ShuhaoZhangTony/vllm',
            headSha: 'b938a2b8',
            href: 'https://github.com/vllm-project/vllm/pull/49504',
        },
        {
            repository: 'vLLM',
            number: 49500,
            title: '[Performance] Skip redundant full-fit admission pass',
            status: 'open',
            author: 'ShuhaoZhangTony',
            updatedAt: '2027-01-01T17:17:01Z',
            headRepository: 'ShuhaoZhangTony/vllm',
            headSha: '5df210b6',
            href: 'https://github.com/vllm-project/vllm/pull/49500',
        },
        {
            repository: 'vLLM-Ascend',
            number: 29416,
            title: '[BugFix][SpecDecode][v0.30.0] Exclude rejected positions from serial MTP2 host KV lengths',
            status: 'open',
            author: 'ShuhaoZhangTony',
            updatedAt: '2027-01-01T17:14:44Z',
            headRepository: 'ShuhaoZhangTony/vllm-ascend',
            headSha: '5fa62af3',
            href: 'https://github.com/vllm-project/vllm-ascend/pull/29416',
        },
        {
            repository: 'vLLM-Ascend',
            number: 15544,
            title: '[CI] Discover Torch in CMake without importing its backend',
            status: 'open',
            author: 'ShuhaoZhangTony',
            updatedAt: '2027-01-02T00:59:39Z',
            headRepository: 'vLLM-HUST/vllm-ascend-hust',
            headSha: '76ecf3c4',
            href: 'https://github.com/vllm-project/vllm-ascend/pull/15544',
        },
        {
            repository: 'vLLM-Ascend',
            number: 15543,
            title: '[BugFix] Limit Gluon fallback to missing packages',
            status: 'open',
            author: 'ShuhaoZhangTony',
            updatedAt: '2027-01-02T00:59:35Z',
            headRepository: 'vLLM-HUST/vllm-ascend-hust',
            headSha: '148473cb',
            href: 'https://github.com/vllm-project/vllm-ascend/pull/15543',
        },
        {
            repository: 'vLLM-Ascend',
            number: 12342,
            title: '[Test][Platform] Cover worker config reconstruction without CUDA graphs',
            status: 'open',
            author: 'ShuhaoZhangTony',
            updatedAt: '2027-01-01T17:33:42Z',
            headRepository: 'ShuhaoZhangTony/vllm-ascend',
            headSha: '3c56c538',
            href: 'https://github.com/vllm-project/vllm-ascend/pull/12342',
        },
        {
            repository: 'vLLM-Ascend',
            number: 12316,
            title: '[BugFix] Fix packaged custom opapi lookup',
            status: 'draft',
            author: 'ShuhaoZhangTony',
            updatedAt: '2027-01-02T06:05:50Z',
            headRepository: 'ShuhaoZhangTony/vllm-ascend',
            headSha: '14880cff',
            href: 'https://github.com/vllm-project/vllm-ascend/pull/12316',
        },
        {
            repository: 'Qwen Code',
            number: 7701,
            title: 'fix(cli): align inline math recognition',
            status: 'merged',
            author: 'CubeLander',
            updatedAt: '2026-07-28T18:16:14Z',
            mergedAt: '2026-07-25T08:30:50Z',
            href: 'https://github.com/QwenLM/qwen-code/pull/7701',
        },
        {
            repository: 'Qwen Code',
            number: 5185,
            title: 'fix(plan-gate): isolate gate agent AbortSignal from parent signal chain',
            status: 'merged',
            author: 'CubeLander',
            updatedAt: '2026-06-18T23:37:50Z',
            mergedAt: '2026-06-18T23:37:50Z',
            href: 'https://github.com/QwenLM/qwen-code/pull/5185',
        },
    ];
    const UPSTREAM_REPOSITORIES = [
        {
            id: 'vllm',
            name: 'vLLM',
            owner: 'vllm-project',
            href: 'https://github.com/vllm-project/vllm',
        },
        {
            id: 'vllm-ascend',
            name: 'vLLM-Ascend',
            owner: 'vllm-project',
            href: 'https://github.com/vllm-project/vllm-ascend',
        },
        {
            id: 'triton-ascend',
            name: 'Triton-Ascend',
            owner: 'triton-lang',
            href: 'https://github.com/triton-lang/triton-ascend',
        },
        {
            id: 'qwen-code',
            name: 'Qwen Code',
            owner: 'QwenLM',
            href: 'https://github.com/QwenLM/qwen-code',
        },
    ];

    const RESULT_REPOSITORIES = [
        {
            name: 'BidKV',
            repositoryName: 'vllm-hust-bidkv',
            summary: {
                en: 'A KV-cache reclamation and preemption plugin, packaged around scheduler and KV-lifecycle hooks and evaluated in vLLM-HUST.',
                zh: '围绕调度器与 KV 生命周期钩子封装的 KV Cache 回收和抢占插件，并在 vLLM-HUST 中完成评测。',
            },
            artifact: { en: 'Scheduling plugin', zh: '调度插件' },
            boundary: { en: 'KV lifecycle + scheduler hooks', zh: 'KV 生命周期与调度器钩子' },
            provingGround: { en: 'vLLM-HUST', zh: 'vLLM-HUST' },
            publication: { en: 'Published · SC 2026', zh: '已收录 · SC 2026' },
            team: [
                {
                    role: { en: 'Lead authors', zh: '主要作者' },
                    names: { en: 'Yanbo Chen · Mingqi Wang', zh: '陈彦博 · 王明琪' },
                },
                {
                    role: { en: 'Advisor', zh: '指导老师' },
                    names: { en: 'Shuhao Zhang', zh: '张书豪' },
                },
            ],
            repository: 'https://github.com/vLLM-HUST/vllm-hust-bidkv',
        },
        {
            name: 'DiffSpec',
            repositoryName: 'vllm-ascend-hust-diffspec',
            summary: {
                en: 'A differential speculative-decoding system for ultra-long sequences, packaged as an independent artifact and integrated through vLLM-HUST.',
                zh: '面向超长序列的差分投机解码系统，以独立制品封装并通过 vLLM-HUST 完成集成。',
            },
            artifact: { en: 'Decoding system', zh: '解码系统' },
            boundary: { en: 'Draft + verify + decode hooks', zh: '草稿、验证与解码钩子' },
            provingGround: { en: 'vLLM Ascend HUST', zh: 'vLLM Ascend HUST' },
            publication: { en: 'Published · SC 2026', zh: '已收录 · SC 2026' },
            team: [
                {
                    role: { en: 'Lead author', zh: '主要作者' },
                    names: { en: 'Zhongcheng Du', zh: '杜忠承' },
                },
                {
                    role: { en: 'Advisor', zh: '指导老师' },
                    names: { en: 'Yu Huang', zh: '黄禹' },
                },
            ],
            repository: 'https://github.com/vLLM-HUST/vllm-ascend-hust-diffspec',
        },
    ];

    const UI = {
        en: {
            repositoryLabel: 'Explore repository',
            teamLabel: 'Project team',
            artifactLabel: 'Artifact',
            boundaryLabel: 'Interface',
            provingGroundLabel: 'Proven in',
            openStatus: 'Open',
            mergedStatus: 'Merged',
            draftStatus: 'Draft',
            closedStatus: 'Closed',
            readyToSubmitStatus: 'Ready to submit',
            verifiedAt: (date) => `Selected PRs · GitHub API snapshot ${date} UTC`,
            pullRequestMeta: (author, date, source) => `@${author} · updated ${date}${source ? ` · ${source}` : ''}`,
            needsLabelStatus: 'Needs label',
            reviewRequestedStatus: 'Review requested',
            readyEvidenceStatus: 'Real-NPU evidence added',
            evidencePendingStatus: 'Draft · Reproducer needed',
            ciRetryStatus: 'CI retry needed',
            pullRequestCount: (count) => `${count} pull requests`,
            collapseRepository: (name) => `Collapse ${name} pull requests`,
            expandRepository: (name) => `Show ${name} pull requests`,
            repositoryLink: 'Open repository',
            filterLabels: {
                all: 'All',
                publication: 'Papers',
                technical: 'Project releases',
                community: 'Community',
            },
            releaseCount: (count) => `${count} releases`,
            timelineEmpty: 'No releases match this filter.',
            timelineFilterLabel: 'Filter achievement timeline',
            releaseLineLabel: 'Achievement release line',
        },
        zh: {
            repositoryLabel: '查看优化仓库',
            teamLabel: '项目团队',
            artifactLabel: '制品',
            boundaryLabel: '接口',
            provingGroundLabel: '验证环境',
            openStatus: '开放',
            mergedStatus: '已合入',
            draftStatus: '草稿',
            closedStatus: '已关闭',
            readyToSubmitStatus: '准备提交',
            verifiedAt: (date) => `收录的 PR · GitHub API 核验于 ${date} UTC`,
            pullRequestMeta: (author, date, source) => `@${author} · 更新于 ${date}${source ? ` · ${source}` : ''}`,
            needsLabelStatus: '待上游标签',
            reviewRequestedStatus: '已请求评审',
            readyEvidenceStatus: '实机证据已补',
            evidencePendingStatus: 'Draft · 待复现问题',
            ciRetryStatus: '待重跑 CI',
            pullRequestCount: (count) => `${count} 个 PR`,
            collapseRepository: (name) => `收起 ${name} PR`,
            expandRepository: (name) => `查看 ${name} PR`,
            repositoryLink: '打开仓库',
            filterLabels: {
                all: '全部',
                publication: '论文',
                technical: '项目发布',
                community: '社区贡献',
            },
            releaseCount: (count) => `${count} 项成果`,
            timelineEmpty: '当前分类下暂无成果。',
            timelineFilterLabel: '筛选成果时间轴',
            releaseLineLabel: '成果发布线',
        },
    };

    let expandedUpstreamRepository = null;
    let activeAchievementFilter = 'all';

    function currentLang() {
        return window.vllmHustSite?.getCurrentLang?.() || 'en';
    }

    function pick(value, lang) {
        if (typeof value === 'string') return value;
        return value?.[lang] || value?.en || value?.zh || '';
    }

    function ui(lang = currentLang()) {
        return UI[lang] || UI.en;
    }

    function normalizeAchievement(item, lang) {
        return {
            sortDate: item.sortDate || '0000-00-00',
            date: pick(item.date, lang) || item.date || '',
            category: item.category || 'technical',
            kind: pick(item.kind, lang) || item.kind || '',
            status: pick(item.status, lang) || '',
            title: pick(item.title, lang),
            body: pick(item.body, lang),
            tags: item.tags || [],
            links: item.links || [],
        };
    }

    function formatReleaseMonth(monthKey, lang) {
        const [year, month] = monthKey.split('-').map(Number);
        if (lang === 'zh') return `${year} 年 ${month} 月`;
        return new Intl.DateTimeFormat('en', { month: 'short', year: 'numeric', timeZone: 'UTC' })
            .format(new Date(Date.UTC(year, month - 1, 1)));
    }

    function renderReleaseLine(items, lang) {
        const target = document.getElementById('achievement-release-line');
        if (!target) return;
        target.setAttribute('aria-label', ui(lang).releaseLineLabel);
        const months = new Map();
        items.forEach((item) => {
            const month = item.sortDate.slice(0, 7);
            if (!months.has(month)) months.set(month, []);
            months.get(month).push(item);
        });
        target.innerHTML = Array.from(months.entries()).map(([month, monthItems], index) => `
            <div class="achievement-release-node ${index === 0 ? 'is-latest' : ''}">
                <span>${formatReleaseMonth(month, lang)}</span>
                <strong>${ui(lang).releaseCount(monthItems.length)}</strong>
                <small>${Array.from(new Set(monthItems.map((item) => item.kind))).join(' · ')}</small>
            </div>
        `).join('');
    }

    function renderTimeline(lang = currentLang()) {
        const target = document.getElementById('achievement-timeline');
        if (!target) return;
        const allItems = ACHIEVEMENTS
            .map((item) => normalizeAchievement(item, lang))
            .sort((left, right) => right.sortDate.localeCompare(left.sortDate));
        const items = activeAchievementFilter === 'all'
            ? allItems
            : allItems.filter((item) => item.category === activeAchievementFilter);

        document.querySelectorAll('.achievement-filter-button').forEach((button) => {
            const filter = button.dataset.achievementFilter;
            const isActive = filter === activeAchievementFilter;
            button.textContent = ui(lang).filterLabels[filter] || filter;
            button.classList.toggle('active', isActive);
            button.setAttribute('aria-pressed', String(isActive));
        });
        document.getElementById('achievement-filter')
            ?.setAttribute('aria-label', ui(lang).timelineFilterLabel);
        renderReleaseLine(items, lang);

        if (!items.length) {
            target.innerHTML = `<div class="empty-state">${ui(lang).timelineEmpty}</div>`;
            return;
        }

        target.innerHTML = items.map((item) => `
            <article class="achievement-item ${item === items[0] ? 'is-latest' : ''}">
                <div class="achievement-time">
                    <span>${item.date}</span>
                    <strong>${item.kind}</strong>
                </div>
                <div class="achievement-body">
                    <div class="achievement-head">
                        <h3>${item.title}</h3>
                        <div class="achievement-badges">
                            ${item.status ? `<span class="achievement-status" data-category="${item.category}">${item.status}</span>` : ''}
                        </div>
                    </div>
                    <details>
                        <summary>${lang === 'zh' ? '成果详情' : 'Details'}</summary>
                        <p>${item.body}</p>
                    ${item.tags.length ? `
                        <div class="tag-list">
                            ${item.tags.map((tag) => `<span class="tag">${pick(tag, lang)}</span>`).join('')}
                        </div>
                    ` : ''}
                    </details>
                    ${item.links.length ? `
                        <div class="tag-list achievement-actions">
                            ${item.links.map((link) => `<a class="action-button" href="${link.href}" target="_blank" rel="noreferrer">${pick(link.label, lang)}</a>`).join('')}
                        </div>
                    ` : ''}
                </div>
            </article>
        `).join('');
    }

    function renderResultRepositories(lang = currentLang()) {
        const target = document.getElementById('result-repository-list');
        if (!target) return;
        target.innerHTML = RESULT_REPOSITORIES.map((repository) => `
            <a class="result-repository-card ${repository.team?.length ? 'has-team' : 'no-team'}" href="${repository.repository}" target="_blank" rel="noreferrer" aria-label="${repository.name} · ${repository.repositoryName}">
                <div class="result-repository-content">
                <div class="result-repository-source"><span>vLLM-HUST /</span><strong>${repository.repositoryName}</strong></div>
                    <div class="result-repository-title">
                        <h3>${repository.name}</h3>
                        <span>${pick(repository.publication, lang)}</span>
                    </div>
                    <p>${pick(repository.summary, lang)}</p>
                    <div class="tag-list result-repository-capabilities">
                        <span class="tag">${ui(lang).artifactLabel} · ${pick(repository.artifact, lang)}</span>
                        <span class="tag">${ui(lang).boundaryLabel} · ${pick(repository.boundary, lang)}</span>
                        <span class="tag">${ui(lang).provingGroundLabel} · ${pick(repository.provingGround, lang)}</span>
                    </div>
                </div>
                ${repository.team?.length ? `
                    <div class="result-repository-team">
                        <span class="result-repository-team-kicker">${ui(lang).teamLabel}</span>
                        <div class="result-repository-team-list">
                            ${repository.team.map((member) => `
                                <div class="result-repository-team-row">
                                    <span>${pick(member.role, lang)}</span>
                                    <strong>${pick(member.names, lang)}</strong>
                                </div>
                            `).join('')}
                        </div>
                    </div>
                ` : ''}
                <span class="result-repository-link">${ui(lang).repositoryLabel}<strong aria-hidden="true">↗</strong></span>
            </a>
        `).join('');
    }

    // A separate check of the listed vLLM and Ascend requests only. The complete
    // repository snapshot above keeps its own timestamp and inclusion rules.
    const FOLLOWUP_VERIFIED_AT = UPSTREAM_VERIFIED_AT;
    const FOLLOWUP_NOTES = {
        12316: {
            device: true,
            review: '3607816274',
            requested: '8297627448',
            gate: '8286555851',
            run: '53240887973',
            job: 'PR CI',
            zh: '导入 Python 扩展时自动注册包内算子目录，保留已有非空配置和默认厂商顺序。',
            en: 'Register the packaged vendor on Python extension import, retaining nonempty user settings and default vendor order.',
            ciZh: '基础 CI 通过。vLLM 49130c54 的 CPU 测试通过 32,040 项，跳过 32 项。v0.36.0 通过 31,951 项，跳过 109 项。合并检查仍待维护者授权 NPU 精度测试及代码负责人批准。',
            ciEn: 'Basic CI passed. CPU suites passed 32,040 tests with 32 skipped on vLLM 49130c54 and 31,951 with 109 skipped on v0.36.0. Merging requires maintainer authorization for NPU precision CI and approval from code owners.',
        },
        12342: {
            review: '4660692105',
            replied: '5117829622',
            requested: '8286556434',
            gate: '8286530294',
            run: '53172255806',
            job: 'PR CI',
            zh: '已回复人工评审。主线已一并处理三个开关，删除旧的单开关修复。新增回归用例从驱动端配置重建工作进程配置，检查图模式、静态内核、超级内核和独立融合选项。',
            en: 'Replied to the reviewer and dropped the single-flag override. Main already updates the three flags together. A regression test reconstructs the worker configuration and checks graph, static-kernel, super-kernel and independent fusion settings.',
            ciZh: '重整提交后，选测通过。vLLM 49130c54 和 v0.36.0 两套 CPU 测试各通过 218 项，ci-gate 已通过。尚未合入。',
            ciEn: 'Test selection passed after rebasing. Both vLLM 49130c54 and v0.36.0 passed 218 CPU tests each. The ci-gate passed. The PR remains open.',
        },
        15543: {
            device: true,
            replaced: '16767',
            review: '3911086625',
            requested: '8287098838',
            gate: '8286540739',
            run: '53175457393',
            job: 'PR CI',
            zh: '接续 #16767，区分 Triton 本身无法加载、缺少 Gluon 和 Gluon 内部依赖故障。首次 CPU 选测暴露了模拟运行时缺失 jit 的问题，已复现并修复。5 项隔离导入测试通过。',
            en: 'Building on #16767, this separates an unavailable Triton runtime, absent Gluon and errors inside installed Gluon. CPU CI exposed a missing jit submodule in the mocked runtime. We reproduced the error and fixed it. Five isolated import tests passed.',
            ciZh: '基础 CI 通过。vLLM 49130c54 与 v0.36.0 分别通过 32,047 和 31,958 项 CPU 测试。合并检查未通过，待维护者授权 NPU 精度测试及代码负责人批准。',
            ciEn: 'Basic CI passed. The vLLM 49130c54 and v0.36.0 CPU suites passed 32,047 and 31,958 tests respectively. The merge gate still requires authorization for NPU precision tests and code owner approval.',
        },
        15544: {
            device: true,
            review: '3911070156',
            requested: '8286559281',
            gate: '8286522397',
            run: '53172274040',
            job: 'PR CI',
            zh: '按评审意见同时修正 CMake 的 Torch 路径和版本探测。默认区域设置下两项测试通过。Windows 中文路径强制 PYTHONUTF8=1 时仍有编码错配。',
            en: 'Both CMake probes now discover Torch without importing it. Two tests passed with the default locale. Forcing PYTHONUTF8=1 on a non-ASCII Windows path still causes an encoding mismatch.',
            ciZh: '基础 CI 通过。vLLM 49130c54 与 v0.36.0 分别通过 32,042 和 31,953 项 CPU 测试。合并检查未通过，待维护者授权 NPU 精度测试及代码负责人批准。',
            ciEn: 'Basic CI passed. The vLLM 49130c54 and v0.36.0 CPU suites passed 32,042 and 31,953 tests respectively. The merge gate still requires authorization for NPU precision tests and code owner approval.',
        },
        29416: {
            replied: '5117829328',
            requested: '8286400084',
            run: '53171345487',
            job: 'E2E',
            zh: '维护分支 releases/v0.30.0 的 MRV1 串行 MTP2 正确性修复。此前在 54fe3820 上核验了补丁，源码和测试文件均与本 PR 一致。CPU 隔离复核通过，拒绝 2、1、0 个位置时下一步长度分别为 1383、1384、1385，越界重置为 1。',
            en: 'Serial MTP2 correctness backport for releases/v0.30.0 (MRV1). Previously tested on 54fe3820 with both files matching the PR. The isolated CPU check returned 1383, 1384 and 1385 after two, one and zero rejections. Overflow reset the length to 1.',
            ciZh: 'DCO 通过，无合并冲突。上游机器人已受理 CI 请求。新 E2E 与镜像工作流均为 action_required，尚无作业启动。本轮未重跑 NPU。',
            ciEn: 'DCO passed. No merge conflicts. The bot accepted the CI request. The new E2E and image workflows both report action_required with no jobs started. No new NPU run.',
        },
        49500: {
            run: '53168217445',
            job: 'PR title',
            zh: '将跳过重复容量检查的条件收窄至普通全注意力、当前步覆盖完整序列且两处预留量相等。保留推测解码预留不同、分块预填充和混合缓存组的检查。前缀缓存测试 326 项通过，2 项符合上游预期失败。',
            en: 'Skips a duplicate capacity check only for plain full attention, complete sequence coverage and matching token reserves. Unequal decode reserves, chunked prefill and hybrid groups retain the check. Prefix caching tests had 326 passes and two expected failures.',
            ciZh: '已回复长期无更新提醒，stale 标签仍在。合并冲突已解决，DCO 通过。pre-commit 和 PR title 显示 action_required，尚未启动作业。',
            ciEn: 'Replied to the stale notice. The stale label remains. Merge conflict resolved and DCO passed. The pre-commit and PR title workflows report action_required with no jobs started.',
        },
        49504: {
            run: '53168299576',
            job: 'PR title',
            zh: '仅缓存重复的 Guidance 语法序列化结果。每次编译独立创建匹配器，限制缓存规模并绕过大输入。8 项 Guidance 测试通过。',
            en: 'Caches repeated Guidance grammar serialization only. Each compilation creates its own matcher. Large inputs bypass the bounded cache. Eight selected Guidance tests passed.',
            ciZh: '合并冲突已解决，DCO 通过。pre-commit 和 PR title 显示 action_required，尚未启动作业。',
            ciEn: 'Merge conflict resolved and DCO passed. The pre-commit and PR title workflows report action_required with no jobs started.',
        },
    };

    const followups = UPSTREAM_PULL_REQUESTS.filter(pr =>
        ['vLLM', 'vLLM-Ascend'].includes(pr.repository) &&
        ['open', 'draft'].includes(pr.status) && FOLLOWUP_NOTES[pr.number]
    ).sort((a, b) => Number(b.number === 29416) - Number(a.number === 29416) ||
        b.updatedAt.localeCompare(a.updatedAt));
    let followupFilter = 'all';

    function renderFollowup(lang = currentLang()) {
        const panel = document.getElementById('upstream-followup');
        if (!panel) return;
        const zh = lang === 'zh';
        const stamp = value => `<time datetime="${value}">${value.slice(0, 16).replace('T', ' ')} UTC</time>`;
        const link = (href, text) => `<a href="${href}" target="_blank" rel="noreferrer">${text} ↗</a>`;
        // Keep the tested v9.1.0 artifact pinned independently of the upstream source revision.
        const opbaseReport = 'https://github.com/vLLM-HUST/llm-workloads-and-benchmarks/blob/a0ee082b7cae3d6e34e84488298d1f836f25a872/reports/ascend-op-startup-20270102';
        const labels = zh
            ? { all: '全部', open: '开放非草稿', draft: '草稿', conflict: '有合并冲突' }
            : { all: 'All', open: 'Open, non-draft', draft: 'Drafts', conflict: 'Merge conflicts' };
        const matches = (pr, filter) => filter === 'all' || pr.status === filter ||
            (filter === 'conflict' && FOLLOWUP_NOTES[pr.number].conflict);
        const active = panel.querySelector('details[open]')?.id;
        const current = followups.find(pr => '#followup-' + pr.number === location.hash);
        if (current && !matches(current, followupFilter)) followupFilter = 'all';
        const rows = followups.filter(pr => matches(pr, followupFilter));
        const selected = current || rows.find(pr => 'followup-' + pr.number === active) || rows[0];
        const filters = Object.entries(labels).filter(([key]) =>
            key === 'all' || followups.some(pr => matches(pr, key))
        ).map(([key, label]) =>
            `<button type="button" data-filter="${key}" aria-controls="followup-list" aria-pressed="${key === followupFilter}">${label} · ${followups.filter(pr => matches(pr, key)).length}</button>`
        ).join('');
        const review = pr => `
            <p>${zh ? '已回复自动评审。更深的推测解码会在多个步骤间传递元数据，需逐步核验长度与掩码。本次只修复串行 MTP2，同步回读仍会影响吞吐。待维护者确认回移并批准工作流。' : 'We replied to automated review. Greater depths carry metadata across steps and need per-step checks of lengths and masks. The fix stays at serial MTP2. Synchronous readback still costs throughput. Backport and workflow approvals are pending.'}</p>
            ${link(pr.href + '#discussion_r5094561300', zh ? '自动评审意见' : 'Automated review')}
            ${link('https://github.com/vllm-project/vllm-ascend/actions/runs/53171345514', zh ? '镜像构建' : 'Image build')}`;
        const entry = pr => {
            const item = FOLLOWUP_NOTES[pr.number];
            const id = 'followup-' + pr.number;
            const status = pr.status === 'draft' ? ui(lang).draftStatus
                : pr.number === 29416 ? (zh ? '开放待评审 · 非草稿' : 'Open for review · Non-draft') : ui(lang).openStatus;
            return `
                <details name="followup" id="${id}" data-status="${pr.status}" ${pr === selected ? 'open' : ''}>
                    <summary>
                        <span>${pr.repository} #${pr.number}</span>
                        <strong>${status}${item.conflict ? (zh ? ' · 有冲突' : ' · Conflict') : ''}</strong>
                        <code>${pr.headSha}</code>
                        ${stamp(pr.updatedAt)}
                    </summary>
                    <div class="followup-body">
                        ${link(pr.href, pr.title)}
                        <p>${item.conflict ? (zh ? 'GitHub 仍显示冲突。' : 'GitHub reports conflicts. ') : ''}${pick(item, lang)}</p>
                        ${item.conflict ? link(pr.href + '#issuecomment-' + item.conflict, zh ? '冲突提示' : 'Conflict notice') : ''}
                        ${pr.number === 29416 ? review(pr) : ''}
                        <p class="followup-ci">${zh ? item.ciZh : item.ciEn}</p>
                        ${item.device ? `<a href="#device-${pr.number}">${zh ? '实机验证前后对照' : 'Before and after on Ascend'} ↓</a>` : ''}
                        ${pr.number === 12316 ? `<a href="#op-registration-12316">${zh ? 'EZ1009 补充验证' : 'EZ1009 follow-up'} ↓</a>` : ''}
                        ${pr.number === 12316 ? `<a href="#op-startup-12316">${zh ? '启动开销实测' : 'Startup measurements'} ↓</a>` : ''}
                        ${pr.number === 12316 ? `<a href="#followup-cann-opbase">${zh ? 'CANN 索引去重跟进' : 'CANN index deduplication'} ↓</a>` : ''}
                        ${item.replied ? link(pr.href + '#discussion_r' + item.replied, zh ? '我方回复' : 'Our reply') : ''}
                        ${item.gate ? link(pr.href + '#issuecomment-' + item.gate, zh ? '合并检查' : 'Merge gate') : ''}
                        ${item.requested ? link(pr.href + '#issuecomment-' + item.requested, zh ? 'CI 请求' : 'CI request') : ''}
                        ${pr.number === 49500 ? link(pr.href + '#issuecomment-8286508732', zh ? '跟进回复' : 'Status reply') : ''}
                        ${item.run ? link(pr.href.split('/pull/')[0] + '/actions/runs/' + item.run, item.job) : ''}
                        ${item.review ? link(pr.href + '#discussion_r' + item.review, zh ? '评审意见' : 'Review thread') : ''}
                        ${item.replaced ? link(pr.href.split('/pull/')[0] + '/pull/' + item.replaced, (zh ? '上游变更 #' : 'Upstream change #') + item.replaced) : ''}
                        ${link(pr.href + '/checks', zh ? '全部检查' : 'All checks')}
                        <a href="#${id}">${zh ? '本条链接' : 'Permalink'}</a>
                    </div>
                </details>`;
        };
        panel.innerHTML = `
            <div class="section-head">
                <h2 id="followup-title">${zh ? '上游 PR 跟进' : 'Upstream PR follow-up'}</h2>
                <span>GitHub API · ${stamp(FOLLOWUP_VERIFIED_AT)}</span>
            </div>
            <p>${zh
                ? `本次核对官网收录的 ${followups.length} 条我方 GitHub 开放 PR。其中 ${followups.filter(pr => matches(pr, 'conflict')).length} 条有合并冲突。展开可查看评审处理、验证范围和 CI 记录。已归档仓库的 1 条开放 PR 和 3 条已关闭提案另列。另见 <a href="#followup-cann-opbase">GitCode · CANN opbase ↓</a>`
                : `This snapshot covers ${followups.length} open GitHub PRs from our team listed on this site. Merge conflicts affect ${followups.filter(pr => matches(pr, 'conflict')).length} of them. Expand for review follow-up, test scope and CI records. One open PR from an archived fork and three closed proposals are listed separately. See also <a href="#followup-cann-opbase">GitCode · CANN opbase ↓</a>`}</p>
            <div class="followup-filters" role="group" aria-label="${zh ? '按状态筛选' : 'Filter by status'}">${filters}</div>
            <div class="followup-grid">
                <div class="followup-projects">
                    <div id="followup-list">${rows.map(entry).join('')}</div>
                    <section id="followup-cann-opbase" aria-labelledby="opbase-title">
                        <header>
                            <h3 id="opbase-title">GitCode · CANN opbase</h3>
                            <strong>${zh ? '需求已认领 · PR 已提交 · CI 通过' : 'Request assigned · PR submitted · CI passed'}</strong>
                            ${stamp('2027-01-02T16:49:50Z')}
                        </header>
                        ${link('https://gitcode.com/cann/opbase/issues/872', zh ? '优化需求 #872' : 'Request #872')}
                        ${link('https://gitcode.com/cann/opbase/pull/1539', zh ? '补丁 PR #1539' : 'Pull request #1539')}
                        <p>${zh
                            ? '我们于 2027-01-02 15:46 UTC 提交需求 #872，随后认领。关联的 PR #1539 正式开放（非草稿），等待上游人工评审。GitCode 显示所有流水线均已通过（ci-pipeline-passed），API 检查通过（api-check-pass），cann-robot 已确认 CLA 签署通过（cann-cla/yes）。自动评审未发现问题。下方列出我们在提交前独立完成的验证，与上游 CI 分开记录。'
                            : 'We filed request #872 on 2027-01-02 at 15:46 UTC and later took ownership. The linked PR #1539 is open as a non-draft and awaiting human review upstream. GitCode reports that all pipelines passed (ci-pipeline-passed), the API check passed (api-check-pass) and cann-robot confirmed the CLA signature (cann-cla/yes). Automated review found no issues. The independent checks below preceded submission and are reported separately from upstream CI.'}</p>
                        <p>${zh ? 'opbase 的 v9.2.5、9.3.0 分支和主线 fdff2eb7 的源码都保留了重复读取动态索引的路径。发布说明提及 v9.3.0，但本次未找到 opbase 同名正式标签，也未验证该版本成品。' : 'Source review found the repeated index read in opbase v9.2.5, the 9.3.0 branch and main at fdff2eb7. The release notes mention v9.3.0. We found no matching release tag for opbase and did not test a 9.3.0 binary.'}</p>
                        <dl>
                            <div>
                                <dt>${zh ? '修订方案' : 'Revised approach'}</dt>
                                <dd>${zh
                                    ? '在一次扫描内复用已成功处理的 JSON，保留每次登记和原有顺序。'
                                    : 'Reuse successfully processed JSON within one scan and keep every registration in its original order.'}</dd>
                            </div>
                            <div>
                                <dt>${zh ? '主线单测' : 'Main branch tests'}</dt>
                                <dd>${zh
                                    ? '新增 7 项均通过。原有 1,357 项结果不变，两版各有 3 项 Profiling 属性测试失败、3 项跳过。测试使用 9.1 SDK 和单独引入的主线 acl_rt.h。'
                                    : 'All 7 new tests passed. The 1,357 existing outcomes were unchanged, with 3 profiling attribute failures and 3 skips on each build. The test environment used the 9.1 SDK with a separate copy of acl_rt.h from main.'}</dd>
                            </div>
                            <div>
                                <dt>${zh ? '9.1.0 实机复测' : '9.1.0 device checks'}</dt>
                                <dd>${zh
                                    ? '9 组厂商选择均符合预期，39 份输出逐位一致。修订后减少了重复读取。对 12 对独立进程进行比较，启动、首次算子调用和连续调用的配对差值 95% 区间均跨零，尚不能确认稳定提速或性能等效。'
                                    : 'The revised build reduced repeated reads. All nine vendor checks selected the expected provider, and all 39 outputs matched bit for bit. Across 12 pairs of independent processes, the 95% intervals for paired differences in launch, first call and repeated calls all included zero. A consistent speedup and performance equivalence both remain unproven.'}</dd>
                            </div>
                        </dl>
                        ${link('https://gitcode.com/cann/opbase/blob/fdff2eb78d9c96c8f40017f556548750cf22ffde/src/nnopbase/individual_op/executor/indv_collector.cpp#L1269', zh ? '主线源码 fdff2eb7' : 'Source at fdff2eb7')}
                        ${link('https://github.com/vLLM-HUST/llm-workloads-and-benchmarks/tree/a60825b3ccd830e19190b582ca21fe50d4652e41/reports/cann-opbase-index-20270102', zh ? '修订补丁与复测报告' : 'Revised patch and test report')}
                        <p class="followup-ci">${zh
                            ? '旧实验在 CANN 9.1.0 上跳过了整次重复登记。若多个厂商为同一算子配置不同的 simplifiedKeyMode，最后生效的模式可能改变，不再建议直接跳过登记。CANN 的去重改动未包含在 vLLM-Ascend #12316 中。'
                            : 'The earlier CANN 9.1.0 experiment skipped duplicate registrations. This can change the final simplifiedKeyMode when vendors specify different modes for the same operator. We no longer recommend skipping registration. vLLM-Ascend #12316 does not include CANN deduplication.'}</p>
                        <a href="#followup-12316">vLLM-Ascend #12316 ↑</a>
                        <a href="#op-startup-12316">${zh ? '启动开销与厂商顺序' : 'Startup cost and vendor order'} ↓</a>
                        ${link(opbaseReport + '/README.md', zh ? '9.1.0 旧实验报告' : 'Earlier 9.1.0 report')}
                        ${link(opbaseReport + '/evidence.json', zh ? '旧实验记录' : 'Earlier measurements')}
                        ${link(opbaseReport + '/probes/once.patch.source', zh ? '旧实验补丁（仅存档）' : 'Archived experimental patch')}
                        <a href="#followup-cann-opbase">${zh ? '本条链接' : 'Permalink'}</a>
                    </section>
                </div>
                <aside aria-labelledby="followup-others">
                    <h3 id="followup-others">${zh ? '其他贡献者的 PR' : 'PRs from other contributors'}</h3>
                    <p>${zh ? '以下记录仅说明我方实测和跟踪情况，单独列出，不计入我方提交。' : 'These validation and tracking notes are excluded from our submission counts.'}</p>
                    <h4>vLLM-Ascend #29128</h4>
                    <p>${zh ? 'LfWhat 提交的 MRV2 修复仍为草稿。我方在同一对设备上对照实测并向上游反馈，作者已回复。' : 'LfWhat’s MRV2 fix remains a draft. We tested it on the same device pair, reported the comparison and received a reply.'}</p>
                    ${link('https://github.com/vllm-project/vllm-ascend/pull/29128#issuecomment-8211969079', zh ? '我方实测反馈' : 'Our test report')}
                    ${link('https://github.com/vllm-project/vllm-ascend/pull/29128#issuecomment-8212538119', zh ? '作者回复' : 'Author reply')}
                    <h4>${zh ? 'Hermes · 第 53 次调用' : 'Hermes · Call #53'}</h4>
                    <p>${zh ? '两项在审补丁都能在流式回放中恢复缺结束标签的调用参数，尚未合并。我方已在 #65247 反馈验证结果并附脱敏回归用例。' : 'Both open patches recover the streamed arguments when the closing tag is missing. We shared our results and a synthetic regression test on #65247.'}</p>
                    ${link('https://github.com/vllm-project/vllm/pull/65247', 'vLLM #65247')}
                    ${link('https://github.com/vllm-project/vllm/pull/53638', 'vLLM #53638')}
                    ${link('https://github.com/vllm-project/vllm/pull/65247#issuecomment-8281824685', zh ? '我方验证评论及回归用例' : 'Our findings and regression test')}
                    <a href="./reproduce.html#hermes-followup">${zh ? '查看流式补丁对照 →' : 'Compare streaming candidates →'}</a>
                    <h4>${zh ? 'Hermes · 非流式解析' : 'Hermes · Non-streaming parsing'}</h4>
                    <p>${zh ? '另一个在审方案处理同一响应中前后两个调用的关系。单独用 CPU 回放时，前一个合法调用得以保留，缺结束标签且带尾文的第二个调用仍作为正文返回。此项单独核查，未计入流式补丁对照表。' : 'A separate open PR addresses malformed regions after valid calls. In a separate CPU replay it kept the first call and returned the unclosed second call and trailing prose as text. This check is outside the streaming comparison.'}</p>
                    ${link('https://github.com/vllm-project/vllm/pull/63375', 'vLLM #63375')}
                    ${link('https://github.com/vllm-project/vllm/blob/5e31f6bd0c0bf831dc7af2202ac15f656d168412/vllm/tool_parsers/hermes_tool_parser.py', '5e31f6bd')}
                    <h4>${zh ? 'Hermes · 完整标签之间和之后的正文' : 'Hermes · Text between and after complete calls'}</h4>
                    <p>${zh ? '用同一批生成结果回放，#51937 在逐 token 流式解析时保留了全部 24 段正文。改成两块输入后，1,896 个切点中有 58 个出现调序。叠加 #75006 后顺序全部正确。恢复非流式正文还需 #72084。这里验证的是三个在审方案的相关代码，仅做了 CPU 解析回放。' : 'With one token per step, #51937 retained all 24 spans. Two chunks reordered text at 58 of 1,896 split points. Adding the relevant #75006 change fixed every ordering error. Non-streaming recovery required #72084. These are CPU parser replays of changes under review.'}</p>
                    ${link('https://github.com/vllm-project/vllm/pull/51937', 'vLLM #51937')}
                    ${link('https://github.com/vllm-project/vllm/pull/72084', 'vLLM #72084')}
                    ${link('https://github.com/vllm-project/vllm/pull/75006', 'vLLM #75006')}
                    ${link('https://github.com/vllm-project/vllm/pull/51937#issuecomment-8283472069', zh ? '我方同卡实测与合成回归用例' : 'Our device results and synthetic regression test')}
                    <a href="./reproduce.html#hermes-content">${zh ? '查看同卡实测与分片用例 →' : 'Device results and chunk example →'}</a>
                </aside>
            </div>
            <section class="followup-history" aria-labelledby="followup-legacy">
                <h3 id="followup-legacy">${zh ? '已归档仓库的开放 PR' : 'Open PR from an archived fork'}</h3>
                <p>${link('https://github.com/vllm-project/vllm/pull/47793', 'vLLM #47793')} <code>bf59c7b5</code> · ${stamp('2026-12-12T01:39:05Z')}</p>
                <p>${zh ? '来源仓库已归档，PR 仍开放。已在主线 ed14e319 复现缺少安装元数据时误禁用 Triton，候选补丁通过 14 项隔离检查，仅本地验证。' : 'The source fork is read-only. The PR remains open. We reproduced the missing-metadata case on ed14e319. A local candidate passed 14 isolated checks and has not been pushed.'}</p>
                <p class="followup-ci">${zh ? 'DCO 通过。归档分支仍有合并冲突，pre-run-check 失败，未进入 pre-commit。' : 'DCO passed. The archived branch still conflicts. The pre-run check failed before pre-commit could run.'}</p>
                ${link('https://github.com/intellistream/vllm-hust-legacy-20260831', zh ? '只读来源仓库' : 'Read-only source fork')}
                ${link('https://github.com/vllm-project/vllm/actions/runs/30178135323', 'pre-commit')}
                <h3>${zh ? '已关闭的提案 · 未合入' : 'Closed without merging'}</h3>
                <p>${zh ? '以下提案已被上游变更取代，原分支和评审记录保留。' : 'Upstream changes superseded these proposals. Their branches and reviews are preserved.'}</p>
                <div id="followup-12344">
                    ${link('https://github.com/vllm-project/vllm-ascend/pull/12344', 'vLLM-Ascend #12344')} <code>9c942a67</code> · ${stamp('2027-01-01T17:11:40Z')}
                    <p>${zh ? '上游 #25134 在 torch-npu 2.13 原生支持后移除了旧的显存接口补丁。评审涉及的注册顺序已不适用于主线，旧版本兼容性需单独判断。' : 'Upstream #25134 removed the memory API override following native allocator support in torch-npu 2.13. The registration order reviewed here no longer applies to main. Older stacks need separate validation.'}</p>
                    ${link('https://github.com/vllm-project/vllm-ascend/pull/25134', (zh ? '上游变更 ' : 'Upstream change ') + '#25134')}
                    ${link('https://github.com/vllm-project/vllm-ascend/actions/runs/29645690772', zh ? '历史 CI' : 'Historical CI')}
                </div>
                <div id="followup-12661">
                    ${link('https://github.com/vllm-project/vllm-ascend/pull/12661', 'vLLM-Ascend #12661')} <code>786280e3</code> · ${stamp('2027-01-01T17:11:45Z')}
                    <p>${zh ? '上游 #22244 已删除 MRV1 的 EPLB 实现和对应测试。评审提到的循环随之移除，原有计时仅适用于 V1。' : 'Upstream #22244 removed the MRV1 EPLB implementation, including the loop discussed in review and its tests. The original timings apply only to V1.'}</p>
                    ${link('https://github.com/vllm-project/vllm-ascend/pull/22244', (zh ? '上游变更 ' : 'Upstream change ') + '#22244')}
                    ${link('https://github.com/vllm-project/vllm-ascend/actions/runs/29943457497', zh ? '历史 CI' : 'Historical CI')}
                </div>
                <div id="followup-15545">
                    ${link('https://github.com/vllm-project/vllm-ascend/pull/15545', 'vLLM-Ascend #15545')} <code>f23e64bc</code> · ${stamp('2027-01-01T17:11:33Z')}
                    <p>${zh ? '上游 #23815 已在昇腾图编译期间关闭本地和远程 AOTAutograd 缓存，覆盖了同一断言故障。旧方案还会关闭额外缓存开关，未叠加。' : 'Upstream #23815 addresses the same assertion by disabling local and remote AOTAutograd caches during Ascend graph compilation. The broader cache overrides in this proposal were not reapplied.'}</p>
                    ${link('https://github.com/vllm-project/vllm-ascend/pull/23815', (zh ? '上游变更 ' : 'Upstream change ') + '#23815')}
                    ${link('https://github.com/vllm-project/vllm-ascend/actions/runs/33595921589', zh ? '历史 CI' : 'Historical CI')}
                </div>
            </section>`;
        panel.querySelectorAll('button[data-filter]').forEach(button => {
            button.addEventListener('click', () => {
                followupFilter = button.dataset.filter;
                if (location.hash.startsWith('#followup-')) history.replaceState(history.state, '', '#upstream-followup');
                renderFollowup(lang);
                panel.querySelector(`[data-filter="${followupFilter}"]`).focus({ preventScroll: true });
            });
        });
    }

    function revealFollowup() {
        const pr = followups.find(item => '#followup-' + item.number === location.hash);
        if (/^#followup-(?:legacy|15545|12344|12661|cann-opbase)$/.test(location.hash)) {
            document.getElementById(location.hash.slice(1))?.scrollIntoView({ block: 'start' });
            return;
        }
        if (!pr && location.hash !== '#upstream-followup') return;
        const id = pr ? 'followup-' + pr.number : 'upstream-followup';
        if (!document.getElementById(id)) renderFollowup();
        const target = document.getElementById(id);
        if (!target) return;
        if (pr) target.open = true;
        target.scrollIntoView({ block: 'start' });
    }

    function renderUpstreamPRs(lang = currentLang()) {
        const target = document.getElementById('upstream-repository-browser');
        if (!target) return;
        const verified = document.getElementById('upstream-pr-verified');
        const verifiedDate = new Intl.DateTimeFormat(lang === 'zh' ? 'zh-CN' : 'en', {
            dateStyle: 'medium',
            timeStyle: 'short',
            timeZone: 'UTC',
        }).format(new Date(UPSTREAM_VERIFIED_AT));
        if (verified) verified.textContent = ui(lang).verifiedAt(verifiedDate);
        const repositories = UPSTREAM_REPOSITORIES.map((repository) => ({
            ...repository,
            pullRequests: UPSTREAM_PULL_REQUESTS.filter((pullRequest) => pullRequest.repository === repository.name),
        })).filter((repository) => repository.pullRequests.length > 0);
        const activeRepository = repositories.find((repository) => repository.id === expandedUpstreamRepository);

        const renderPullRequests = (repository) => repository.pullRequests.map((pullRequest) => {
            const statusLabels = {
                draft: ui(lang).draftStatus,
                'needs-label': ui(lang).needsLabelStatus,
                'review-requested': ui(lang).reviewRequestedStatus,
                'ready-evidence': ui(lang).readyEvidenceStatus,
                'evidence-pending': ui(lang).evidencePendingStatus,
                'ci-retry': ui(lang).ciRetryStatus,
                merged: ui(lang).mergedStatus,
                open: ui(lang).openStatus,
                closed: ui(lang).closedStatus,
                'ready-to-submit': ui(lang).readyToSubmitStatus,
            };
            const status = statusLabels[pullRequest.status] || ui(lang).openStatus;
            const updatedDate = new Intl.DateTimeFormat(lang === 'zh' ? 'zh-CN' : 'en', {
                dateStyle: 'medium',
                timeZone: 'UTC',
            }).format(new Date(pullRequest.updatedAt));
            const source = pullRequest.headSha
                ? `${pullRequest.headRepository}@${pullRequest.headSha}`
                : pullRequest.headRepository;
            return `
                <a class="upstream-pr-row" href="${pullRequest.href}" target="_blank" rel="noreferrer">
                    <span class="upstream-pr-number">#${pullRequest.number}</span>
                    <span class="upstream-pr-copy">
                        <span class="upstream-pr-title">${pullRequest.title}</span>
                        <small>${ui(lang).pullRequestMeta(pullRequest.author, updatedDate, source)}</small>
                        ${pullRequest.checkSummary ? `<small>${pullRequest.checkSummary[lang]}</small>` : ''}
                    </span>
                    <strong data-status="${pullRequest.status || 'open'}">${status}</strong>
                    <span class="upstream-pr-link" aria-hidden="true">↗</span>
                </a>
            `;
        }).join('');

        target.innerHTML = `
            <div class="upstream-repository-grid">
                ${repositories.map((repository) => {
                    const isExpanded = repository.id === expandedUpstreamRepository;
                    const label = isExpanded ? ui(lang).collapseRepository(repository.name) : ui(lang).expandRepository(repository.name);
                    return `
                        <button id="upstream-repository-${repository.id}" class="upstream-repository-card ${isExpanded ? 'is-active' : ''}" type="button" data-repository="${repository.id}" aria-expanded="${isExpanded}" aria-controls="upstream-pr-details" aria-label="${label}">
                            <span class="upstream-repository-owner">${repository.owner} /</span>
                            <strong>${repository.name}</strong>
                            <span class="upstream-repository-count">${ui(lang).pullRequestCount(repository.pullRequests.length)}</span>
                            <span class="upstream-repository-chevron" aria-hidden="true">⌄</span>
                        </button>
                    `;
                }).join('')}
            </div>
            <div id="upstream-pr-details" class="upstream-pr-details" role="region" ${activeRepository ? `aria-labelledby="upstream-repository-${activeRepository.id}"` : 'hidden'}>
                ${activeRepository ? `
                    <div class="upstream-pr-details-head">
                        <strong>${activeRepository.name}</strong>
                        <a href="${activeRepository.href}" target="_blank" rel="noreferrer">${ui(lang).repositoryLink}<span aria-hidden="true">↗</span></a>
                    </div>
                    <div class="upstream-pr-list">${renderPullRequests(activeRepository)}</div>
                ` : ''}
            </div>
        `;

        target.querySelectorAll('.upstream-repository-card').forEach((button) => {
            button.addEventListener('click', () => {
                const repositoryId = button.dataset.repository;
                expandedUpstreamRepository = expandedUpstreamRepository === repositoryId ? null : repositoryId;
                renderUpstreamPRs(lang);
                document.getElementById(`upstream-repository-${repositoryId}`)?.focus({ preventScroll: true });
            });
        });
    }

    function renderDynamic(lang = currentLang()) {
        renderResultRepositories(lang);
        renderFollowup(lang);
        renderUpstreamPRs(lang);
        renderTimeline(lang);
    }

    function revealRepository() {
        const selected = UPSTREAM_REPOSITORIES.find(({ id }) => location.hash === '#upstream-repository-' + id);
        if (!selected || !UPSTREAM_PULL_REQUESTS.some((item) => item.repository === selected.name)) return;
        expandedUpstreamRepository = selected.id;
        renderUpstreamPRs();
        document.getElementById('upstream-repository-' + selected.id)?.scrollIntoView({ block: 'center' });
    }

    window.addEventListener('hashchange', revealFollowup);
    // Reapply the fragment after the browser restores scroll on a reload.
    window.addEventListener('load', () => requestAnimationFrame(revealFollowup));
    window.addEventListener('hashchange', revealRepository);
    window.addEventListener('load', revealRepository);

    function bindTimelineFilters() {
        document.querySelectorAll('.achievement-filter-button').forEach((button) => {
            button.addEventListener('click', () => {
                activeAchievementFilter = button.dataset.achievementFilter || 'all';
                renderTimeline();
            });
        });
    }

    function init() {
        const loading = document.getElementById('achievements-loading');
        const content = document.getElementById('achievements-content');
        const error = document.getElementById('achievements-error');
        try {
            renderDynamic();
            if (loading) loading.style.display = 'none';
            if (error) error.style.display = 'none';
            if (content) content.style.display = 'block';
        } catch (err) {
            console.error('[achievements] failed:', err);
            if (loading) loading.style.display = 'none';
            if (content) content.style.display = 'none';
            if (error) error.style.display = 'block';
        }
    }

    bindTimelineFilters();
    document.addEventListener('DOMContentLoaded', init);
    window.addEventListener('vllm-hust:langchange', (event) => {
        renderDynamic(event.detail?.lang || currentLang());
        if (location.hash === '#followup-cann-opbase') revealFollowup();
    });
})();
