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
    const UPSTREAM_VERIFIED_AT = '2026-09-04T02:21:03Z';
    const UPSTREAM_PULL_REQUESTS = [
        { repository: 'vLLM', number: 49035, title: 'fix: handle missing parent modules in _has_module', status: 'open', author: 'ShuhaoZhangTony', updatedAt: '2026-07-25T22:52:38Z', headRepository: 'ShuhaoZhangTony/vllm', href: 'https://github.com/vllm-project/vllm/pull/49035' },
        { repository: 'vLLM-Ascend', number: 12316, title: '[BugFix] Fix packaged custom opapi lookup', status: 'draft', author: 'ShuhaoZhangTony', updatedAt: '2026-07-22T09:35:02Z', headRepository: 'ShuhaoZhangTony/vllm-ascend', href: 'https://github.com/vllm-project/vllm-ascend/pull/12316' },
        { repository: 'vLLM-Ascend', number: 12317, title: '[Performance][Worker] Reuse DP metadata sync buffers', status: 'open', author: 'ShuhaoZhangTony', updatedAt: '2026-08-29T01:43:39Z', headRepository: 'ShuhaoZhangTony/vllm-ascend', href: 'https://github.com/vllm-project/vllm-ascend/pull/12317' },
        { repository: 'vLLM-Ascend', number: 12342, title: '[BugFix] Persist enable_npugraph_ex override for worker processes', status: 'open', author: 'ShuhaoZhangTony', updatedAt: '2026-08-05T04:34:03Z', headRepository: 'ShuhaoZhangTony/vllm-ascend', href: 'https://github.com/vllm-project/vllm-ascend/pull/12342' },
        { repository: 'vLLM-Ascend', number: 12343, title: '[Ops][BugFix] Fix Qwen2 compiled-path outputs on Ascend', status: 'draft', author: 'ShuhaoZhangTony', updatedAt: '2026-08-12T06:19:46Z', headRepository: 'ShuhaoZhangTony/vllm-ascend', href: 'https://github.com/vllm-project/vllm-ascend/pull/12343' },
        { repository: 'vLLM-Ascend', number: 12344, title: '[Ops][BugFix] Fix NPU memory profiling on Python 3.12', status: 'open', author: 'ShuhaoZhangTony', updatedAt: '2026-07-22T09:34:58Z', headRepository: 'ShuhaoZhangTony/vllm-ascend', href: 'https://github.com/vllm-project/vllm-ascend/pull/12344' },
        {
            repository: 'vLLM-Ascend',
            number: 15543,
            title: '[BugFix] Preserve native Triton Gluon on Triton 3.6+',
            status: 'open',
            author: 'ShuhaoZhangTony',
            updatedAt: '2026-09-04T02:20:59Z',
            headRepository: 'vLLM-HUST/vllm-ascend-hust',
            headSha: '980b1c83',
            checkSummary: {
                en: 'Open and mergeable · pre-commit and DCO passed · selected tests await the maintainer-only ready-precise label',
                zh: '正式开放且可合并 · pre-commit 与 DCO 已通过 · 选定测试等待仅维护者可添加的 ready-precise 标签',
            },
            href: 'https://github.com/vllm-project/vllm-ascend/pull/15543',
        },
        {
            repository: 'vLLM-Ascend',
            number: 15544,
            title: '[CI] Read Torch version from package metadata',
            status: 'open',
            author: 'ShuhaoZhangTony',
            updatedAt: '2026-09-04T02:21:01Z',
            headRepository: 'vLLM-HUST/vllm-ascend-hust',
            headSha: '671a2f2f',
            checkSummary: {
                en: 'Open and mergeable · pre-commit and DCO passed · selected tests await the maintainer-only ready-precise label',
                zh: '正式开放且可合并 · pre-commit 与 DCO 已通过 · 选定测试等待仅维护者可添加的 ready-precise 标签',
            },
            href: 'https://github.com/vllm-project/vllm-ascend/pull/15544',
        },
        {
            repository: 'vLLM-Ascend',
            number: 15545,
            title: '[BugFix] Scope PyTorch AOT cache override to npugraph_ex',
            status: 'open',
            author: 'ShuhaoZhangTony',
            updatedAt: '2026-09-04T02:21:03Z',
            headRepository: 'vLLM-HUST/vllm-ascend-hust',
            headSha: 'f23e64bc',
            checkSummary: {
                en: 'Open and mergeable · pre-commit and DCO passed · selected tests await the maintainer-only ready-precise label',
                zh: '正式开放且可合并 · pre-commit 与 DCO 已通过 · 选定测试等待仅维护者可添加的 ready-precise 标签',
            },
            href: 'https://github.com/vllm-project/vllm-ascend/pull/15545',
        },
        {
            repository: 'vLLM-Ascend',
            number: 15585,
            title: '[Bugfix] Support standardized KV-cache layouts on current vLLM main',
            status: 'needs-label',
            author: 'ShuhaoZhangTony',
            updatedAt: '2026-09-02T13:33:50Z',
            headRepository: 'ShuhaoZhangTony/vllm-ascend',
            headSha: '58741b32',
            checkSummary: {
                en: 'Open · pre-commit and Python 3.10–3.12 mypy passed · awaiting maintainer ready-precise label',
                zh: '正式开放 · pre-commit 与 Python 3.10–3.12 mypy 已通过 · 等待维护者添加 ready-precise 标签',
            },
            href: 'https://github.com/vllm-project/vllm-ascend/pull/15585',
        },
        { repository: 'Triton-Ascend', number: 918, title: '[runtime](fix) skip missing backend entry points', status: 'open', author: 'ShuhaoZhangTony', updatedAt: '2026-07-21T11:40:49Z', headRepository: 'vLLM-HUST/triton-ascend-hust', href: 'https://github.com/triton-lang/triton-ascend/pull/918' },
        { repository: 'Triton-Ascend', number: 919, title: '[ascend](fix) disambiguate dependent getDefiningOp calls', status: 'open', author: 'ShuhaoZhangTony', updatedAt: '2026-07-21T11:40:51Z', headRepository: 'vLLM-HUST/triton-ascend-hust', href: 'https://github.com/triton-lang/triton-ascend/pull/919' },
        { repository: 'Triton-Ascend', number: 920, title: '[ascend](fix) allow MemAccOp factory specializations', status: 'open', author: 'ShuhaoZhangTony', updatedAt: '2026-07-21T11:40:52Z', headRepository: 'vLLM-HUST/triton-ascend-hust', href: 'https://github.com/triton-lang/triton-ascend/pull/920' },
        { repository: 'Triton-Ascend', number: 922, title: '[build](fix) fix Python module build dependencies', status: 'open', author: 'ShuhaoZhangTony', updatedAt: '2026-07-21T11:40:54Z', headRepository: 'vLLM-HUST/triton-ascend-hust', href: 'https://github.com/triton-lang/triton-ascend/pull/922' },
        { repository: 'Triton-Ascend', number: 923, title: '[tools](fix) trim optional dialect registrations', status: 'open', author: 'ShuhaoZhangTony', updatedAt: '2026-07-21T11:40:56Z', headRepository: 'vLLM-HUST/triton-ascend-hust', href: 'https://github.com/triton-lang/triton-ascend/pull/923' },
        { repository: 'Qwen Code', number: 5185, title: 'fix(plan-gate): isolate gate agent AbortSignal from parent signal chain', status: 'merged', author: 'CubeLander', updatedAt: '2026-06-18T23:37:50Z', mergedAt: '2026-06-18T23:37:50Z', href: 'https://github.com/QwenLM/qwen-code/pull/5185' },
        { repository: 'Qwen Code', number: 7701, title: 'fix(cli): align inline math recognition', status: 'merged', author: 'CubeLander', updatedAt: '2026-07-28T18:16:14Z', mergedAt: '2026-07-25T08:30:50Z', href: 'https://github.com/QwenLM/qwen-code/pull/7701' },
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
            verifiedAt: (date) => `GitHub API verified ${date}`,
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
            verifiedAt: (date) => `GitHub API 核验于 ${date}`,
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
        }));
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
                ? `${pullRequest.headRepository}@${pullRequest.headSha.slice(0, 9)}`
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
        renderUpstreamPRs(lang);
        renderTimeline(lang);
    }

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
