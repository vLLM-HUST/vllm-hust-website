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
    const UPSTREAM_VERIFIED_AT = '2026-12-31T10:39:00Z';
    const UPSTREAM_PULL_REQUESTS = [
        {
            repository: 'vLLM',
            number: 49504,
            title: 'perf(structured-output): cache Guidance grammar serialization',
            status: 'open',
            author: 'ShuhaoZhangTony',
            updatedAt: '2026-10-08T17:33:37Z',
            headRepository: 'ShuhaoZhangTony/vllm',
            headSha: '8e15432e',
            href: 'https://github.com/vllm-project/vllm/pull/49504',
        },
        {
            repository: 'vLLM',
            number: 49500,
            title: '[Performance] Skip redundant full-fit admission pass',
            status: 'open',
            author: 'ShuhaoZhangTony',
            updatedAt: '2026-12-13T01:38:41Z',
            headRepository: 'ShuhaoZhangTony/vllm',
            headSha: '009f05a8',
            href: 'https://github.com/vllm-project/vllm/pull/49500',
        },
        {
            repository: 'vLLM-Ascend',
            number: 29416,
            title: '[BugFix][SpecDecode][v0.30.0] Exclude rejected positions from serial MTP2 host KV lengths',
            status: 'open',
            author: 'ShuhaoZhangTony',
            updatedAt: '2026-12-30T09:35:08Z',
            headRepository: 'ShuhaoZhangTony/vllm-ascend',
            headSha: '5fa62af3',
            href: 'https://github.com/vllm-project/vllm-ascend/pull/29416',
        },
        {
            repository: 'vLLM-Ascend',
            number: 15545,
            title: '[BugFix] Scope PyTorch AOT cache override to npugraph_ex',
            status: 'open',
            author: 'ShuhaoZhangTony',
            updatedAt: '2026-12-26T07:57:05Z',
            headRepository: 'vLLM-HUST/vllm-ascend-hust',
            headSha: 'f23e64bc',
            href: 'https://github.com/vllm-project/vllm-ascend/pull/15545',
        },
        {
            repository: 'vLLM-Ascend',
            number: 15544,
            title: '[CI] Read Torch version from package metadata',
            status: 'open',
            author: 'ShuhaoZhangTony',
            updatedAt: '2026-12-26T07:57:06Z',
            headRepository: 'vLLM-HUST/vllm-ascend-hust',
            headSha: '671a2f2f',
            href: 'https://github.com/vllm-project/vllm-ascend/pull/15544',
        },
        {
            repository: 'vLLM-Ascend',
            number: 15543,
            title: '[BugFix] Preserve native Triton Gluon on Triton 3.6+',
            status: 'open',
            author: 'ShuhaoZhangTony',
            updatedAt: '2026-12-26T07:57:06Z',
            headRepository: 'vLLM-HUST/vllm-ascend-hust',
            headSha: '980b1c83',
            href: 'https://github.com/vllm-project/vllm-ascend/pull/15543',
        },
        {
            repository: 'vLLM-Ascend',
            number: 12661,
            title: '[Performance] Optimize EPLB expert update planning',
            status: 'draft',
            author: 'ShuhaoZhangTony',
            updatedAt: '2026-12-26T07:57:15Z',
            headRepository: 'ShuhaoZhangTony/vllm-ascend',
            headSha: '786280e3',
            href: 'https://github.com/vllm-project/vllm-ascend/pull/12661',
        },
        {
            repository: 'vLLM-Ascend',
            number: 12344,
            title: '[Ops][BugFix] Fix NPU memory profiling on Python 3.12',
            status: 'open',
            author: 'ShuhaoZhangTony',
            updatedAt: '2026-12-26T07:57:16Z',
            headRepository: 'ShuhaoZhangTony/vllm-ascend',
            headSha: '9c942a67',
            href: 'https://github.com/vllm-project/vllm-ascend/pull/12344',
        },
        {
            repository: 'vLLM-Ascend',
            number: 12342,
            title: '[BugFix] Persist enable_npugraph_ex override for worker processes',
            status: 'open',
            author: 'ShuhaoZhangTony',
            updatedAt: '2026-12-26T07:57:16Z',
            headRepository: 'ShuhaoZhangTony/vllm-ascend',
            headSha: 'db67fb9e',
            href: 'https://github.com/vllm-project/vllm-ascend/pull/12342',
        },
        {
            repository: 'vLLM-Ascend',
            number: 12316,
            title: '[BugFix] Fix packaged custom opapi lookup',
            status: 'draft',
            author: 'ShuhaoZhangTony',
            updatedAt: '2026-12-26T07:57:16Z',
            headRepository: 'ShuhaoZhangTony/vllm-ascend',
            headSha: '240654cb',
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
    const FOLLOWUP_VERIFIED_AT = '2027-01-01T13:16:52Z';
    const FOLLOWUP_NOTES = {
        29416: {
            zh: '仅保留 releases/v0.30.0 维护分支的 MRV1 正确性修复。串行 MTP2 在下一步草稿计算时排除被拒绝的位置。同步回读仍可能降低吞吐。GitHub 已转为正式评审，正文中的旧草稿说明早于状态切换。',
            en: 'The releases/v0.30.0 backport keeps only the MRV1 correctness fix. Serial MTP2 excludes rejected positions on the next draft step. Synchronous readback can still reduce throughput. GitHub marks the PR ready for review despite an earlier draft note in the description.',
        },
        49504: {
            conflict: '6065513853',
            zh: '核对 Guidance 语法序列化缓存的适用范围，重跑结构化输出回归。',
            en: 'Check which Guidance grammars can share cached serialization and rerun structured output tests.',
        },
        49500: {
            conflict: '5644161536',
            zh: '上游已发出长期无更新提醒。核对调度准入逻辑是否仍有重复检查，再复测。',
            en: 'A stale notice is on file. Recheck whether admission still repeats the full-fit check before benchmarking.',
        },
        15545: {
            conflict: '7273071863',
            zh: '确认 PyTorch AOT 缓存覆盖仅作用于 npugraph_ex，复查其他图模式。',
            en: 'Verify the PyTorch AOT cache override applies only to npugraph_ex and test other graph modes.',
        },
        15544: {
            conflict: '7439481458',
            zh: '核对 CI 从包元数据读取 Torch 版本的路径，重跑构建检查。',
            en: 'Verify Torch version detection from package metadata in CI and rerun build checks.',
        },
        15543: {
            conflict: '5715181577',
            zh: '回归 Triton 3.6 及以上的原生 Gluon 导入和旧版本兼容路径。',
            en: 'Retest native Gluon imports on Triton 3.6 and later, and compatibility with older versions.',
        },
        12661: {
            conflict: '7207446823',
            zh: '复核 EPLB 专家更新计划的等价性和耗时，再决定是否转为正式评审。',
            en: 'Check the equivalence and cost of EPLB expert update plans before deciding on review readiness.',
        },
        12344: {
            conflict: '7652605824',
            zh: '在 Python 3.12 下重查 NPU 显存探测和设备接口回归。',
            en: 'Recheck NPU memory profiling and the accelerator API on Python 3.12.',
        },
        12342: {
            conflict: '5187581147',
            zh: '回应评审提出的配置冲突，核对工作进程重载时图模式与静态内核开关是否一致。',
            en: 'Address the review concern about inconsistent graph and static-kernel flags when workers reload the configuration.',
        },
        12316: {
            conflict: '5658580347',
            zh: '从安装包重查自定义 opapi 的动态库查找路径，再评估是否提交评审。',
            en: 'Retest custom opapi library lookup from the installed package before deciding on review readiness.',
        },
    };

    const followups = UPSTREAM_PULL_REQUESTS.filter(pr =>
        ['vLLM', 'vLLM-Ascend'].includes(pr.repository) &&
        ['open', 'draft'].includes(pr.status) && FOLLOWUP_NOTES[pr.number]
    ).sort((a, b) => b.updatedAt.localeCompare(a.updatedAt));
    let followupFilter = 'all';

    function renderFollowup(lang = currentLang()) {
        const panel = document.getElementById('upstream-followup');
        if (!panel) return;
        const zh = lang === 'zh';
        const stamp = value => `<time datetime="${value}">${value.slice(0, 16).replace('T', ' ')} UTC</time>`;
        const link = (href, text) => `<a href="${href}" target="_blank" rel="noreferrer">${text} ↗</a>`;
        const labels = zh
            ? { all: '全部', open: '开放非草稿', draft: '草稿', conflict: '有合并冲突' }
            : { all: 'All', open: 'Open, non-draft', draft: 'Drafts', conflict: 'Merge conflicts' };
        const matches = (pr, filter) => filter === 'all' || pr.status === filter ||
            (filter === 'conflict' && FOLLOWUP_NOTES[pr.number].conflict);
        const active = panel.querySelector('details[open]')?.id;
        const current = followups.find(pr => '#followup-' + pr.number === location.hash);
        if (current && !matches(current, followupFilter)) followupFilter = 'all';
        const rows = followups.filter(pr => matches(pr, followupFilter));
        const selected = rows.find(pr => 'followup-' + pr.number === active) || current || rows[0];
        const filters = Object.entries(labels).map(([key, label]) =>
            `<button type="button" data-filter="${key}" aria-controls="followup-list" aria-pressed="${key === followupFilter}">${label} · ${followups.filter(pr => matches(pr, key)).length}</button>`
        ).join('');
        const review = pr => `
            <p>${zh
                ? '待上游确认维护分支是否接收该修复。自动评审建议覆盖更多推测深度。目前仅验证了 MTP2。E2E 状态为 action_required，待上游处理。'
                : 'Maintainers have yet to confirm backport eligibility. Automated review suggested wider coverage. The patch remains limited to MTP2 pending validation at other depths. E2E reports action_required and needs upstream action.'}</p>
            ${link(pr.href + '#discussion_r5094561300', zh ? '自动评审意见' : 'Automated review')}
            ${link('https://github.com/vllm-project/vllm-ascend/actions/runs/52684882374', zh ? '查看 E2E' : 'E2E run')}`;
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
                        <p>${item.conflict ? (zh ? 'GitHub 报告合并冲突，需先与目标分支对齐。' : 'GitHub reports merge conflicts. Reconcile the target branch first. ') : ''}${pick(item, lang)}</p>
                        ${item.conflict ? link(pr.href + '#issuecomment-' + item.conflict, zh ? '冲突提示' : 'Conflict notice') : ''}
                        ${pr.number === 29416 ? review(pr) : ''}
                        ${pr.number === 12342 ? link(pr.href + '#discussion_r4660692105', zh ? '配置评审' : 'Configuration review') : ''}
                        ${pr.number === 49500 ? link(pr.href + '#issuecomment-7663767984', zh ? '长期无更新提醒' : 'Stale notice') : ''}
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
                ? `本次核对官网收录的 ${followups.length} 条我方开放 PR。每行列出核对时的状态、最新提交和更新时间。展开可查看 GitHub 原文和后续事项。`
                : `This snapshot covers ${followups.length} open PRs from our team listed on this site. Each row shows status, head commit and last update. Expand for GitHub sources and next steps.`}</p>
            <div class="followup-filters" role="group" aria-label="${zh ? '按状态筛选' : 'Filter by status'}">${filters}</div>
            <div class="followup-grid">
                <div id="followup-list">${rows.map(entry).join('')}</div>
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
            </div>`;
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
    window.addEventListener('load', revealFollowup);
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
    });
})();
