(() => {
  const catalog = document.querySelector("[data-plugin-catalog]");
  const status = document.querySelector("[data-plugin-status]");
  const filters = document.querySelector("[data-plugin-filters]");
  const search = document.querySelector("[data-plugin-search]");
  const modelSelect = document.querySelector("[data-plugin-model]");
  const more = document.querySelector("[data-plugin-more]");
  const currentReleaseRoot = document.querySelector("[data-current-release]");
  const workloadNavigationRoot = document.querySelector("[data-workload-navigation]");
  const phaseFilters = document.querySelector("[data-phase-filters]");
  const phaseDescription = document.querySelector("[data-phase-description]");
  const workloadFilters = document.querySelector("[data-workload-filters]");
  const workloadDescription = document.querySelector("[data-workload-description]");
  const adjacent = document.querySelector("[data-adjacent-assets]");
  const repositoryCatalog = document.querySelector("[data-repository-portfolio]");
  const repositoryStatus = document.querySelector("[data-repository-status]");
  if (!catalog || !status || !filters || !search) return;

  let registry;
  let currentRelease;
  let engineModel;
  const engineMap = document.getElementById("engine-map");
  const engineFilters = document.querySelector("[data-engine-filters]");
  const engineScopes = ["shared", "hust", "other"];
  // Engine-page links select a specific set of MODs, independently of the three host scopes.
  const distributions = ["main", "lumina", "bio"];
  const distributionFilters = document.querySelector("[data-distribution-filters]");
  const engineViews = [...engineScopes, ...distributions];
  const requestedEngine = new URLSearchParams(location.search).get("engine");
  let currentComponents = new Map();
  let performanceResults = new Map();
  let performanceData;
  let frontierData;
  let modEvidence;
  let modResultBindings;
  let modResultsByComponent = new Map();
  let selectedModel = "";
  let portfolio;
  let workshopMetadata = {};
  let workloadNavigation = { traits: {}, plugins: {} };
  let modTaxonomy = {};
  let selectedType = "extensions";
  const productIds = ['all', 'engine', 'control-plane', 'continuum'];
  const requestedProduct = new URLSearchParams(location.search).get('product');
  let selectedProduct = productIds.includes(requestedProduct) ? requestedProduct : 'all';
  let selectedEngine = ["all", "engine"].includes(selectedProduct) && engineViews.includes(requestedEngine)
    ? requestedEngine : "all";
  // Product views follow existing component identity; they do not certify host compatibility.
  const productView = item => taxonomyProfile(item).kind === 'control_plane'
    ? 'control-plane' : taxonomyProfile(item).kind === 'retired' ? 'archive' : 'engine';
  const matchesProduct = item => selectedProduct === 'all' || productView(item) === selectedProduct;
  let selectedPhase = "all";
  let selectedScenario = "all";
  const taxonomyProfile = item => modTaxonomy[item.id] || {};
  const isPerformanceCandidate = item => ["runtime_mod", "connector_mod"].includes(taxonomyProfile(item).kind);

  const language = () => document.documentElement.lang.toLowerCase().startsWith("zh") ? "zh" : "en";
  const local = (item, field) => item[`${field}_${language()}`] || item[`${field}_en`] || item[field] || "";
  const element = (tag, className = "", text = "") => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text) node.textContent = text;
    return node;
  };

  const copy = () => language() === "zh" ? {
    all: "全部",
    extensions: "全部分类",
    runtime_mod: "运行时 MOD",
    connector_mod: "连接器 MOD",
    tool_mod: "工具 MOD",
    control_plane: "控制面",
    external_system: "外部系统",
    retired: "退役归档",
    mod: "MOD",
    entries: "个项目",
    empty: "未找到匹配项，请调整或重置筛选。",
    repository: "项目仓库",
    noRepository: "无公开仓库链接",
    searchPlaceholder: "搜索 MOD、平台、仓库或制作者",
    evidence: "证据",
    ownership: "维护",
    maintainers: "原制作者",
    planes: "执行面",
    delivery: "交付",
    contracts: "版本化契约",
    surfaces: "现有接入面",
    compatibility: "兼容性",
    maintainers: "制作者",
    adaptationMaintainers: "国产化适配制作者",
    advisors: "指导老师",
    upstreamCreators: "上游制作者",
    advisorUnknown: "暂无指导老师记录",
    externalAdvisor: "校外指导",
    externalContributor: "项目外援",
    stars: "Stars",
    pullRequests: "开放 PR",
    forks: "Forks",
    publicEffect: "测试结果",
    measuredResults: "实测结果",
    retestPending: "重组后待复测",
    retestPendingCopy: "已有实测对应历史版本，当前版本待复测。",
    singleResults: "单 MOD",
    combinationResults: "组合",
    compatibilityResults: "兼容性 / 负结果",
    resultSource: "完整结果来源",
    baseline: "基线",
    quality: "质量检查",
    qualification: "适用边界",
    positive: "正向观察",
    negative: "负向观察",
    scope: "范围",
    result: "结果",
    doNotRepeat: "已排除的复测范围",
    reopenRequires: "复测条件",
    identity: "组件身份",
    capability: "能力域",
    phases: "作用阶段",
    lifecycle: "生命周期",
    evidenceState: "证据状态",
    effectSource: "查看依据",
    host: "宿主",
    versions: "适配版本",
    platforms: "平台",
    models: "模型资格",
    python: "Python",
    requirements: "前置条件",
    followup: "负责人跟进 Issue",
    details: "技术详情与实测依据",
    testReview: "测试配置与复查",
    normalizedReview: "以下为实测的基线与候选配置。",
    legacyReviewWarning: "历史记录的配置不全。下列结果适用于记录中的 token、计时和并发口径。",
    noReviewCell: "暂无统一格式的性能测试配置。",
    reviewProtocol: "性能测试口径",
    testModel: "模型",
    testEngine: "引擎",
    testHardware: "硬件",
    testTopology: "并行拓扑",
    testLimits: "容量与批处理",
    testGraph: "图模式",
    testRuntime: "运行时版本",
    testWorkload: "工作负载",
    testTiming: "计时窗口",
    testMetric: "指标口径",
    launchCommand: "启动命令",
    mtp4Example: "原生 MTP4 完整复现样例",
    allPhases: "全部阶段",
    allScenarios: "全部场景",
    phaseAxis: "生命周期阶段",
    scenarioTraits: "应用场景",
    allPhaseDescription: "按 MOD 在推理流程中的作用阶段筛选。",
    allScenarioDescription: "场景标签表示已记录的典型用例。",
    installRun: "安装 / 启动",
    boundaries: "关键边界",
    repositories: "个组织仓库",
    allModels: "全部模型",
    runtimeMods: "运行时 MOD",
    connectorMods: "连接器 MOD",
    toolMods: "工具 MOD",
    controlPlanes: "控制面",
    externalSystems: "外部系统",
    retiredItems: "孵化终止与退役归档",
    repositoryEmpty: "没有符合当前搜索条件的仓库。",
    artifacts: "规范制品",
    relation: "与运行时关系",
    successor: "后继维护仓",
    repositoryRelationship: "仓库关系",
    upstream: "官方上游",
    upstreamOwner: "上游原项目",
    projectComponents: "项目组件",
    componentRepository: "组件仓库",
    forkBadge: "上游同步 fork",
    forksTitle: "上游同步 HUST 分支系统",
    forksCopy: "这些发行分支跟随上游项目更新，维护 HUST 的引擎、后端与平台适配。"
  } : {
    all: "All",
    extensions: "All types",
    runtime_mod: "Runtime MODs",
    connector_mod: "Connector MODs",
    tool_mod: "Tool MODs",
    control_plane: "Control plane",
    external_system: "External systems",
    retired: "Retired",
    mod: "MOD",
    entries: "projects",
    empty: "No matches. Change or reset the filters.",
    repository: "Project repository",
    noRepository: "No public repository link",
    searchPlaceholder: "Search by MOD, platform or author",
    evidence: "Evidence",
    ownership: "Ownership",
    maintainers: "Original creators",
    planes: "Planes",
    delivery: "Delivery",
    contracts: "Versioned contracts",
    surfaces: "Existing surfaces",
    compatibility: "Compatibility",
    maintainers: "Creators",
    adaptationMaintainers: "Localization creators",
    advisors: "Advisors",
    upstreamCreators: "Upstream creators",
    advisorUnknown: "Advisor not listed",
    externalAdvisor: "External advisor",
    externalContributor: "External contributor",
    stars: "Stars",
    pullRequests: "Open PRs",
    forks: "Forks",
    publicEffect: "Test results",
    measuredResults: "Measured results",
    retestPending: "Fresh qualification pending",
    retestPendingCopy: "Published results cover earlier versions. The current version awaits retesting.",
    singleResults: "Single MOD",
    combinationResults: "Combinations",
    compatibilityResults: "Compatibility / negative findings",
    resultSource: "Full result source",
    baseline: "Baseline",
    quality: "Quality check",
    qualification: "Qualification boundary",
    positive: "Positive observation",
    negative: "Negative observation",
    scope: "Scope",
    result: "Result",
    doNotRepeat: "Excluded retest scope",
    reopenRequires: "Retest criteria",
    identity: "Component identity",
    capability: "Capability area",
    phases: "Execution phases",
    lifecycle: "Lifecycle",
    evidenceState: "Evidence state",
    effectSource: "View evidence",
    host: "Host",
    versions: "Versions",
    platforms: "Platforms",
    models: "Model qualification",
    python: "Python",
    requirements: "Requirements",
    followup: "Owner follow-up issue",
    details: "Technical details and evidence",
    testReview: "Test configuration & review",
    normalizedReview: "Baseline and candidate settings for the reported measurements.",
    legacyReviewWarning: "This historical result has incomplete configuration details. It applies to the recorded token, timing, and concurrency settings.",
    noReviewCell: "No standardized performance test configuration is available.",
    reviewProtocol: "Performance test methodology",
    testModel: "Model",
    testEngine: "Engine",
    testHardware: "Hardware",
    testTopology: "Parallel topology",
    testLimits: "Capacity and batching",
    testGraph: "Graph mode",
    testRuntime: "Runtime revisions",
    testWorkload: "Workload",
    testTiming: "Timing window",
    testMetric: "Metric contract",
    launchCommand: "Launch command",
    mtp4Example: "Complete native MTP4 reproduction example",
    allPhases: "All phases",
    allScenarios: "All use cases",
    phaseAxis: "Lifecycle phase",
    scenarioTraits: "Scenario / use-case fit",
    allPhaseDescription: "Filter by where a MOD operates in the inference pipeline.",
    allScenarioDescription: "Scenario tags describe documented use cases.",
    installRun: "Install / run",
    boundaries: "Key boundaries",
    repositories: "organization repositories",
    allModels: "All models",
    runtimeMods: "Runtime MODs",
    connectorMods: "Connector MODs",
    toolMods: "Tool MODs",
    controlPlanes: "Control plane",
    externalSystems: "External systems",
    retiredItems: "Incubation stopped and retired",
    repositoryEmpty: "No repositories match the current search.",
    artifacts: "Canonical artifacts",
    relation: "Runtime relation",
    successor: "Maintained successor",
    repositoryRelationship: "Repository relationship",
    upstream: "Official upstream",
    upstreamOwner: "Upstream project",
    projectComponents: "Project components",
    componentRepository: "Component repository",
    forkBadge: "Upstream-sync fork",
    forksTitle: "Upstream-synchronized HUST forks",
    forksCopy: "These repositories track official projects and carry only narrowly required HUST deltas. They are complete system or platform distributions, not plugins."
  };

  const typeLabels = {
    runtime_core: { en: "Runtime core", zh: "运行时本体" },
    platform_profile: { en: "Platform profiles", zh: "平台 profile" },
    runtime_component: { en: "Runtime components", zh: "运行时组件" },
    external_system: { en: "External systems", zh: "外部系统" },
    bridge: { en: "Bridges", zh: "Bridge / Agent" },
    tool: { en: "Engineering and evidence", zh: "工程与证据" },
    application: { en: "Applications", zh: "应用与展示" }
  };
  const taxonomyLabels = {
    kind: {
      runtime_mod: { en: "Runtime MOD", zh: "运行时 MOD" },
      connector_mod: { en: "Connector MOD", zh: "连接器 MOD" },
      tool_mod: { en: "Tool MOD", zh: "工具 MOD" },
      control_plane: { en: "Control plane", zh: "控制面" },
      external_system: { en: "External system", zh: "外部系统" },
      retired: { en: "Retired", zh: "退役归档" }
    },
    capability: {
      execution_optimization: { en: "Execution optimization", zh: "执行优化" },
      decoding: { en: "Decoding", zh: "解码机制" },
      scheduling_routing: { en: "Scheduling and routing", zh: "调度与路由" },
      kv_management: { en: "KV management", zh: "KV 管理" },
      operators_attention: { en: "Operators and attention", zh: "算子与注意力" },
      parallel_communication: { en: "Parallel communication", zh: "并行与通信" },
      observability_evaluation: { en: "Observability and evaluation", zh: "可观测与评测" },
      model_preparation: { en: "Model preparation", zh: "模型准备" },
      startup_deployment: { en: "Startup and deployment", zh: "启动与部署" },
      state_compression: { en: "State compression", zh: "状态压缩" },
      state_residency: { en: "State residency", zh: "状态驻留" },
      model_residency: { en: "Model and adapter residency", zh: "模型与适配器驻留" },
      prefill_optimization: { en: "Prefill optimization", zh: "Prefill 优化" },
      sampling: { en: "Sampling", zh: "采样" },
      request_recovery: { en: "Request recovery", zh: "请求恢复" },
      lifecycle_control: { en: "Lifecycle control", zh: "生命周期控制" },
      policy_research: { en: "Policy research", zh: "策略研究" }
    },
    phases: {
      offline_preparation: { en: "Offline preparation", zh: "离线制备" },
      service_startup: { en: "Service startup", zh: "服务启动" },
      request_admission: { en: "Request admission", zh: "请求准入" },
      prefill: { en: "Prefill", zh: "Prefill" },
      decode: { en: "Decode", zh: "Decode" },
      state_lifecycle: { en: "State lifecycle", zh: "状态生命周期" },
      service_lifecycle: { en: "Service lifecycle", zh: "服务生命周期" },
      observability: { en: "Observability", zh: "可观测" }
    },
    lifecycle: {
      implemented: { en: "Implemented", zh: "已实现" },
      implemented_restricted: { en: "Implemented · restricted", zh: "已实现 · 条件受限" },
      qualification_pending: { en: "Qualification pending", zh: "资格验证中" },
      evidence_reconciliation: { en: "Evidence reconciliation", zh: "证据对账中" },
      pending: { en: "Integration pending", zh: "接入中" },
      research: { en: "Research", zh: "研究中" },
      external: { en: "External lifecycle", zh: "外部生命周期" },
      retired: { en: "Retired", zh: "已退役" }
    },
    evidence: {
      measured_beneficial: { en: "Measured · beneficial", zh: "实测 · 有收益" },
      measured_inconclusive: { en: "Measured · inconclusive", zh: "实测 · 效果未定" },
      measured_not_beneficial: { en: "Measured · no gain in tested cell", zh: "实测 · 当前单元无收益" },
      qualified_restricted: { en: "Qualified · restricted", zh: "已验证 · 条件受限" },
      hardware_validation_pending: { en: "Hardware validation pending", zh: "硬件验证待完成" },
      runtime_effective_pending: { en: "Runtime-effective evidence pending", zh: "运行时生效证据待完成" },
      runtime_effective_functional: { en: "Runtime-effective · functional", zh: "运行时已生效 · 功能证据" },
      activation_pending: { en: "Activation pending", zh: "激活路径待完成" },
      operator_integration_pending: { en: "Operator integration pending", zh: "算子接入待完成" },
      catalog_conflict: { en: "Catalog evidence conflict", zh: "目录证据存在冲突" },
      specialized_workload: { en: "Specialized workload evidence", zh: "特殊负载证据" },
      scaffold_only: { en: "Scaffold only", zh: "仅有脚手架" },
      host_integration_pending: { en: "Host integration pending", zh: "宿主接入待完成" },
      topology_limited: { en: "Topology-limited evidence", zh: "拓扑受限证据" },
      functionally_validated: { en: "Functionally validated", zh: "功能已验证" },
      no_performance_claim: { en: "Performance unmeasured", zh: "性能待测" },
      observer_contract_pending: { en: "Observer contract pending", zh: "观察契约待完成" },
      offline_tool: { en: "Offline tool", zh: "离线工具" },
      metadata_validation_only: { en: "Metadata validation only", zh: "仅元数据校验" },
      functional_only: { en: "Functional evidence only", zh: "仅功能证据" },
      external_lifecycle: { en: "Externally operated", zh: "外部运维" },
      bridge_component: { en: "Bridge component", zh: "桥接组件" },
      integration_tested: { en: "Integration tested", zh: "集成已验证" },
      no_runtime_implementation: { en: "No runtime implementation", zh: "无运行时实现" },
      host_integration_missing: { en: "Host integration missing", zh: "缺少宿主接入" },
      no_activation_entry: { en: "No activation entry", zh: "无激活入口" },
      operator_integration_missing: { en: "Operator integration missing", zh: "缺少算子接入" },
      runtime_effective_no_causal_attribution: { en: "Runtime-effective · attribution pending", zh: "运行时已生效 · 因果归因待完成" }
    }
  };
  const taxonomyLabel = (field, value) => (
    taxonomyLabels[field]?.[value]?.[language()] || valueLabel(value)
  );
  const phaseDescriptions = {
    offline_preparation: {
      en: "Artifact preparation, conversion and validation before the service starts.",
      zh: "服务启动前的制品制备、转换和检查。"
    },
    service_startup: {
      en: "Model and adapter loading, worker initialization, and service readiness.",
      zh: "模型与适配器加载、worker 初始化及服务就绪。"
    },
    request_admission: {
      en: "Request admission, routing, queuing, throttling and recovery before execution.",
      zh: "请求执行前的准入、路由、排队、限流和恢复。"
    },
    prefill: {
      en: "Input processing and initial state creation during prefill.",
      zh: "Prefill 阶段的输入处理和初始状态构建。"
    },
    decode: {
      en: "Token generation, sampling, operators and scheduling during decode.",
      zh: "Decode 阶段的 token 生成、采样、算子和调度。"
    },
    state_lifecycle: {
      en: "Lifecycle management for KV, sessions, adapters and workflow state.",
      zh: "KV、会话、适配器和工作流状态的生命周期管理。"
    },
    service_lifecycle: {
      en: "Service suspension, wake-up, scaling, control and shutdown.",
      zh: "服务挂起、唤醒、伸缩、控制和关闭。"
    },
    observability: {
      en: "Monitoring, profiling, evaluation and cost analysis.",
      zh: "运行监测、性能分析、评测和成本估算。"
    }
  };
  const domainLabels = {
    foundation_repositories: { en: "Foundation repositories", zh: "基座仓库" },
    runtime_platform: { en: "Runtime and platform", zh: "运行时与平台" },
    kv_state_data_path: { en: "KV state and data path", zh: "KV 状态与数据路径" },
    compiler_runtime: { en: "Compiler and runtime substrate", zh: "编译器与运行时底座" },
    development_operations: { en: "Development and operations", zh: "开发与运维" },
    evidence_analysis: { en: "Evidence and analysis", zh: "评测与分析" },
    documentation_product: { en: "Documentation and product", zh: "文档与产品" },
    applications_research: { en: "Applications and research", zh: "应用与研究" }
  };
  const repositoryValueLabels = {
    completed_archive: { en: "Completed archive", zh: "已完成归档" },
    completed_archived: { en: "Completed · archived", zh: "已完成 · 已归档" },
    superseded_by_successor: {
      en: "Migrated to maintained successor",
      zh: "已迁移至后继维护仓"
    }
  };

  const isWorkshopMod = (item) => {
    const kind = taxonomyProfile(item).kind;
    return Boolean(kind) && (item.public_surface !== false || kind === "retired");
  };

  function catalogProjects() {
    const projects = new Map();
    registry.components.filter(isWorkshopMod).forEach((item) => {
      const key = item.catalog_project_id || item.id;
      if (!projects.has(key)) projects.set(key, []);
      projects.get(key).push(item);
    });
    return [...projects.entries()].map(([id, items]) => {
      const primaryId = items.find((item) => item.catalog_primary_component)
        ?.catalog_primary_component;
      const primary = items.find((item) => item.id === primaryId) || items[0];
      return { id, items, primary };
    });
  }
  function productCopy(id) {
    const zh = language() === 'zh';
    const rows = {
      engine: ['Engine', zh ? '执行优化 · KV · 图与算子' : 'Execution · KV · graphs & kernels', './engine.html'],
      'control-plane': ['Control Plane', zh ? '路由 · 准入 · 生命周期策略' : 'Routing · admission · lifecycle policies', './control-plane.html'],
      continuum: ['Continuum', zh ? '上下文 · 沙箱 · 任务恢复' : 'Context · sandboxes · task recovery', './continuum.html'],
      archive: [zh ? '历史归档' : 'Archives', zh ? '保留历史组件与原始记录' : 'Historical components and original records', null]
    };
    return rows[id];
  }

  function renderProductNavigation() {
    const root = document.querySelector('[data-product-navigation]');
    if (!root) return;
    root.replaceChildren();
    ['engine', 'control-plane', 'continuum'].forEach(id => {
      const [name] = productCopy(id);
      const card = element('div', 'mod-product-option');
      const button = element('button', '');
      button.type = 'button'; button.dataset.productFilter = id;
      button.setAttribute('aria-pressed', String(selectedProduct === id));
      button.disabled = !registry;
      button.append(element('strong', '', name));
      card.append(button);
      root.append(card);
    });
    document.querySelector('[data-product-filter="all"]').setAttribute('aria-pressed', String(selectedProduct === 'all'));
    document.querySelector('[data-product-navigation]').setAttribute('aria-label', language() === 'zh' ? '按产品浏览 MOD' : 'Browse MODs by product');
    const planned = selectedProduct === 'continuum';
    document.querySelectorAll('.plugin-controls, .workload-navigation').forEach(node => { node.hidden = planned; });
    document.querySelectorAll('.workshop-scope-note').forEach(node => { node.hidden = !['all', 'engine'].includes(selectedProduct); });
    if (modelSelect) modelSelect.closest('label').hidden = ['continuum', 'control-plane'].includes(selectedProduct);
    renderCurrentRelease();
    renderEngineMap();
  }

  const releaseCondition = EngineMods.condition;

  function engineLabels() {
    return language() === "zh"
      ? { shared: "跨引擎通用", hust: "vLLM-HUST 适配", other: "其他宿主" }
      : { shared: "Cross-engine", hust: "vLLM-HUST integrations", other: "Other hosts" };
  }

  function matchesEngine(project, scope) {
    if (scope === "all") return true;
    if (distributions.includes(scope)) {
      return project.items.some(item => engineModel.distributions[scope].has(item.id));
    }
    return engineModel.profiles.get(project.primary.id)?.family === scope;
  }

  function setEngine(scope) {
    selectedEngine = scope;
    const url = new URL(location.href);
    if (scope === "all") url.searchParams.delete("engine");
    else url.searchParams.set("engine", scope);
    const target = document.getElementById(location.hash.slice(1));
    if (catalog.contains(target) || (scope !== "bio" && target?.closest("#bio-candidates"))) url.hash = "";
    history.replaceState(null, "", url);
  }

  engineFilters.parentElement.addEventListener("click", event => {
    const button = event.target.closest("[data-engine-filter], [data-distribution-filter]");
    if (!button || !engineModel) return;
    const scope = button.dataset.engineFilter || button.dataset.distributionFilter;
    setEngine(selectedEngine === scope ? "all" : scope);
    selectedType = "extensions";
    selectedPhase = selectedScenario = "all";
    renderFilters();
    renderDiscoveryNavigation();
    renderCatalog();
    const selector = distributions.includes(scope) ? "data-distribution-filter" : "data-engine-filter";
    document.querySelector("[" + selector + '="' + scope + '"]').focus({preventScroll: true});
  });

  function renderEngineMap() {
    const hide = !engineModel || !["all", "engine"].includes(selectedProduct);
    engineMap.hidden = engineFilters.parentElement.hidden = hide;
    if (hide) return;
    const zh = language() === "zh";
    if (engineMap.lang !== language()) {
      engineMap.lang = language();
      engineMap.querySelector("[data-release-label]").textContent = currentRelease?.id.toUpperCase() || "";
      engineMap.querySelectorAll("[data-engine-stack]").forEach(root => {
        EngineMods.render(root, engineModel, root.dataset.engineStack);
      });
    }
    const projects = catalogProjects().filter(project => matchesProduct(project.primary));
    const filters = (root, label, keys, labels, attribute) => {
      root.setAttribute("aria-label", label);
      root.replaceChildren(element("strong", "", label), ...keys.map(scope => {
        const count = projects.filter(project => matchesEngine(project, scope)).length;
        const button = element("button", "", labels[scope]);
        button.type = "button";
        button.dataset[attribute] = scope;
        button.setAttribute("aria-pressed", String(scope === selectedEngine));
        button.disabled = count === 0 && scope !== selectedEngine;
        button.append(element("span", "", String(count)));
        return button;
      }));
    };
    filters(distributionFilters, zh ? "按发行版" : "Distribution", distributions, {
      main: zh ? "通用版 · 已集成" : "General · Integrated",
      lumina: zh ? "Lumina · 开发预览版" : "Lumina · Developer preview",
      bio: zh ? "Bio · 已实现与规划" : "Bio · Implemented & planned"
    }, "distributionFilter");
    filters(engineFilters, zh ? "按宿主" : "Host", engineScopes, engineLabels(), "engineFilter");
    const hints = {
      all: ["任选发行版或宿主查看 MOD，再次点击可取消。", "Choose a distribution or host. Select again to clear."],
      shared: ["涵盖多宿主适配器和独立工具。通用范围见卡片，实际启用情况见各引擎清单。", "Includes multi-host adapters and independent tools. See each card for scope and each engine for activation."],
      hust: ["按 vLLM-HUST 和昇腾后端的接入接口归类。兼容版本与验证状态见各卡片。", "Grouped by integration with vLLM-HUST and its Ascend backend. Check each card for versions and validation."],
      other: ["包括其他运行环境、独立进程和仍缺宿主接入的组件。", "Includes other runtimes, standalone processes and components awaiting host integration."],
      main: ["仅显示通用版稳定清单中的 MOD，含按条件启用项。", "Only the accepted general release, including conditional entries."],
      bio: ["组件装配和图执行归入 Scientist-vLLM。优化候选单列，不计入 MOD 数量。", "Composition and graph execution belong to Scientist-vLLM. Optimization candidates are counted separately."],
      lumina: ["Lumina 开发预览版支持单卡运行。文本 Worker 最多选一项优化，多模态独立运行。", "Lumina is in single-card developer preview. Pick at most one text worker optimization. Multimodal inference runs separately."]
    };
    const hint = document.querySelector("[data-engine-hint]");
    hint.textContent = hints[selectedEngine][zh ? 0 : 1];
    if (["hust", "other", "lumina"].includes(selectedEngine) && engineModel.adapter) {
      const textRoute = element("a", "", zh ? "Lumina 文本服务 · vLLM-HUST R11 ↗" : "Lumina text serving · vLLM-HUST R11 ↗");
      textRoute.href = "./engine.html#lumina";
      hint.append(" ", textRoute);
    }
  }

  function engineBadge(item) {
    const profile = engineModel.profiles.get(item.id);
    if (!profile) return null;
    const zh = language() === "zh";
    const { family, active, host } = profile;
    const tag = badge("", "engine-scope");
    const link = (id, label) => {
      const target = element("a", "", label + " ↗");
      target.href = "./engine.html#" + id;
      return target;
    };
    const label = engineLabels()[family];
    if (family === "shared") {
      tag.append(label + " · ");
      if (profile.u2 || profile.main || profile.bio) {
        const targets = [];
        if (profile.main) targets.push(link("main-engine", zh ? "通用版已集成" : "General integrated"));
        if (profile.u2) targets.push(link("lumina", zh ? "Lumina 开发预览版" : "Lumina developer preview"));
        if (profile.bio) targets.push(link("bio-vllm", profile.bio === "implemented"
          ? (zh ? "Bio 已实现" : "Bio implemented") : (zh ? "Bio 规划接入" : "Bio planned")));
        targets.forEach((node, index) => tag.append(index ? " / " : "", node));
      } else {
        const scope = {
          "vllm-hust-extension-manager": zh ? "多宿主管理" : "Multi-host manager",
          bidkv: "vLLM / SGLang",
          "freshkv-policy": zh ? "仅逻辑缓存策略" : "Logical cache policy only",
          diescope: zh ? "离线 PMU 回放" : "Offline PMU replay",
          traceloom: zh ? "离线轨迹分析" : "Offline trace analysis",
          "llm-serving-cost-pricing-model": zh ? "离线成本计算" : "Offline cost model",
          "scheduler-policy-lab": zh ? "仅策略函数" : "Policy functions only"
        };
        tag.append(scope[item.id] || host);
      }
    } else if (family === "hust" && profile.bio) {
      tag.append(label + " · ", link("bio-vllm", profile.bio === "implemented"
        ? (zh ? "Bio 已实现 · 实验" : "Bio implemented · Experimental") : (zh ? "Bio 规划接入" : "Bio planned")));
    } else if (family === "hust" && profile.u2) {
      const role = item.id === engineModel.adapter?.id
        ? (zh ? "文本适配器" : "Text adapter")
        : (zh ? "可选 Worker" : "Optional worker");
      tag.append(label + " · ", link("lumina", (zh ? "Lumina 开发预览版 · " : "Lumina developer preview · ") + role));
    } else if (family === "hust") {
      tag.append(label);
      if (active) tag.append(" · ", link("main-engine", zh ? "通用版已集成" : "General integrated"));
      if (!active) {
        const version = host.match(/\bR\d+\b/i)?.[0];
        if (version) tag.append(" · " + version);
        if (currentRelease) tag.append(zh ? " · 暂未编入发行版" : " · Unassigned");
      }
    } else {
      tag.append(label + " · ");
      if (profile.u2) tag.append(link("lumina", zh ? "Lumina 开发预览版 · U2 独立进程" : "Lumina developer preview · U2 standalone"), " · torch-npu");
      else if (item.id === "stateaxis-prefix-cache-policy") tag.append("vLLM 0.23–0.25 · APC");
      else if (item.id.startsWith("stateaxis-")) tag.append("StateAxis");
      else if (item.id === "sglang-prepared-dispatch") tag.append("SGLang");
      else if (item.id === "cuda-mtp") tag.append(zh ? "特定 vLLM CUDA 版本" : "Specific vLLM CUDA build");
      else if (item.id === "exact-chunk") tag.append("vLLM 0.32.0 · Ascend");
      else if (item.id === "ahead-vllm") tag.append(zh ? "AHEAD 补丁版 vLLM" : "AHEAD-patched vLLM");
      else if (item.id === "lmcache-ascend-connector") tag.append("LMCache · vLLM Ascend");
      else if (item.id === "pd-dual-path") tag.append("C.2 MultiConnector");
      else if (item.catalog_scope === "other" && host) tag.append(host);
      else if (item.id === "editspec") tag.append(zh ? "EditSpec 离线环境" : "EditSpec offline harness");
      else if (item.id === "opfuse") tag.append(zh ? "示例宿主" : "Example host");
      else if (item.id === "ascend-mapped-kv-offload") tag.append(zh ? "仅接口定义" : "Interface only");
      else tag.append(zh ? "接入待核查" : "Integration not reviewed");
    }
    if (!active && !profile.u2 && !profile.bio && currentRelease && family !== "hust") {
      tag.append(zh ? " · 暂未编入发行版" : " · Unassigned");
    }
    tag.dataset.scope = family;
    if (host) tag.title = host;
    return tag;
  }

  function renderCurrentRelease() {
    if (!currentReleaseRoot) return;
    currentReleaseRoot.hidden = !currentComponents.size || !["all", "engine"].includes(selectedProduct);
    document.querySelector("[data-release-link]").hidden = currentReleaseRoot.hidden;
    if (currentReleaseRoot.hidden) return;
    const release = currentRelease.full_acceptance;
    const id = currentRelease.id.toUpperCase();
    const zh = language() === "zh";
    currentReleaseRoot.querySelector("summary").textContent = zh
      ? id + " · " + currentComponents.size + " 个组件与验收依据"
      : id + " · " + currentComponents.size + " components and verification";
    const byId = new Map(registry.components.map(item => [item.id, item]));
    const title = element("p", "", zh
      ? `${id} · ${release.pypi_version} · ${release.scheduler_profile} · ${currentComponents.size} 个组件（含按条件启用）`
      : `${id} · ${release.pypi_version} · ${release.scheduler_profile} · ${currentComponents.size} components (including conditional entries)`);
    const full = release.models.find(model => model.scope === "full-acceptance").name;
    const compatible = release.models.filter(model => model.scope === "compatibility-verified").map(model => model.name).join(" / ");
    const allMet = ["4.1", "4.2", "4.3", "4.4"].every(goal => release.targets?.[goal]?.final?.met === true);
    const scope = element("p", "", zh
      ? `${full} ${allMet ? "的 4.1–4.4 全部达标" : "的逐项验收见报告"}。`
      : `${full} ${allMet ? "meets all 4.1–4.4 targets" : "has individual decisions in the acceptance report"}.`);
    if (compatible) scope.append(zh
      ? ` ${compatible} 已验证兼容入口。`
      : ` Compatibility entry points were verified for ${compatible}.`);
    const navigation = element("nav", "mod-reference-links");
    navigation.setAttribute("aria-label", zh ? `${id} 启用组件` : `${id} enabled components`);
    for (const item of currentComponents.values()) {
      const label = [local(byId.get(item.id), "name"), releaseCondition(item.condition)].filter(Boolean).join(" · ");
      const link = element("a", "", label);
      link.href = `#${item.id}`;
      link.dataset.releaseComponent = item.id;
      navigation.append(link);
    }
    const sources = element("nav", "mod-reference-links");
    const show = element("a", "", zh ? "筛选这些组件 ↑" : "Filter to these components ↑");
    show.href = "#catalog-results";
    show.addEventListener("click", () => {
      resetCatalogFilters();
      setEngine("main");
      renderFilters();
      renderDiscoveryNavigation();
      renderCatalog();
    });
    sources.append(show);
    sources.setAttribute("aria-label", zh ? `${id} 发行与评测` : `${id} release and benchmark`);
    const benchmark = element("a", "", zh ? `${id} 整机对照 ↗` : `${id} system comparison ↗`);
    benchmark.href = `./b0-b1.html?release=${currentRelease.id}`;
    const evidence = element("a", "", zh ? "完整验收报告 ↗" : "Full acceptance report ↗");
    evidence.href = release.report_url;
    sources.append(benchmark, evidence);
    currentReleaseRoot.querySelector("[data-current-release-content]").replaceChildren(title, scope, navigation, sources);
  }

  function resetCatalogFilters() {
    setEngine("all");
    selectedType = 'extensions';
    selectedPhase = 'all';
    selectedScenario = 'all';
    selectedModel = '';
    search.value = '';
    if (modelSelect) modelSelect.value = '';
    if (performanceData && frontierData && window.PluginPerformance) {
      performanceResults = PluginPerformance.summarize(performanceData, frontierData);
    }
  }

  document.querySelector('.mod-products').addEventListener('click', event => {
    const button = event.target.closest('[data-product-filter]');
    if (!button || !registry) return;
    selectedProduct = button.dataset.productFilter;
    resetCatalogFilters();
    const url = new URL(location.href);
    if (selectedProduct === 'all') url.searchParams.delete('product'); else url.searchParams.set('product', selectedProduct);
    url.hash = ''; history.replaceState(null, '', url);
    renderProductNavigation(); renderFilters(); renderDiscoveryNavigation(); renderCatalog();
    document.querySelector(`[data-product-filter="${selectedProduct}"]`)?.focus({preventScroll: true});
  });

  function continuumPlan() {
    const zh = language() === 'zh';
    const panel = element('div', 'continuum-mod-plan');
    panel.append(element('span', 'mod-plan-status', zh ? '架构规划' : 'Architecture planning'));
    const list = element('ul', '');
    (zh ? ['记忆与上下文组织', '文件与工具产物管理', '沙箱预热、快照与复用', '任务检查点与恢复']
      : ['Memory and context assembly', 'Files and tool artifacts', 'Sandbox warmup, snapshots and reuse', 'Task checkpoints and recovery'])
      .forEach(text => list.append(element('li', '', text)));
    panel.append(list, element('p', '', zh ? 'Continuum 正在规划首批扩展。' : 'The first Continuum extensions are in planning.'));
    const link = element('a', '', zh ? '查看 Continuum 规划与负责人招募 ↗' : 'Continuum plans & lead recruitment ↗');
    link.href = './continuum.html'; panel.append(link);
    return panel;
  }

  const compatibilityLabels = {
    ready: { en: "Ready", zh: "可用" },
    verified: { en: "Verified", zh: "已验证" },
    experimental: { en: "Experimental", zh: "实验性" },
    inspect_only: { en: "Inspect only", zh: "仅检查" },
    external_service: { en: "External service", zh: "外部服务" },
    source_scaffold: { en: "Source scaffold", zh: "源码脚手架" },
    unsupported: { en: "Unsupported", zh: "不支持" }
  };
  const publicEffectLabels = {
    functional: { en: "Functional checks", zh: "功能验证" },
    measured: { en: "Measured", zh: "公开实测" },
    validated: { en: "Validated", zh: "已验证" },
    inconclusive: { en: "Inconclusive", zh: "效果未定" },
    "not-beneficial-in-tested-cell": { en: "Not beneficial in tested cell", zh: "已测单元不具收益" },
    beneficial: { en: "Beneficial", zh: "有收益" },
    preview: { en: "Preview", zh: "能力预览" }
  };
  const quickStarts = {
    superload: ((superLoadCommit) => ({
      title_en: "Install and start SuperLoad",
      title_zh: "安装并启动 SuperLoad",
      note_en: "Use the pinned 0.3.0 plugin in a separate environment. The research package uses the same Python name. Prepare kv-transfer.json from the guide. Use the install command here for both configurations. The command above uses single-device dense KV. Qwen3.5-35B-A3B requires SuperLoadHybridConnector, TP2, hybrid cache management and a separate aligned prefix store. Append superload to VLLM_PLUGINS if set.",
      note_zh: "请在独立环境安装指定的 0.3.0 插件，避免与同名研究包混装。按指南准备 kv-transfer.json，单卡和双卡都用本页的固定版本安装命令。上方命令适用于单卡标准 KV。Qwen3.5-35B-A3B 请使用 SuperLoadHybridConnector、TP2 和混合缓存管理，单独生成对齐的前缀库。若已设置 VLLM_PLUGINS，请追加 superload。",
      guide: `https://github.com/KimmoZAG/SuperLoad/blob/${superLoadCommit}/README.md#安装与启动`,
      guide_en: "Configuration and rollback guide →",
      guide_zh: "配置与回滚指南 →",
      release: `https://github.com/KimmoZAG/SuperLoad/blob/${superLoadCommit}/docs/qwen35-tp2.md`,
      release_en: "Qwen3.5-35B-A3B · TP2 configuration and limitations →",
      release_zh: "Qwen3.5-35B-A3B 双卡配置与限制 →",
      command: String.raw`python -m pip install --no-deps "git+https://github.com/KimmoZAG/SuperLoad.git@${superLoadCommit}"
source /usr/local/Ascend/ascend-toolkit/set_env.sh
export VLLM_WORKER_MULTIPROC_METHOD=spawn
export VLLM_HUST_SUPERLOAD_ENABLE=1
vllm serve /path/to/Qwen2.5-3B-Instruct \
  --tensor-parallel-size 1 --dtype bfloat16 --enforce-eager \
  --block-size 128 --max-model-len 6144 --max-num-batched-tokens 6144 \
  --disable-hybrid-kv-cache-manager --no-enable-prefix-caching \
  --kv-transfer-config "$(cat kv-transfer.json)"`
    }))("7f4f6b8d32b2d4ea4d0a65b74748337b13478f6c"), // pragma: allowlist secret - plugin 0.3.0
    muxpd: {
      title_en: "Install and explicitly enable MuxPD",
      title_zh: "安装并显式启用 MuxPD",
      action_en: "installation, launch and rollback",
      action_zh: "安装、启动与回滚",
      note_en: "Experimental alpha for the pinned Ascend stack. With BF16 greedy decoding, tokens and output text can differ from native vLLM (Issue #23). Use the Manager 0.3.1.dev1 build and wheel checksums specified in the release. The Manager projects vllm.scheduler-class.v1, vllm.worker-class.v1 and vllm.batch-admission-policy.v1 together. Enablement saves the configuration. The serve command starts the model. Verify successful output receipts from all three components. Drain requests and stop the old service before rollback: disable changes only the next launch. Restart native vLLM in fresh workers, not with vllm-muxpd serve. See the guide for exact software, model and device restrictions.",
      note_zh: "实验版适用固定的昇腾软件栈。BF16 贪心解码的 token 和输出文本可能与原生 vLLM 有差异，详见 Issue #23。安装时按发布说明核对 Manager 0.3.1.dev1 构建和 wheel 校验和。Manager 成对投影 vllm.scheduler-class.v1、vllm.worker-class.v1 与 vllm.batch-admission-policy.v1。启用时保存配置。执行 serve 启动模型后，分别核对三个组件的成功输出回执。回滚前须排空请求并停止旧服务：disable 只影响下一次启动。用全新 worker 启动原生 vLLM，不继续使用 vllm-muxpd serve。精确软件、模型和设备限制见部署指南。",
      guide: "https://github.com/vLLM-HUST/vllm-ascend-MuxPD-hust/blob/v0.2.0a1/docs/ecpa-deployment.md",
      guide_en: "Pinned Manager build, configuration and rollback guide →",
      guide_zh: "指定 Manager 构建、配置与回滚指南 →",
      release: "https://github.com/vLLM-HUST/vllm-ascend-MuxPD-hust/releases/tag/v0.2.0a1",
      release_en: "0.2.0a1 wheels, checksums and release notes →",
      release_zh: "0.2.0a1 wheel、校验和与发布说明 →",
      limitation: "https://github.com/vLLM-HUST/vllm-ascend-MuxPD-hust/issues/23",
      limitation_en: "Numerical repeatability limitation (Issue #23) →",
      limitation_zh: "数值重复性限制（Issue #23）→",
      command: String.raw`# Download and verify both wheels using the linked release notes first.
# In the existing qualified Ascend environment, install only these utility dependencies.
python -m pip install 'packaging>=24' 'greenlet>=3.1,<4' 'cryptography>=3.4' 'jcs==0.2.1' 'platformdirs>=4'
python -m pip install --no-deps /path/to/vllm_hust_ext-0.3.1.dev1-py3-none-any.whl
python -m pip install --no-deps /path/to/vllm_ascend_muxpd-0.2.0a1-py3-none-any.whl
export VLLM_HUST_EXT_CONFIG="$PWD/muxpd-state/config.json"
vllm-muxpd doctor
vllm-hust-ext extension inspect org.vllm-hust.muxpd
vllm-hust-ext extension validate org.vllm-hust.muxpd
vllm-muxpd configuration --output muxpd-configuration.json
vllm-hust-ext extension configure org.vllm-hust.muxpd --file muxpd-configuration.json
vllm-hust-ext extension enable org.vllm-hust.muxpd
vllm-hust-ext extension plan org.vllm-hust.muxpd
vllm-hust-ext extension render org.vllm-hust.muxpd
# Select four visible logical device IDs for this container.
export ASCEND_RT_VISIBLE_DEVICES=0,1,2,3
vllm-muxpd serve --model /path/to/Qwen3.5-35B-A3B --tensor-parallel-size 4 --dry-run
# Explicit foreground launch; it does not run when the page is opened.
vllm-muxpd serve --model /path/to/Qwen3.5-35B-A3B --tensor-parallel-size 4
# After draining requests and stopping that service with Ctrl-C:
vllm-hust-ext extension disable org.vllm-hust.muxpd
vllm-hust-ext extension status org.vllm-hust.muxpd
# Use your native vLLM launch command in a fresh process after disable.`
    },
    "vllm-hust-opset": {
      title_en: "Install and check OPset",
      title_zh: "安装并检查 OPset",
      action_en: "installation and checks",
      action_zh: "安装与检查命令",
      note_en: "Use the pinned Ascend 910B2 Graph environment and source revisions documented by OPset. Enable only after compatibility checks.",
      note_zh: "须使用 OPset 文档中的 Ascend 910B2 Graph 固定环境与源码版本，通过兼容性检查后再启用。",
      command: `python -m pip install "vllm-hust-ext @ git+https://github.com/vLLM-HUST/extension-manager.git"
python -m pip install vllm-hust-opset==0.3.2
vllm-hust-opset --vllm-src /path/to/vllm --vllm-ascend-src /path/to/vllm-ascend-hust
vllm-hust-ext extension check org.vllm-hust.operator-optimizations
vllm-hust-ext extension enable org.vllm-hust.operator-optimizations`
    },
    "kv-tiering-migration": {
      title_en: "Inspect the pinned KV Tiering candidate",
      title_zh: "检查固定版本的 KV Tiering 候选实现",
      action_en: "inspection commands",
      action_zh: "检查命令",
      note_en: "The experiment used the Host build with the hybrid-prefix fix and a matching Ascend runtime. Set CPU and storage budgets before activation. The commands below install and inspect the package. PR #3 lists the tested settings.",
      note_zh: "实验配置使用包含混合前缀修复的指定 Host 版本和配套的昇腾运行时。启用前需设置 CPU 和存储预算。下方命令用于安装与检查，完整配置见 PR #3。",
      guide: "https://github.com/vLLM-HUST/vllm-hust-kv-tiering/pull/3",
      guide_en: "Pinned runtime and qualification →",
      guide_zh: "固定运行时与资格验证 →",
      command: `python -m pip install --no-deps "vllm-hust-ext @ git+https://github.com/vLLM-HUST/extension-manager.git@cf1ea71e3e2cb81ab06267ef05eddb3e580ea20b"
python -m pip install --no-deps "git+https://github.com/vLLM-HUST/vllm-hust-kv-tiering.git@7ba646a780c3bd0a8906309ea59719f5ccf6187e"
vllm-hust-ext extension inspect org.vllm-hust.kv-tiering
vllm-hust-ext extension check org.vllm-hust.kv-tiering`
    },
    "simllm-migration": {
      title_en: "Install and start SimLLM",
      title_zh: "安装并启动 SimLLM",
      note_en: "Approximate reuse failed the targeted answer-fidelity diagnostic (5/12 versus 12/12 with the plugin disabled). Keep it disabled for accuracy-sensitive tasks; inspect the evidence and exact tested host before enabling experimental reuse.",
      note_zh: "近似复用未通过定向答案正确性诊断（5/12，对照禁用为 12/12）。精度敏感任务保持禁用；实验性启用前先查看证据与实际宿主配置。",
      command: `python -m pip install "vllm-hust-ext @ git+https://github.com/vLLM-HUST/extension-manager.git@main"
python -m pip install "git+https://github.com/vLLM-HUST/vllm-ascend-simllm-hust.git@1110fe5b1a029bcaed3efd8dba0b2801c4287e75"
vllm-hust-ext extension check org.vllm-hust.simllm
vllm-hust-ext extension enable org.vllm-hust.simllm
VLLM_ASCEND_SIMLLM_ENABLED=1 vllm-hust-ext run -- vllm serve /path/to/model --block-size 128`
    },
    "graph-coverage": {
      title_en: "Install and inspect graph coverage configuration",
      title_zh: "安装并查看图捕获覆盖配置",
      action_en: "configuration commands",
      action_zh: "配置命令",
      note_en: "This uses stock vLLM controls. The command prints checked kwargs without starting an engine. Apply them before LLM construction in the qualified runtime; preserve the original kwargs for rollback.",
      note_zh: "使用 vLLM 原生控制项；以下命令只输出检查后的参数，不启动引擎。在适配运行时构造 LLM 前应用参数，保留原参数用于回滚。",
      guide: "https://github.com/vLLM-HUST/vllm-hust-graph-coverage#install-and-use",
      guide_en: "Runtime conditions and rollback →",
      guide_zh: "适配条件与回滚方法 →",
      command: `git clone https://github.com/vLLM-HUST/vllm-hust-graph-coverage.git
cd vllm-hust-graph-coverage
git checkout 40e9ce1e52185ffc7b1bab09d99e09e11d3a1851
python -m pip install .
traceloom-graph-coverage examples/base.json --enable`
    },
    "prefill-admission": {
      title_en: "Install and inspect short-request admission configuration",
      title_zh: "安装并查看短请求准入配置",
      action_en: "configuration commands",
      action_zh: "配置命令",
      note_en: "The stock per-request cap is 224; the global budget remains 256 and capture sizes stay unchanged. This command prints kwargs only. Compare short-request TTFT together with total batch completion.",
      note_zh: "原生单请求上限设为 224，全局预算保持 256，图捕获尺寸不变；以下命令只输出参数。使用时同时评估短请求首字延迟和整批完成时间。",
      guide: "https://github.com/vLLM-HUST/vllm-hust-prefill-admission#install-and-use",
      guide_en: "Runtime conditions and rollback →",
      guide_zh: "适配条件与回滚方法 →",
      command: `git clone https://github.com/vLLM-HUST/vllm-hust-prefill-admission.git
cd vllm-hust-prefill-admission
git checkout 28544ba9638f4b901b08924195c4c4eeb60eef3e
python -m pip install .
traceloom-prefill-admission examples/base.json --enable`
    },
    "sglang-prepared-dispatch": {
      title_en: "Install and inspect SGLang prepared dispatch",
      title_zh: "安装并检查 SGLang 预封装派发",
      action_en: "installation and checks",
      action_zh: "安装与检查命令",
      note_en: "Use the pinned SGLang/TorchNPU stack. Installation is inert. The guide covers the dedicated source mount, native rebuild, explicit worker activation and exact rollback; packaged device requalification is pending.",
      note_zh: "须使用固定版本的 SGLang/TorchNPU 环境，安装后默认不生效。指南包含独立源码挂载、native 重建、worker 显式启用及精确回滚；封装版设备复验正在推进。",
      guide: "https://github.com/vLLM-HUST/sglang-hust-prepared-dispatch#install-on-the-pinned-stack",
      guide_en: "Pinned runtime, mount and rollback →",
      guide_zh: "固定运行时、挂载与回滚 →",
      command: `git clone https://github.com/vLLM-HUST/sglang-hust-prepared-dispatch.git
cd sglang-hust-prepared-dispatch
git checkout 615dfd7d5b9eade24123d37b8fb3e86090c52f97
python -m pip install .
traceloom-prepared-dispatch --help`
    },
    traceloom: {
      title_en: "Install the TraceLoom runtime plugin",
      title_zh: "安装 TraceLoom 运行时插件",
      note_en: "Use an existing compatible vLLM environment. This patch-free mode records scheduler context only, not device associations. See the project page for standalone analysis and execution-linked capture.",
      note_zh: "在已有的兼容 vLLM 环境中运行。此无补丁模式仅记录 scheduler 上下文，不建立设备关联。独立分析与 execution-linked 采集见项目页。",
      command: String.raw`python -m pip install traceloom==0.1.4
export TRACELOOM_CONTEXT_DIR=./traceloom-context
export TRACELOOM_RUN_ID=inference-study-001
vllm serve /path/to/model --async-scheduling \
  --scheduler-cls traceloom.vllm.TracingAsyncScheduler \
  --host 127.0.0.1 --port 8000`
    },
    "clm-lifecycle": {
      title_en: "Install and inspect CLM Lifecycle",
      title_zh: "安装并检查 CLM 生命周期控制面",
      action_en: "inspection commands",
      action_zh: "检查命令",
      note_en: "Requires a host exposing vllm.request-lifecycle.v1. With no controller endpoint configured, the component remains observation-only.",
      note_zh: "要求宿主提供 vllm.request-lifecycle.v1；未配置控制器端点时仅进行观察。",
      command: `python -m pip install vllm-hust-clm-lifecycle==0.1.1
vllm-hust-ext extension inspect org.vllm-hust.clm-lifecycle
vllm-hust-ext extension check org.vllm-hust.clm-lifecycle
export VLLM_PLUGINS=ascend,clm_lifecycle`
    },
    "request-throttling-controller": {
      title_en: "Inspect and render the request controller",
      title_zh: "检查并渲染请求控制器",
      action_en: "ECPA plan and operator handoff",
      action_zh: "ECPA 计划与 operator 交接",
      note_en: "ECPA records the requested configuration, checks the pinned controller and detects conflicting admission policies. Operators start and stop the service. Runtime events confirm activation.",
      note_zh: "ECPA 记录配置、核对控制器版本并检测准入策略冲突。运维人员负责启停服务，运行事件用于确认策略生效。",
      guide: "https://github.com/vLLM-HUST/request-throttling-controller#ecpa-%E7%AE%A1%E7%90%86%E8%BE%B9%E7%95%8C",
      guide_en: "Control boundary and runbook →",
      guide_zh: "控制边界与运行手册 →",
      command: `python -m pip install "vllm-hust-ext @ git+https://github.com/vLLM-HUST/extension-manager.git@b724e1abb5fa3389e508edac20b762e398298405"
python -m pip install "git+https://github.com/vLLM-HUST/request-throttling-controller.git@00a92c0d6fab20413cef72fed45ba9cf93062e4b"
vllm-hust-ext extension inspect org.vllm-hust.request-throttling-controller
vllm-hust-ext extension check org.vllm-hust.request-throttling-controller
vllm-hust-ext extension enable org.vllm-hust.request-throttling-controller
vllm-hust-ext extension plan org.vllm-hust.request-throttling-controller
vllm-hust-ext extension render org.vllm-hust.request-throttling-controller`
    },
    adm: {
      title_en: "Inspect and stage Ascend Distributed Metadata",
      title_zh: "检查并暂存昇腾分布式元数据 MOD",
      action_en: "ECPA staging commands",
      action_zh: "ECPA 暂存命令",
      note_en: "Launch requires the tested vLLM-HUST and vLLM-Ascend-HUST revisions. Runtime events confirm activation. The published test used DP4.",
      note_zh: "启动时需匹配已验证的 vLLM-HUST 和 vLLM-Ascend-HUST 版本。运行事件用于确认激活状态。已发布测试采用 DP4。",
      command: `python -m pip install "vllm-hust-ext @ git+https://github.com/vLLM-HUST/extension-manager.git"
python -m pip install "git+https://github.com/vLLM-HUST/ascend-distributed-metadata.git@462e0750faf7eea6317b13b692fb3326894d5796"
vllm-hust-ext extension inspect org.vllm-hust.ascend-distributed-metadata
vllm-hust-ext extension check org.vllm-hust.ascend-distributed-metadata
vllm-hust-ext extension enable org.vllm-hust.ascend-distributed-metadata
vllm-hust-ext extension plan org.vllm-hust.ascend-distributed-metadata`
    },
    "tricard-clm-lifecycle": {
      title_en: "Inspect and stage Tricard CLM Lifecycle",
      title_zh: "检查并暂存 Tricard CLM 生命周期插件",
      action_en: "ECPA staging commands",
      action_zh: "ECPA 暂存命令",
      note_en: "The external controller remains operator-owned. Enablement records intent; runtime effectiveness still requires an observer receipt owned by the launched host process.",
      note_zh: "外部 controller 仍由 operator 管理。enable 只记录意图；运行生效仍须由启动后的宿主进程提供其自有 observer receipt。",
      command: `python -m pip install "vllm-hust-ext @ git+https://github.com/vLLM-HUST/extension-manager.git"
python -m pip install "git+https://github.com/vLLM-HUST/Tricard.git@1d141da1c427a18859643b056b5514f5ebf511ce#subdirectory=plugins/vllm-clm"
vllm-hust-ext extension inspect org.vllm-hust.tricard-clm
vllm-hust-ext extension check org.vllm-hust.tricard-clm
vllm-hust-ext extension enable org.vllm-hust.tricard-clm
vllm-hust-ext extension plan org.vllm-hust.tricard-clm`
    },
    betterscale: {
      guide: "./betterscale.html#install-qwen",
      guide_en: "Qwen27 TP2: pip install, launch and request →",
      guide_zh: "Qwen27 TP2：pip 安装、启动与请求验证 →",
      title_en: "DSV4 · install + start DP8",
      title_zh: "DSV4 · 安装＋启动 DP8",
      note_en: "Run ONE configuration in your existing pinned vLLM 0.25.1 / Ascend 0.25.1rc1 environment. Replace /models/DeepSeek-V4-Flash with your W8A8 checkpoint; eight free 910B2 cards are required. Health: curl --fail http://127.0.0.1:8000/health",
      note_zh: "选择一种配置运行，使用已有 pinned vLLM 0.25.1 / Ascend 0.25.1rc1 环境。替换 /models/DeepSeek-V4-Flash 为 W8A8 权重路径，需要八张空闲 910B2。健康检查：curl --fail http://127.0.0.1:8000/health",
      command: String.raw`python -m pip install --no-deps vllm-betterscale==0.5.1
vllm serve /models/DeepSeek-V4-Flash \
  --worker-cls betterscale.worker.Worker \
  --tensor-parallel-size 1 --data-parallel-size 8 --data-parallel-size-local 8 --enable-expert-parallel \
  --quantization ascend --dtype bfloat16 \
  --distributed-executor-backend mp --async-scheduling \
  --max-num-seqs 2 --max-num-batched-tokens 1026 --max-model-len 524288 \
  --enable-prefix-caching \
  --speculative-config '{"method":"dspark","num_speculative_tokens":5,"enforce_eager":true}' \
  --compilation-config '{"cudagraph_mode":"FULL","cudagraph_capture_sizes":[6,12,132,264,516,1026],"max_cudagraph_capture_size":1026}' \
  --additional-config '{"enable_dsa_cp":false,"multistream_overlap_shared_expert":true,"ascend_compilation_config":{"enable_npugraph_ex":true,"enable_static_kernel":false}}' \
  --host 127.0.0.1 --port 8000 --served-model-name dsv4`,
      alternative: {
        title_en: "Alternatively: TP8 · four active requests",
        title_zh: "另一种配置：TP8 · 四个活跃请求",
        command: String.raw`python -m pip install --no-deps vllm-betterscale==0.5.1
vllm serve /models/DeepSeek-V4-Flash \
  --worker-cls betterscale.worker.Worker \
  --tensor-parallel-size 8 --enable-expert-parallel \
  --quantization ascend --dtype bfloat16 \
  --distributed-executor-backend mp --async-scheduling \
  --max-num-seqs 4 --max-num-batched-tokens 4128 --max-model-len 524288 \
  --enable-prefix-caching \
  --speculative-config '{"method":"dspark","num_speculative_tokens":5,"enforce_eager":true}' \
  --compilation-config '{"cudagraph_mode":"FULL","cudagraph_capture_sizes":[24,4128],"max_cudagraph_capture_size":4128}' \
  --additional-config '{"enable_dsa_cp":true,"multistream_overlap_shared_expert":true,"ascend_compilation_config":{"enable_npugraph_ex":true,"enable_static_kernel":false}}' \
  --host 127.0.0.1 --port 8000 --served-model-name dsv4`
      }
    },
    bidkv: {
      title_en: "Install and start BidKV",
      title_zh: "安装并启动 BidKV",
      note_en: "Qualified on vLLM-HUST 0.28.1rc1.dev319 / Ascend 0.25.1rc1, Qwen3.8-27B, TP4 graph; verify exact artifacts before enabling.",
      note_zh: "已在 vLLM-HUST 0.28.1rc1.dev319 / Ascend 0.25.1rc1、Qwen3.8-27B、TP4 graph 验证；启用前须核对精确制品。",
      command: `pip install "vllm-hust-ext @ git+https://github.com/vLLM-HUST/extension-manager.git"
pip install bidkv
vllm-hust-ext extension check org.vllm-hust.bidkv
vllm-hust-ext extension enable org.vllm-hust.bidkv
vllm-hust-ext run -- vllm serve /path/to/model`
    },
    diffspec: {
      title_en: "Configure and start DiffSpec",
      title_zh: "配置并启动 DiffSpec",
      note_en: "Prepare diffspec.json with the draft model configuration first.",
      note_zh: "请先在 diffspec.json 中填写 draft model 配置。",
      command: `pip install "vllm-hust-ext @ git+https://github.com/vLLM-HUST/extension-manager.git"
pip install "vllm-diffspec @ git+https://github.com/vLLM-HUST/vllm-ascend-hust-diffspec.git"
vllm-hust-ext extension configure org.vllm-hust.diffspec --file diffspec.json
vllm-hust-ext extension check org.vllm-hust.diffspec
vllm-hust-ext extension enable org.vllm-hust.diffspec
vllm-hust-ext run -- vllm serve /path/to/target-model`
    },
    vspec: {
      title_en: "Install and start vSpec",
      title_zh: "安装并启动 vSpec",
      note_en: "Use the published Qwen2.5 target/drafter pair, then check the host ABI before enabling the plugin.",
      note_zh: "请使用已发布的 Qwen2.5 target/drafter 组合，并在启用插件前检查宿主 ABI。",
      command: `python -m pip install "vllm-hust-ext @ git+https://github.com/vLLM-HUST/extension-manager.git@main"
python -m pip install /path/to/vllm_hust_vspec-0.13.2-py3-none-any.whl
vllm-hust-vspec-models
vllm-hust-ext extension inspect org.vllm-hust.vspec
vllm-hust-vspec-doctor --method eagle
vllm-hust-ext extension enable org.vllm-hust.vspec
vllm-hust-ext run -- vllm-hust-vspec --method eagle --target-model /path/to/Qwen2.5-14B-Instruct --gamma 2 --graph-mode full`
    },
    latchmoe: {
      title_en: "Install and start LatchMoE",
      title_zh: "安装并启动 LatchMoE",
      note_en: "Qwen3.8-27B is not applicable. Qwen3-30B-A3B is functionally qualified on the exact Core 762f85b3 / Ascend 4e57439e TP4 PIECEWISE graph lane.",
      note_zh: "不适用于 Qwen3.8-27B；Qwen3-30B-A3B 已在精确 Core 762f85b3 / Ascend 4e57439e TP4 PIECEWISE graph 通道通过功能验证。",
      command: `pip install "vllm-hust-ext @ git+https://github.com/vLLM-HUST/extension-manager.git"
pip install git+https://github.com/vLLM-HUST/vllm-ascend-hust-LatchMoE.git
latchmoe check
latchmoe serve /path/to/model`
    },
    "pegaflow-vllm-connectors": {
      title_en: "Configure the PegaFlow connector",
      title_zh: "配置 PegaFlow Connector",
      action_en: "configuration commands",
      action_zh: "配置命令",
      note_en: "Operators manage the PegaFlow service and its data. The Manager checks service health.",
      note_zh: "运维人员管理 PegaFlow 服务及其数据，Manager 检查服务健康状态。",
      command: `pip install "vllm-hust-ext @ git+https://github.com/vLLM-HUST/extension-manager.git"
pip install "git+https://github.com/vLLM-HUST/pegaflow-hust.git#subdirectory=extension-provider"
vllm-hust-ext extension configure org.vllm-hust.pegaflow --file pegaflow.json
vllm-hust-ext extension check org.vllm-hust.pegaflow
vllm-hust-ext extension plan org.vllm-hust.pegaflow`
    },
    "ascend-adaptive-quantized-kv": {
      title_en: "Install and inspect Adaptive Quantized KV",
      title_zh: "安装并检查 Adaptive Quantized KV",
      action_en: "inspection commands",
      action_zh: "检查命令",
      note_en: "Import-only descriptor: inspection is supported, enablement is intentionally refused.",
      note_zh: "当前为 import-only 描述包：支持检查，明确拒绝启用。",
      command: `pip install "vllm-hust-ext @ git+https://github.com/vLLM-HUST/extension-manager.git"
pip install git+https://github.com/vLLM-HUST/vllm-ascend-adaptive-quantized-kv-hust.git
vllm-hust-ext extension inspect org.vllm-hust.ascend-adaptive-quantized-kv
vllm-hust-ext extension check org.vllm-hust.ascend-adaptive-quantized-kv`
    },
    "kvcompress-ascend": {
      title_en: "Install and start Ascend KV Compression",
      title_zh: "安装并启动昇腾 KV 压缩",
      note_en: "ECPA enables the plugin; the compression profile and full serving configuration remain explicit inputs.",
      note_zh: "ECPA 负责启用插件；压缩 profile 与完整服务配置仍需显式提供。",
      command: `pip install "vllm-hust-ext @ git+https://github.com/vLLM-HUST/extension-manager.git"
pip install git+https://github.com/vLLM-HUST/vllm-ascend-kvcompress-hust.git
vllm-hust-ext extension check org.vllm-hust.ascend-kvcompress
vllm-hust-ext extension enable org.vllm-hust.ascend-kvcompress
export VLLM_ASCEND_KVCOMPRESS_CONFIG=/path/to/qwen35-triattention.json
export VLLM_ASCEND_KVCOMPRESS_QWEN_GDN_LIST_COMPAT=1
vllm-hust-ext run -- python -m vllm.entrypoints.cli.main serve /path/to/model \\
  --tensor-parallel-size 2 \\
  --pipeline-parallel-size 1 \\
  --dtype bfloat16 \\
  --kv-cache-dtype auto \\
  --max-model-len 262144 \\
  --max-num-seqs 16 \\
  --max-num-batched-tokens 4096 \\
  --enable-prefix-caching \\
  --mamba-cache-mode align \\
  --async-scheduling \\
  --compilation-config '{"cudagraph_mode":"FULL_AND_PIECEWISE","cudagraph_capture_sizes":[3,6,12,24,48],"max_cudagraph_capture_size":48}' \\
  --speculative-config '{"method":"mtp","num_speculative_tokens":2}' \\
  --kv-cache-memory-bytes 26038239232`
    }
  };
  const inspectableBundles = {
    "quantized-kv-cache-migration": "org.vllm-hust.quantized-kv-cache",
    "unified-communication-migration": "org.vllm-hust.unified-communication",
    "split-batch-full-graph-migration": "org.vllm-hust.split-batch-full-graph",
    "kv-transfer-observability-migration": "org.vllm-hust.kv-transfer-observability",
    "layered-prefill-migration": "org.vllm-hust.layered-prefill",
    "activation-sparsity-migration": "org.vllm-hust.activation-sparsity",
    "pipeline-microbatch-migration": "org.vllm-hust.pipeline-microbatch",
    "qos-scheduler-migration": "org.vllm-hust.qos-scheduler",
    "clm-lifecycle": "org.vllm-hust.clm-lifecycle",
    "request-throttling-controller": "org.vllm-hust.request-throttling-controller",
    "request-lifecycle-profiler": "org.vllm-hust.request-lifecycle-profiler",
    "quality-bounded-inference": "org.intellistream.quality-bounded-inference",
    "llm-serving-cost-pricing-model": "org.vllm-hust.llm-serving-cost-pricing-model"
  };

  const valueLabel = (value) => String(value).replaceAll("_", " ");
  const repositoryValueLabel = (value) => (
    repositoryValueLabels[value]?.[language()] || valueLabel(value)
  );
  const typeTitle = (type) => (typeLabels[type] || { en: valueLabel(type), zh: valueLabel(type) })[language()];
  const domainTitle = (domain) => (
    domainLabels[domain] || { en: valueLabel(domain), zh: valueLabel(domain) }
  )[language()];

  function renderFilters() {
    filters.replaceChildren();
    ["extensions", "runtime_mod", "connector_mod", "tool_mod", "control_plane", "external_system", "retired"].forEach((type) => {
      const title = copy()[type];
      const button = element("button", `plugin-filter${selectedType === type ? " active" : ""}`, title);
      button.type = "button";
      button.dataset.layer = type;
      button.disabled = type !== 'extensions' && !registry.components.some(item => matchesProduct(item) && taxonomyProfile(item).kind === type);
      button.hidden = button.disabled;
      button.setAttribute("aria-pressed", String(selectedType === type));
      button.addEventListener("click", () => {
        selectedType = type;
        renderFilters();
        renderDiscoveryNavigation();
        renderCatalog();
      });
      filters.append(button);
    });
  }

  function badge(text, className = "") {
    return element("span", `plugin-badge ${className}`.trim(), text);
  }

  function traitProfile(traitId) {
    return workloadNavigation.traits[traitId] || {};
  }

  function traitLabel(traitId) {
    const profile = traitProfile(traitId);
    return local(profile, "label") || valueLabel(traitId);
  }

  function matchesSelectedType(item) {
    return matchesProduct(item) && (selectedType === "extensions" || taxonomyProfile(item).kind === selectedType);
  }

  function itemSearchText(item) {
    const workloadText = (workloadNavigation.plugins[item.id] || []).flatMap((traitId) => {
      const profile = traitProfile(traitId);
      return [traitId, profile.label_en, profile.label_zh, profile.description_en, profile.description_zh];
    });
    const metadata = workshopMetadata[item.id] || {};
    const taxonomy = taxonomyProfile(item);
    const peopleText = [
      ...(metadata.maintainers || []).flatMap((person) => [person.name, person.login]),
      ...(item.maintainer_profiles || []).flatMap((person) => [person.name, person.login]),
      ...(item.upstream_creators || []).flatMap((group) => [group.name_zh, group.name_en]),
      ...(metadata.advisors || []).flatMap((advisor) => [
        advisor.name_en, advisor.name_zh, advisor.affiliation_en, advisor.affiliation_zh
      ])
    ].filter(Boolean);
    return [
      item.id, item.name, item.name_en, item.name_zh, item.summary_zh, item.summary_en,
      ...(item.internal_component_ids || []).flatMap(key => [key, key.replaceAll("-", " ")]),
      ...distributions.filter(scope => engineModel.distributions[scope].has(item.id))
        .map(scope => scope === "main" ? "vllm-hust-engine 通用版" : "vllm-hust-engine-" + scope),
      item.id === engineModel.adapter?.id ? "Lumina 文本适配器 Lumina text adapter" : "",
      local(item, "catalog_project_name"), local(item, "catalog_project_summary"),
      local(item, "catalog_role"), local(item, "catalog_independent_reason"), item.artifact_type,
      item.system_role, item.delivery_model, item.ownership, item.maturity,
      item.repository_relationship, item.evidence_level, item.execution_planes.join(" "),
      item.integration_contracts.join(" "), (item.integration_surfaces || []).join(" "),
      taxonomy.kind, taxonomy.capability, (taxonomy.phases || []).join(" "),
      taxonomy.lifecycle, taxonomy.evidence,
      item.canonical_repository || "", item.upstream_repository || "", ...workloadText, ...peopleText
    ].join(" ").toLowerCase();
  }

  // Include the whole project when the release uses one of its components.
  function scopedProjects() {
    return catalogProjects().filter(project => matchesEngine(project, selectedEngine));
  }

  function renderDiscoveryNavigation() {
    if (!phaseFilters || !phaseDescription || !workloadFilters || !workloadDescription || !registry) return;
    phaseFilters.replaceChildren();
    workloadFilters.replaceChildren();
    const query = search.value.trim().toLowerCase();
    const matchesScenario = (item, scenarioId = selectedScenario) => (
      scenarioId === "all" || (workloadNavigation.plugins[item.id] || []).includes(scenarioId)
    );
    const matchesPhase = (item, phaseId = selectedPhase) => (
      phaseId === "all" || (taxonomyProfile(item).phases || []).includes(phaseId)
    );

    const projects = scopedProjects();
    ["all", ...Object.keys(taxonomyLabels.phases)].forEach((phaseId) => {
      const isAll = phaseId === "all";
      const count = projects.filter((project) => project.items.some((item) => (
        matchesSelectedType(item)
        && itemSearchText(item).includes(query)
        && matchesScenario(item)
        && matchesPhase(item, phaseId)
      ))).length;
      const button = element(
        "button",
        `workload-filter${selectedPhase === phaseId ? " active" : ""}`
      );
      button.type = "button";
      button.dataset.phase = phaseId;
      button.disabled = !isAll && count === 0 && selectedPhase !== phaseId;
      button.setAttribute("aria-pressed", String(selectedPhase === phaseId));
      button.append(
        element("span", "", isAll ? copy().allPhases : taxonomyLabel("phases", phaseId)),
        element("strong", "", String(count))
      );
      button.addEventListener("click", () => {
        selectedPhase = phaseId;
        renderDiscoveryNavigation();
        renderCatalog();
        phaseFilters.querySelector(`[data-phase="${phaseId}"]`)?.focus({ preventScroll: true });
      });
      phaseFilters.append(button);
    });
    const selection = [
      selectedType === "extensions" ? "" : copy()[selectedType],
      selectedPhase === "all" ? "" : taxonomyLabel("phases", selectedPhase),
      selectedScenario === "all" ? "" : traitLabel(selectedScenario)
    ].filter(Boolean);
    workloadNavigationRoot.querySelector(".active-filters").textContent = selection.join(" · ");
    phaseDescription.hidden = selectedPhase === "all";
    workloadDescription.hidden = selectedScenario === "all";
    phaseDescription.textContent = selectedPhase === "all"
      ? copy().allPhaseDescription
      : phaseDescriptions[selectedPhase]?.[language()] || taxonomyLabel("phases", selectedPhase);

    ["all", ...Object.keys(workloadNavigation.traits)].forEach((traitId) => {
      const isAll = traitId === "all";
      const count = projects.filter((project) => project.items.some((item) => (
        matchesSelectedType(item)
        && itemSearchText(item).includes(query)
        && matchesPhase(item)
        && matchesScenario(item, traitId)
      ))).length;
      const button = element(
        "button",
        `workload-filter${selectedScenario === traitId ? " active" : ""}`
      );
      button.type = "button";
      button.dataset.scenario = traitId;
      button.disabled = !isAll && count === 0 && selectedScenario !== traitId;
      button.setAttribute("aria-pressed", String(selectedScenario === traitId));
      button.append(
        element("span", "", isAll ? copy().allScenarios : traitLabel(traitId)),
        element("strong", "", String(count))
      );
      button.addEventListener("click", () => {
        selectedScenario = traitId;
        renderDiscoveryNavigation();
        renderCatalog();
        workloadFilters.querySelector(`[data-scenario="${traitId}"]`)?.focus({ preventScroll: true });
      });
      workloadFilters.append(button);
    });
    workloadDescription.textContent = selectedScenario === "all"
      ? copy().allScenarioDescription
      : local(traitProfile(selectedScenario), "description");
  }

  function phaseTags(item) {
    const phases = taxonomyProfile(item).phases || [];
    if (!phases.length) return null;
    const panel = element("div", "plugin-phase-tags");
    panel.append(element("span", "plugin-workload-label", copy().phaseAxis));
    phases.forEach((phaseId) => {
      const tag = element("button", "plugin-phase-tag", taxonomyLabel("phases", phaseId));
      tag.type = "button";
      tag.addEventListener("click", () => {
        selectedPhase = phaseId;
        renderDiscoveryNavigation();
        renderCatalog();
        status.tabIndex = -1;
        status.focus({preventScroll: true});
        status.scrollIntoView({block: "start"});
      });
      panel.append(tag);
    });
    return panel;
  }

  function scenarioTags(item) {
    const traits = workloadNavigation.plugins[item.id] || [];
    if (!traits.length) return null;
    const panel = element("div", "plugin-workload-tags");
    panel.append(element("span", "plugin-workload-label", copy().scenarioTraits));
    traits.forEach((traitId) => {
      const tag = element("button", "plugin-workload-tag", traitLabel(traitId));
      tag.type = "button";
      tag.addEventListener("click", () => {
        selectedScenario = traitId;
        renderDiscoveryNavigation();
        renderCatalog();
        status.tabIndex = -1;
        status.focus({preventScroll: true});
        status.scrollIntoView({block: "start"});
      });
      panel.append(tag);
    });
    return panel;
  }

  function quickStart(item) {
    const extensionId = inspectableBundles[item.id];
    const value = quickStarts[item.id] || (extensionId ? {
      title_en: `Install and inspect ${item.name_en}`,
      title_zh: `安装并检查${item.name_zh}`,
      action_en: "inspection commands",
      action_zh: "检查命令",
      note_en: "Import-only contract package: install, inspect, and check are supported; enablement and serving are intentionally unavailable.",
      note_zh: "当前为 import-only 合同包：支持安装、inspect 与 check；明确不提供启用和启动命令。",
      command: `pip install "vllm-hust-ext @ git+https://github.com/vLLM-HUST/extension-manager.git"
pip install "git+${item.canonical_repository}.git"
vllm-hust-ext extension inspect ${extensionId}
vllm-hust-ext extension check ${extensionId}`
    } : null);
    if (!value) return null;
    const launcher = element("div", "plugin-launcher");
    const trigger = element("button", "plugin-launch-icon");
    const tooltip = element("div", "plugin-launch-tooltip");
    const tooltipId = `plugin-launch-${item.id}`;
    trigger.type = "button";
    const action = local(value, "action") || (
      language() === "zh" ? "启动命令" : "launch command"
    );
    const buttonText = local(value, "action") || copy().installRun;
    trigger.append(element("span", "plugin-launch-glyph", ">_"), element("span", "plugin-launch-action", buttonText));
    trigger.setAttribute("aria-label", `${item.name} ${action}`);
    trigger.setAttribute("aria-describedby", tooltipId);
    trigger.setAttribute("aria-expanded", "false");
    tooltip.id = tooltipId;
    tooltip.setAttribute("role", "tooltip");
    const pre = element("pre");
    pre.append(element("code", "", value.command));
    tooltip.append(
      element("strong", "plugin-launch-title", local(value, "title")),
      pre,
      element("span", "plugin-launch-note", local(value, "note"))
    );
    if (value.guide) {
      const guide = element("a", "plugin-launch-note", local(value, "guide"));
      guide.href = value.guide;
      tooltip.append(guide);
    }
    if (value.release) {
      const release = element("a", "plugin-launch-note", local(value, "release"));
      release.href = value.release;
      tooltip.append(release);
    }
    if (value.limitation) {
      const limitation = element("a", "plugin-launch-note", local(value, "limitation"));
      limitation.href = value.limitation;
      tooltip.append(limitation);
    }
    if (value.alternative) {
      const details = element("details");
      const alternativePre = element("pre");
      alternativePre.append(element("code", "", value.alternative.command));
      details.append(element("summary", "", local(value.alternative, "title")), alternativePre);
      tooltip.append(details);
    }
    trigger.addEventListener("click", () => {
      const expanded = trigger.getAttribute("aria-expanded") === "true";
      launcher.classList.toggle("open", !expanded);
      trigger.setAttribute("aria-expanded", String(!expanded));
    });
    trigger.addEventListener("keydown", (event) => {
      if (event.key !== "Escape") return;
      launcher.classList.remove("open");
      trigger.setAttribute("aria-expanded", "false");
      trigger.blur();
    });
    launcher.addEventListener("focusout", (event) => {
      if (event.relatedTarget && launcher.contains(event.relatedTarget)) return;
      launcher.classList.remove("open");
      trigger.setAttribute("aria-expanded", "false");
    });
    launcher.append(trigger, tooltip);
    return launcher;
  }

  function communityPanel(item) {
    const metadata = workshopMetadata[item.id] || ((item.maintainers?.length || item.advisors?.length || item.upstream_creators?.length) ? {
      maintainers: (item.maintainers || []).map((login) =>
        Object.values(workshopMetadata).flatMap((record) => record.maintainers || [])
          .find((person) => person.login === login) || {
          login, name: login, profile_url: `https://github.com/${login}`,
          avatar_url: `https://github.com/${login}.png`
        }),
      advisors: item.advisors || []
    } : null);
    if (!metadata || !Array.isArray(metadata.maintainers)) return null;

    const panel = element("section", "plugin-community");
    const people = element("div", "plugin-maintainers");
    const maintainerLabel = item.contribution_scope === "local_adaptation"
      ? copy().adaptationMaintainers
      : copy().maintainers;
    people.append(element("span", "plugin-community-label", maintainerLabel));
    const list = element("div", "plugin-maintainer-list");
    metadata.maintainers.forEach((maintainer) => {
      const profile = item.maintainer_profiles?.find((person) => person.login === maintainer.login);
      const displayName = workshopMetadata[item.id] ? maintainer.name : (profile?.name || maintainer.name);
      const link = element("a", "plugin-maintainer");
      link.href = maintainer.profile_url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      const avatar = element("img", "plugin-maintainer-avatar");
      avatar.src = maintainer.avatar_url;
      avatar.alt = "";
      avatar.width = 28;
      avatar.height = 28;
      avatar.loading = "lazy";
      const identity = element("span", "plugin-maintainer-identity");
      identity.append(
        element("strong", "", displayName),
        element("small", "", `@${maintainer.login}`)
      );
      link.append(avatar, identity);
      list.append(link);
    });
    people.append(list);
    const noAdvisor = Array.isArray(item.advisors) && item.advisors.length === 0;
    const advisorRecords = noAdvisor ? [] : (Array.isArray(metadata.advisors) ? metadata.advisors : []);
    const internalAdvisors = advisorRecords.filter((advisor) => advisor.relationship !== "external_contributor");
    const externalAdvisors = advisorRecords.filter((advisor) => advisor.relationship === "external_contributor");
    const advisors = element("div", "plugin-advisors");
    advisors.append(element("span", "plugin-community-label", copy().advisors));
    const advisorNames = internalAdvisors
      .map((advisor) => advisor[`name_${language()}`] || advisor.name_en)
      .filter(Boolean);
    advisors.append(element("strong", "plugin-advisor-names", advisorNames.join(" · ") || (
      externalAdvisors.length ? "—" : copy().advisorUnknown
    )));

    const externalRelationships = element("div", "plugin-external-advisors");
    externalAdvisors.forEach((advisor) => {
      const relationship = element("div", "plugin-external-advisor");
      const name = advisor[`name_${language()}`] || advisor.name_en;
      const affiliation = advisor[`affiliation_${language()}`] || advisor.affiliation_en;
      relationship.append(
        element("span", "plugin-community-label", copy().externalAdvisor),
        element("strong", "plugin-advisor-names", [name, affiliation].filter(Boolean).join(" · ")),
        badge(copy().externalContributor, "external-contributor")
      );
      externalRelationships.append(relationship);
    });

    const metrics = element("div", "plugin-repo-metrics");
    [
      [copy().stars, metadata.metrics?.stars, metadata.repository_url],
      [copy().pullRequests, metadata.metrics?.open_pull_requests, `${metadata.repository_url}/pulls`],
      [copy().forks, metadata.metrics?.forks, `${metadata.repository_url}/forks`]
    ].forEach(([label, value, href]) => {
      const link = element(value == null ? "span" : "a", "plugin-repo-metric");
      if (value != null) link.href = href;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.append(element("strong", "", value == null ? "—" : String(value)), element("span", "", label));
      metrics.append(link);
    });
    if (metadata.maintainers.length) panel.append(people);
    if (item.upstream_creators?.length) {
      const upstream = element("div", "plugin-upstream-creators");
      upstream.append(element("span", "plugin-community-label", copy().upstreamCreators));
      const groups = element("div", "plugin-upstream-creator-list");
      item.upstream_creators.forEach((group) => {
        const link = element("a", "plugin-upstream-creator", local(group, "name"));
        link.href = group.url;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        groups.append(link);
      });
      upstream.append(groups);
      panel.append(upstream);
    }
    if (!noAdvisor && (internalAdvisors.length || !externalAdvisors.length)) panel.append(advisors);
    if (externalAdvisors.length) panel.append(externalRelationships);
    if (metadata.metrics && metadata.repository_url) panel.append(metrics);
    return panel;
  }

  function projectComponentsPanel(items, primaryId) {
    if (!Array.isArray(items) || items.length < 2) return null;
    const panel = element("section", "plugin-project-components");
    panel.append(element("span", "plugin-community-label", copy().projectComponents));
    const list = element("div", "plugin-project-component-list");
    items.forEach((component) => {
      const row = element("div", "plugin-project-component");
      if (component.id !== primaryId) row.id = component.id;
      const heading = element("div", "plugin-project-component-head");
      heading.append(
        element("strong", "", local(component, "name")),
        badge(taxonomyLabel("kind", taxonomyProfile(component).kind), "project-component-kind")
      );
      row.append(heading);
      const role = local(component, "catalog_role") || local(component, "summary");
      if (role) row.append(element("p", "", role));
      if (component.canonical_repository) {
        const repository = element("a", "plugin-project-component-repository", `${copy().componentRepository} ↗`);
        repository.href = component.canonical_repository;
        repository.target = "_blank";
        repository.rel = "noopener noreferrer";
        row.append(repository);
      }
      list.append(row);
    });
    panel.append(list);
    return panel;
  }

  function compatibilityPanel(item) {
    const profile = item.compatibility;
    if (!profile) return null;
    const panel = element("section", `plugin-compatibility compatibility-${profile.status}`);
    const head = element("div", "plugin-compatibility-head");
    const statusLabel = compatibilityLabels[profile.status] || {
      en: valueLabel(profile.status), zh: valueLabel(profile.status)
    };
    head.append(
      element("span", "plugin-interface-label", copy().compatibility),
      badge(statusLabel[language()], `compatibility-status status-${profile.status}`)
    );
    const facts = element("dl", "plugin-compatibility-facts");
    [
      [copy().host, profile.host],
      ...(engineModel.profiles.get(item.id)?.bio === "implemented" ? [[language() === "zh" ? "实验实现" : "Prototype", "Bio-vLLM"],
        [language() === "zh" ? "规划发行版" : "Planned distribution", "vllm-hust-engine-bio"]] : []),
      [copy().versions, profile.versions?.join(" · ")],
      [copy().platforms, profile.platforms?.join(" · ")],
      [copy().models, profile.models?.join(" · ")]
    ].filter(([, value]) => value).forEach(([label, value]) => {
      const row = element("div");
      row.append(element("dt", "", label), element("dd", "", value));
      facts.append(row);
    });
    panel.append(head, facts);
    const requirements = local(profile, "requirements");
    if (requirements) {
      const note = element("p", "plugin-compatibility-note");
      note.append(element("strong", "", `${copy().requirements}: `), document.createTextNode(requirements));
      panel.append(note);
    }
    if (profile.followup_url) {
      const followup = element("a", "plugin-compatibility-followup", copy().followup);
      followup.href = profile.followup_url;
      followup.target = "_blank";
      followup.rel = "noopener noreferrer";
      panel.append(followup);
    }
    return panel;
  }

  function compatibilityDetails(item) {
    const profile = item.compatibility;
    if (!profile) return null;
    const block = element("section", "plugin-compatibility-details");
    const facts = element("dl", "plugin-component-facts compatibility-detail-facts");
    [
      ...(profile.python?.length ? [[copy().python, profile.python.join(" · ")]] : []),
      [copy().requirements, local(profile, "requirements")]
    ].filter(([, value]) => value).forEach(([label, value]) => {
      const row = element("div");
      row.append(element("dt", "", label), element("dd", "", value));
      facts.append(row);
    });
    if (!facts.children.length) return null;
    block.append(facts);
    return block;
  }

  function coverTone(item) {
    const role = `${item.id || ""} ${item.system_role || ""}`;
    if (/observ|telemetry|metric|trace/.test(role)) return "sky";
    if (/moe|expert|operator/.test(role)) return "forest";
    if (/quant|spars|compress|activation/.test(role)) return "violet";
    if (/spec|decod/.test(role)) return "indigo";
    if (/scheduler|qos|prefill|batch/.test(role)) return "ember";
    if (/kv|cache|transfer|offload/.test(role)) return "lagoon";
    return "graphite";
  }

  function indexModResults() {
    modResultsByComponent = new Map();
    const ensure = componentId => {
      if (!modResultsByComponent.has(componentId)) {
        modResultsByComponent.set(componentId, { integration: [], combinations: [], negative: [] });
      }
      return modResultsByComponent.get(componentId);
    };
    const records = {
      integration_records: new Map(modEvidence.integration_records.map(row => [row.id, row])),
      combination_effects: new Map(modEvidence.combination_effects.map(row => [row.id, row])),
      negative_results: new Map(modEvidence.negative_results.map(row => [row.id, row]))
    };
    [
      ["integration_records", "integration"],
      ["combination_effects", "combinations"],
      ["negative_results", "negative"]
    ].forEach(([bindingKey, targetKey]) => {
      Object.entries(modResultBindings[bindingKey]).forEach(([recordId, componentIds]) => {
        const record = records[bindingKey].get(recordId);
        if (!record) return;
        componentIds.forEach(componentId => ensure(componentId)[targetKey].push(record));
      });
    });
  }

  function modEvidenceSummary(item) {
    const results = modResultsByComponent.get(item.id);
    if (!results) return null;
    if (item.evidence_level === "retest_pending") {
      const panel = element("section", "plugin-mod-results-summary");
      panel.append(
        element("strong", "plugin-mod-results-title", copy().retestPending),
        element("span", "plugin-mod-results-pending", copy().retestPendingCopy)
      );
      return panel;
    }
    const total = results.integration.length + results.combinations.length + results.negative.length;
    if (!total) return null;
    const panel = element("section", "plugin-mod-results-summary");
    panel.append(element("strong", "plugin-mod-results-title", copy().measuredResults));
    const counts = element("div", "plugin-mod-results-counts");
    [
      [copy().singleResults, results.integration.length],
      [copy().combinationResults, results.combinations.length],
      [copy().compatibilityResults, results.negative.length]
    ].filter(([, count]) => count).forEach(([label, count]) => {
      const counter = element("span", "plugin-mod-results-count");
      counter.append(element("strong", "", String(count)), document.createTextNode(label));
      counts.append(counter);
    });
    panel.append(counts);
    return panel;
  }

  function appendResultFact(container, label, value) {
    if (!value || (Array.isArray(value) && !value.length)) return;
    const publishableText = input => String(input)
      .replace(/gennova(?:-hust)?[a-z0-9-]*/gi, language() === "zh" ? "vLLM-HUST 测试批次" : "vLLM-HUST test batch")
      .replace(/stateaxis[a-z0-9-]*/gi, language() === "zh" ? "旧宿主路径" : "legacy host path");
    const row = element("p", "plugin-mod-result-fact");
    row.append(element("strong", "", `${label}: `), document.createTextNode(
      Array.isArray(value) ? value.map(publishableText).join(" · ") : publishableText(value)
    ));
    container.append(row);
  }

  function resultRecord(title, id, facts) {
    const publishableLabel = value => String(value)
      .replace(/gennova(?:-hust)?[a-z0-9-]*/gi, language() === "zh" ? "vLLM-HUST 测试批次" : "vLLM-HUST test batch")
      .replace(/stateaxis[a-z0-9-]*/gi, language() === "zh" ? "旧宿主路径" : "legacy host path");
    const record = element("details", "plugin-mod-result-record");
    const summary = element("summary");
    summary.append(element("strong", "", publishableLabel(title || id)), element("code", "", publishableLabel(id)));
    record.append(summary);
    facts.forEach(([label, value]) => appendResultFact(record, label, value));
    return record;
  }

  function resultGroup(title, rows, render) {
    if (!rows.length) return null;
    const group = element("section", "plugin-mod-result-group");
    group.append(element("h4", "", `${title} · ${rows.length}`));
    rows.forEach(row => group.append(render(row)));
    return group;
  }

  function modEvidenceDetails(item) {
    const results = modResultsByComponent.get(item.id);
    if (!results) return null;
    const panel = element("section", "plugin-mod-results-details");
    if (item.evidence_level === "retest_pending") {
      panel.append(
        element("h3", "", copy().retestPending),
        element("p", "plugin-mod-result-fact", copy().retestPendingCopy)
      );
      if (item.public_effect_url) {
        const source = element("a", "plugin-public-effect-link", `${copy().resultSource} ↗`);
        source.href = item.public_effect_url;
        source.target = "_blank";
        source.rel = "noopener noreferrer";
        panel.append(source);
      }
      return panel;
    }
    panel.append(element("h3", "", copy().measuredResults));
    const single = resultGroup(copy().singleResults, results.integration, row => resultRecord(
      row.name, row.id, [
        [copy().positive, row.positive],
        [copy().negative, row.negative],
        [copy().qualification, row.boundary]
      ]
    ));
    const combinations = resultGroup(copy().combinationResults, results.combinations, row => resultRecord(
      row.combination, row.id, [
        [copy().baseline, row.baseline],
        [copy().result, row.effect],
        [copy().quality, row.quality],
        [copy().qualification, row.qualification]
      ]
    ));
    const negative = resultGroup(copy().compatibilityResults, results.negative, row => resultRecord(
      row.name, row.id, [
        [copy().scope, row.scope],
        [copy().result, row.result],
        [copy().doNotRepeat, row.do_not_repeat],
        [copy().reopenRequires, row.reopen_requires]
      ]
    ));
    [single, combinations, negative].filter(Boolean).forEach(group => panel.append(group));
    if (modEvidence.source?.report_url) {
      const source = element("a", "plugin-public-effect-link", `${copy().resultSource} ↗`);
      source.href = "./data/mod-test-evidence.json";
      source.target = "_blank";
      source.rel = "noopener noreferrer";
      panel.append(source);
    }
    return panel.children.length > 1 ? panel : null;
  }

  function performancePanel(result) {
    const panel = element("div", "plugin-performance");
    const zh = language() === "zh";
    const format = value => `${value >= 0 ? "+" : ""}${value.toFixed(2)}%`;
    const measured = result && Number.isFinite(result.gain);
    const value = measured ? format(result.gain) : (zh ? "诊断记录" : "Diagnostic record");
    panel.append(element("strong", measured && result.gain < 0 ? "performance-negative" : "", value));
    if (measured) {
      panel.append(element("span", "", [
        result.modelLabel,
        local(result, "setting_label"),
        zh ? "输出吞吐" : "Output throughput"
      ].filter(Boolean).join(" · ")));
      const aggregationNote = local(result, "aggregation_note");
      if (aggregationNote) panel.append(element("span", "plugin-performance-aggregation", aggregationNote));
      if (result.runtimeBase) {
        const ascend = result.runtimeBase["vllm-ascend"] || result.runtimeBase.vllm_ascend;
        panel.append(element("span", "plugin-performance-runtime",
          `vLLM ${result.runtimeBase.vllm.slice(0, 7)} · Ascend ${ascend.slice(0, 7)}`));
      }
      const matchedSetting = result.source === "frontier";
      const link = element("a", "plugin-public-effect-link", matchedSetting ? (zh ? "设定 ↗" : "Setting ↗") : (zh ? "实测 ↗" : "Evidence ↗"));
      link.href = matchedSetting
        ? `./leaderboard-runs.html?setting=${encodeURIComponent(result.cohortId)}#settings`
        : result.url;
      link.target = matchedSetting ? "" : "_blank";
      link.rel = matchedSetting ? "" : "noopener noreferrer";
      link.title = matchedSetting
        ? (zh ? "C1/2/4/8/16 吞吐比的几何平均。" : "Geometric mean of C1/2/4/8/16 throughput ratios. ")
          + result.comparisons.map(row => `C${row.concurrency}: ${format(row.gain)}`).join(" · ")
        : [...new Set(result.published_comparisons.map(row => row.scope))].join(" · ");
      panel.append(link);
      if (matchedSetting && result.url) {
        const evidence = element("a", "plugin-raw-evidence-link", zh ? "原始来源 ↗" : "Original source ↗");
        evidence.href = result.url;
        evidence.target = "_blank";
        evidence.rel = "noopener noreferrer";
        panel.append(evidence);
      }
    }
    return panel;
  }

  function formatReviewValue(value) {
    if (value === undefined || value === null || value === "") return null;
    if (Array.isArray(value)) return value.join(", ");
    if (typeof value === "object") {
      return Object.entries(value).map(([key, item]) => `${key}=${formatReviewValue(item)}`).join(" · ");
    }
    return String(value);
  }

  function modTestReview(item, result) {
    const panel = element("section", "plugin-test-review");
    panel.append(element("h3", "plugin-test-review-title", copy().testReview));
    const review = result?.review;
    const notice = element("p", review?.normalized
      ? "plugin-test-review-status normalized"
      : "plugin-test-review-status incomplete",
    review?.normalized ? copy().normalizedReview : (review ? copy().legacyReviewWarning : copy().noReviewCell));
    panel.append(notice);

    const facts = element("dl", "plugin-component-facts plugin-test-review-facts");
    const appendFact = (label, value) => {
      const formatted = formatReviewValue(value);
      if (!formatted) return;
      const row = element("div");
      row.append(element("dt", "", label), element("dd", "", formatted));
      facts.append(row);
    };

    if (review?.normalized) {
      const configuration = review.configuration || {};
      const parameters = configuration.parameters || {};
      const hardware = configuration.hardware || {};
      const protocol = review.benchmark_protocol || {};
      appendFact(copy().testModel, result.modelLabel);
      appendFact(copy().testEngine, [configuration.engine, configuration.engine_version].filter(Boolean).join(" · "));
      appendFact(copy().testHardware, hardware.label
        ? `${hardware.label} × ${hardware.accelerator_count || 1}` : null);
      appendFact(copy().testTopology, [
        `TP${parameters.tensor_parallel_size}`,
        `PP${parameters.pipeline_parallel_size}`,
        `DP${parameters.data_parallel_size}`,
        parameters.expert_parallel ? "EP" : null
      ].filter(value => value && !value.endsWith("undefined")).join(" · "));
      appendFact(copy().testLimits, [
        parameters.dtype,
        parameters.max_model_len != null ? `max_model_len=${parameters.max_model_len}` : null,
        parameters.max_num_seqs != null ? `max_num_seqs=${parameters.max_num_seqs}` : null,
        parameters.max_num_batched_tokens != null ? `max_num_batched_tokens=${parameters.max_num_batched_tokens}` : null,
        parameters.gpu_memory_utilization != null ? `memory_utilization=${parameters.gpu_memory_utilization}` : null,
        parameters.block_size != null ? `block_size=${parameters.block_size}` : null
      ].filter(Boolean).join(" · "));
      appendFact(copy().testGraph, [
        parameters.graph_mode,
        parameters.graph_capture_sizes?.length
          ? `capture=${parameters.graph_capture_sizes.join(",")}` : null,
        parameters.mtp_draft_tokens != null ? `MTP=${parameters.mtp_draft_tokens}` : null,
        parameters.async_scheduling != null ? `async=${parameters.async_scheduling}` : null,
        parameters.prefix_caching != null ? `prefix_cache=${parameters.prefix_caching}` : null,
        parameters.enable_chunked_prefill != null ? `chunked_prefill=${parameters.enable_chunked_prefill}` : null
      ].filter(Boolean).join(" · "));
      appendFact(copy().testRuntime, parameters.runtime_base_commits);
      appendFact(copy().testWorkload, [
        protocol.protocol_id,
        protocol.prepared_workload_sha256
          ? `sha256=${protocol.prepared_workload_sha256}` : null,
        protocol.tokenizer_fingerprint
          ? `tokenizer=${protocol.tokenizer_fingerprint}` : null
      ].filter(Boolean).join(" · "));
      appendFact(copy().testTiming, [
        review.measurement_seconds != null ? `${review.measurement_seconds}s` : null,
        parameters.warmup_policy,
        review.sampling_date_utc
      ].filter(Boolean).join(" · "));
      appendFact(copy().testMetric, [
        review.metric,
        review.aggregation,
        review.concurrencies?.length ? `C=${review.concurrencies.join("/")}` : null,
        review.evidence_aggregation
      ].filter(Boolean).join(" · "));
      if (parameters.launch_command_redacted) {
        const command = element("details", "plugin-test-command");
        const pre = element("pre");
        pre.append(element("code", "", parameters.launch_command_redacted));
        command.append(element("summary", "", copy().launchCommand), pre);
        panel.append(facts, command);
      } else {
        panel.append(facts);
      }
    } else if (review) {
      appendFact(copy().testModel, review.model_label || result.modelLabel);
      appendFact(copy().testMetric, review.metric);
      appendFact(copy().scope, review.scopes);
      panel.append(facts);
    }

    const links = element("div", "plugin-test-review-links");
    const protocolLink = element("a", "plugin-public-effect-link", `${copy().reviewProtocol} →`);
    protocolLink.href = "#mod-test-protocol";
    links.append(protocolLink);
    if (review?.normalized && result.cohortId) {
      const setting = element("a", "plugin-public-effect-link", language() === "zh" ? "精确设定 →" : "Exact setting →");
      setting.href = `./leaderboard-runs.html?setting=${encodeURIComponent(result.cohortId)}#settings`;
      links.append(setting);
    }
    // Legacy publications already expose their only raw source in the existing
    // performance/diagnostic panel.  Repeating it here makes one observation
    // appear to have two independent evidence entries.  A normalized cell has
    // a separate review contract, so its exact evidence remains useful here.
    if (review?.normalized && review.evidence_url) {
      const evidence = element("a", "plugin-public-effect-link", `${copy().effectSource} ↗`);
      evidence.href = review.evidence_url;
      evidence.target = "_blank";
      evidence.rel = "noopener noreferrer";
      links.append(evidence);
    }
    if (item.id === "vspec") {
      const example = element("a", "plugin-public-effect-link", `${copy().mtp4Example} ↗`);
      example.href = "https://github.com/vLLM-HUST/vllm-hust-benchmark/tree/2e5af5cb84b8500dfa00c5799960803db4c1d5b3/reports/reproductions/native-mtp4-gamma4-20261027";
      example.target = "_blank";
      example.rel = "noopener noreferrer";
      links.append(example);
    }
    panel.append(links);
    return panel;
  }

  function publicEffectPanel(item) {
    const result = local(item, "public_effect");
    const inlineReview = item[`public_effect_detail_${language()}`];
    if (!result || !item.public_effect_status || (!item.public_effect_url && !inlineReview?.length)) return null;
    const panel = element("section", `plugin-public-effect effect-${item.public_effect_status}`);
    const head = element("div", "plugin-public-effect-head");
    const statusLabel = publicEffectLabels[item.public_effect_status] || {
      en: valueLabel(item.public_effect_status), zh: valueLabel(item.public_effect_status)
    };
    head.append(
      element("strong", "plugin-public-effect-title", copy().publicEffect),
      badge(statusLabel[language()], `effect-status status-${item.public_effect_status}`)
    );
    const finding = element("p", "", result);
    const concise = result.length <= (language() === "zh" ? 105 : 215);
    const caution = ["not-beneficial-in-tested-cell", "inconclusive", "neutral"].includes(item.public_effect_status);
    if (concise || caution) {
      panel.append(head, finding);
    } else {
      // Keep the full finding intact. A cut-off sentence can reverse a result's meaning.
      const report = element("details", "effect-report");
      const summary = element("summary");
      head.firstElementChild.textContent = language() === "zh" ? "结果与限制" : "Findings and limits";
      summary.append(...head.childNodes);
      report.append(summary, finding);
      panel.append(report);
    }
    if (item.public_effect_url) {
      const evidence = element("a", "plugin-public-effect-link", `${copy().effectSource} ↗`);
      evidence.href = item.public_effect_url;
      evidence.target = "_blank";
      evidence.rel = "noopener noreferrer";
      panel.append(evidence);
    }
    return panel;
  }

  function installationStatus(item) {
    if (item.compatibility?.status !== "source_scaffold") return null;
    const panel = element("section", "plugin-install-state unavailable");
    panel.append(
      element("strong", "", copy().notInstallable),
      element("p", "", copy().notInstallableReason)
    );
    return panel;
  }

  // Keep archived documentation and measurements distinct from the repository and its issue history.
  const publicRecordRoot = "https://github.com/vLLM-HUST/llm-workloads-and-benchmarks/blob/74a6e9a09482233dc5ab7d9a6bb57e2ea71d3e4b/";
  const publicRecords = {
    "extension-manager": {
      zh: "公开支持矩阵 · 2026-09", en: "Public support matrix · Sep 2026",
      href: "https://github.com/vLLM-HUST/vllm-hust-docs/blob/main/operations/extension-manager-support-matrix-20260901.md"
    },
    "vllm-hust-bidkv": {
      zh: "公开五项复核 · 2026-11", en: "Public five-task audit · Nov 2026",
      href: publicRecordRoot + "reports/tech-outcomes-20261117/bidkv/final-audit-20261116/README.md"
    },
    "pegaflow-hust": {
      zh: "公开五项实测 · 2026-11", en: "Public five-task results · Nov 2026",
      href: publicRecordRoot + "reports/tech-outcomes-20261117/pegaflow/five-results-v1/README.md"
    },
    "vllm-hust-opset": {
      zh: "公开 GDN 实测 · 2026-12", en: "Public GDN results · Dec 2026",
      href: publicRecordRoot + "reports/opset-qwen35-gdn-prepost-20261215/README.md"
    },
    "vllm-hust-prefill-microflow": {
      zh: "公开 FA 配对实测 · 2026-10", en: "Public paired FA results · Oct 2026",
      href: publicRecordRoot + "reports/vllm-hust-midterm-20261019/microflow-school028/README.md"
    },
    "vllm-hust-kv-materialization-arrival-control": {
      zh: "公开 Qwen3.5 实测存档", en: "Public archive · Qwen3.5 results",
      href: publicRecordRoot + "archive/mod-git-20261022/website-source-vllm-hust-website/snapshot/docs/FRONTIER-QWEN35-KV-MATERIALIZATION.md"
    },
    "vllm-hust-kv-transfer-observability": {
      zh: "公开插件清单存档", en: "Public archive · plugin manifest",
      href: publicRecordRoot + "archive/mod-targeted-20261023/manager-experiments/snapshot/experiments/real_mod_composition/artifacts/h2-real-source-augmentation-20261013/kv-transfer-observability-manifest.json"
    },
    "vllm-hust-request-lifecycle-profiler": {
      zh: "公开 README 存档", en: "Public archive · README",
      href: publicRecordRoot + "archive/mod-targeted-20261023/profiler-entry-docs/snapshot/README.md"
    },
    "vllm-hust-scheduler-policy-lab": {
      zh: "公开 README 存档", en: "Public archive · README",
      href: publicRecordRoot + "archive/mod-targeted-20261023/manager-experiments/snapshot/experiments/real_mod_composition/artifacts/h2-remaining-surfaces-oracle-20261013/snapshots/scheduler-policy-lab-README.md"
    },
    "request-throttling-controller": {
      zh: "公开 R11 限流实测", en: "Public R11 throttling results",
      href: "https://github.com/vLLM-HUST/llm-workloads-and-benchmarks/blob/08a41eb21c22ec356f96f63e14275c9725921663/reports/controller-r11-20261227/README.md"
    }
  };

  function appendPublicRecord(footer, repository) {
    const prefix = "https://github.com/vLLM-HUST/";
    if (!repository?.startsWith(prefix)) return;
    const record = publicRecords[repository.slice(prefix.length)];
    if (!record) return;
    const link = element("a", "plugin-repository plugin-public-record", record[language()] + " ↗");
    link.href = record.href;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    footer.append(link);
  }

  function renderCard(item, projectItems = [item], releaseItems = []) {
    const isUpstreamFork = item.repository_relationship === "upstream_sync_fork";
    const taxonomy = taxonomyProfile(item);
    const card = element(
      "article",
      `plugin-card workshop-card workshop-${item.artifact_type} workshop-tone-${coverTone(item)}${isUpstreamFork ? " upstream-fork-card" : ""}`
    );
    card.id = item.id;
    card.dataset.projectComponentCount = String(projectItems.length);
    const cover = element("div", "workshop-cover");
    const displayName = local(item, "catalog_project_name") || local(item, "name");
    const initials = item.catalog_mark || displayName.split(/\s+/).map((part) => part[0]).join("").slice(0, 3).toUpperCase();
    cover.append(
      element("span", "workshop-cover-type", taxonomyLabel("kind", taxonomy.kind)),
      element("strong", "workshop-cover-mark", initials)
    );
    const top = element("div", "plugin-card-top");
    const launcher = quickStart(item);
    if (launcher) top.append(launcher);
    const badges = element("div", "plugin-badges");
    badges.append(
      badge(taxonomyLabel("kind", taxonomy.kind), `taxonomy-kind kind-${taxonomy.kind}`),
      badge(taxonomyLabel("lifecycle", taxonomy.lifecycle), `taxonomy-lifecycle lifecycle-${taxonomy.lifecycle}`)
    );
    if (releaseItems.length && !["lumina", "bio"].includes(selectedEngine)) {
      const zh = language() === "zh";
      const releaseId = currentRelease.id.toUpperCase();
      if (releaseItems.length === 1 && releaseItems[0].id === item.id) {
        const condition = releaseCondition(releaseItems[0].condition);
        badges.prepend(badge([condition ? releaseId : (zh ? `${releaseId} 启用` : `${releaseId} enabled`), condition]
          .filter(Boolean).join(" · "), "release-component"));
      } else {
        badges.prepend(badge(zh ? `${releaseId} 启用 ${releaseItems.length} 项` : `${releaseItems.length} enabled in ${releaseId}`,
          "release-component"));
      }
    }
    if (isUpstreamFork) badges.prepend(badge(copy().forkBadge, "upstream-fork"));
    const engineTag = engineBadge(item);
    if (engineTag) badges.prepend(engineTag);
    top.append(badges);

    const summary = local(item, "catalog_project_summary") || local(item, "summary");
    const description = element("p", "plugin-summary", summary);
    card.append(cover, top, element("h3", "", displayName), description);
    if (summary.length > (language() === "zh" ? 50 : 98)) {
      const expand = element("button", "summary-toggle");
      expand.type = "button";
      description.id = item.id + "-summary";
      expand.setAttribute("aria-controls", description.id);
      function setExpanded(expanded) {
        description.classList.toggle("compact", !expanded);
        expand.setAttribute("aria-expanded", String(expanded));
        expand.textContent = language() === "zh"
          ? (expanded ? "收起介绍" : "完整介绍")
          : (expanded ? "Show less" : "Full description");
      }
      setExpanded(false);
      expand.addEventListener("click", () => setExpanded(description.classList.contains("compact")));
      card.append(expand);
    }
    const performance = performanceResults.get(item.id);
    if (isPerformanceCandidate(item) && Number.isFinite(performance?.gain)) {
      card.append(performancePanel(performance));
    }
    const measuredResults = modEvidenceSummary(item);
    if (measuredResults) card.append(measuredResults);
    const publicEffect = publicEffectPanel(item);
    if (publicEffect) card.append(publicEffect);
    const compatibility = compatibilityPanel(item);
    // Keep status visible; full runtime identities and requirements remain expandable.
    if (compatibility) card.append(compatibility.querySelector('.plugin-compatibility-head').cloneNode(true));
    const installState = installationStatus(item);
    if (installState) card.append(installState);
    const community = communityPanel(item)
      || document.getElementById(`community-${item.id}`)?.content.firstElementChild.cloneNode(true);
    const repositoryMetrics = community?.querySelector(".plugin-repo-metrics");
    repositoryMetrics?.remove();
    if (community) card.append(community);
    const projectComponents = projectComponentsPanel(projectItems, item.id);
    const phases = phaseTags(item);
    const scenarios = scenarioTags(item);
    const details = element("details", "plugin-technical-details");
    details.append(element("summary", "", copy().details));
    const detailBody = element("div", "plugin-technical-body");
    if (/^[a-f0-9]{40}$/.test(item.source_observation?.revision || "")) {
      const observation = item.source_observation;
      const label = language() === "zh" ? "实现更新" : "Implementation update";
      const scope = language() === "zh" ? "原有验证仅适用于原测版本" : "Existing evidence applies only to the tested revision";
      detailBody.append(element("p", "plugin-source-update",
        [label, observation.version, observation.revision.slice(0, 12), scope].filter(Boolean).join(" · ")));
    }
    if (phases) detailBody.append(phases);
    if (scenarios) detailBody.append(scenarios);
    if (projectComponents) detailBody.append(projectComponents);
    if (repositoryMetrics) detailBody.append(repositoryMetrics);
    if (compatibility) detailBody.append(compatibility);
    const measuredResultDetails = modEvidenceDetails(item);
    if (measuredResultDetails) detailBody.append(measuredResultDetails);
    const inlineReview = item[`public_effect_detail_${language()}`];
    if (inlineReview?.length) {
      const review = element("section", "plugin-test-review");
      review.append(element("h3", "plugin-test-review-title", copy().testReview));
      inlineReview.forEach(text => review.append(element("p", "", text)));
      detailBody.append(review);
    } else {
      detailBody.append(modTestReview(item, performance));
    }
    if (performance?.diagnostic_only) {
      const records = performance.observations.filter(row =>
        row.diagnostic_only && row.modelLabel === performance.modelLabel);
      for (const row of records) {
        const label = local(row, "setting_label")
          || (language() === "zh" ? "历史吞吐诊断原件" : "Historical throughput diagnostic");
        const link = element("a", "plugin-public-effect-link", `${label} ↗`);
        // Published comparisons can inherit the evidence URL from the entry.
        link.href = row.review?.evidence_url || row.url || performance.url;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        const diagnostic = element("div", "plugin-diagnostic-record");
        diagnostic.append(link);
        const note = local(row, "aggregation_note");
        if (note) diagnostic.append(element("p", "", note));
        detailBody.append(diagnostic);
      }
    }
    const compatibilityDetailsBlock = compatibilityDetails(item);
    if (compatibilityDetailsBlock) detailBody.append(compatibilityDetailsBlock);
    const facts = element("dl", "plugin-component-facts");
    [
      [copy().identity, taxonomyLabel("kind", taxonomy.kind)],
      [copy().capability, taxonomyLabel("capability", taxonomy.capability)],
      [copy().phases, (taxonomy.phases || []).map((phase) => taxonomyLabel("phases", phase)).join(" · ")],
      [copy().lifecycle, taxonomyLabel("lifecycle", taxonomy.lifecycle)],
      [copy().evidenceState, taxonomyLabel("evidence", taxonomy.evidence)],
      [copy().planes, item.execution_planes.map(valueLabel).join(" · ")],
      [copy().delivery, valueLabel(item.delivery_model)],
      [copy().ownership, valueLabel(item.ownership)],
      ...(local(item, "upstream_owner") ? [[copy().upstreamOwner, local(item, "upstream_owner")]] : []),
      ...(item.maintainers?.length ? [[item.contribution_scope === "local_adaptation" ? copy().adaptationMaintainers : copy().maintainers, item.maintainers.map((name) => `@${name}`).join(" · ")]] : []),
      [copy().repositoryRelationship, valueLabel(item.repository_relationship)],
      [copy().evidence, valueLabel(item.evidence_level)]
    ].forEach(([label, value]) => {
      const row = element("div");
      row.append(element("dt", "", label), element("dd", "", value));
      facts.append(row);
    });
    detailBody.append(facts);

    if (item.integration_contracts.length) {
      const contracts = element("div", "plugin-contracts typed-contracts");
      contracts.append(element("span", "plugin-interface-label", copy().contracts));
      item.integration_contracts.forEach((contract) => contracts.append(element("code", "", contract)));
      detailBody.append(contracts);
    }
    const surfaces = item.integration_surfaces || [];
    if (surfaces.length) {
      const surfaceList = element("div", "plugin-contracts integration-surfaces");
      surfaceList.append(element("span", "plugin-interface-label", copy().surfaces));
      surfaces.forEach((surface) => surfaceList.append(element("code", "", surface)));
      detailBody.append(surfaceList);
    }
    details.append(detailBody);
    card.append(details);

    const footer = element("div", "plugin-card-footer");
    footer.append(element("span", "plugin-kind", taxonomyLabel("capability", taxonomy.capability)));
    if (item.upstream_repository) {
      const upstream = element("a", "plugin-repository upstream", `${copy().upstream} ↗`);
      upstream.href = item.upstream_repository;
      upstream.target = "_blank";
      upstream.rel = "noopener noreferrer";
      footer.append(upstream);
    }
    if (item.bonus_url === "./bonus.html#" + item.id) {
      const bonus = element("a", "plugin-repository", language() === "zh"
        ? "Bonus · 样例与性能对照 →" : "Bonus · Examples and timings →");
      bonus.href = item.bonus_url;
      footer.append(bonus);
    }
    if (item.documentation_url) {
      const detailsLink = element("a", "plugin-repository", language() === "zh" ? "项目介绍 →" : "Project details →");
      detailsLink.href = item.documentation_url;
      footer.append(detailsLink);
    }
    appendPublicRecord(footer, item.canonical_repository);
    if (item.repository_visibility === "private") {
      footer.append(element("span", "plugin-repository withheld", language() === "zh" ? "私有仓库" : "Private repository"));
    } else if (item.canonical_repository) {
      const link = element("a", "plugin-repository", `${copy().repository} ↗`);
      link.href = item.canonical_repository;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      footer.append(link);
    } else {
      footer.append(element("span", "plugin-repository withheld", copy().noRepository));
    }
    card.append(footer);
    return card;
  }

  function renderBoundaries() {
    if (!adjacent) return;
    adjacent.replaceChildren();
    const boundaries = language() === "zh" ? [
      ["Plugin bundle", "负责交付、校验、启停与治理，不定义 scheduler、KV 或 platform 业务协议。"],
      ["KV connector", "连接 vLLM 的调度器、执行进程与外部状态系统。"],
      ["Control plane", "在 vLLM 进程外做跨实例决策，只通过版本化 action/receipt bridge 接入。"]
    ] : [
      ["Plugin bundle", "Handles delivery, validation and activation. The host defines scheduler, KV and platform protocols."],
      ["KV connector", "Connects the vLLM scheduler and workers to a state system."],
      ["Control plane", "Makes cross-instance decisions outside vLLM and integrates only through versioned action/receipt bridges."]
    ];
    boundaries.forEach(([title, summary]) => {
      const card = element("article", "adjacent-card");
      card.append(element("span", "plugin-code", copy().boundaries), element("h3", "", title), element("p", "", summary));
      adjacent.append(card);
    });
  }

  function renderPortfolio() {
    if (!portfolio || !repositoryCatalog || !repositoryStatus) return;
    const query = search.value.trim().toLowerCase();
    const publicRepositories = portfolio.repositories.filter(
      (repository) => repository.public_surface === true
    );
    const visible = publicRepositories.filter((repository) => [
      repository.name,
      repository.portfolio_domain,
      repository.repository_role,
      repository.relation_to_runtime,
      repository.lifecycle,
      repository.successor || "",
      repository.canonical_artifacts.join(" "),
      repository.component_ids.join(" ")
    ].join(" ").toLowerCase().includes(query));

    repositoryCatalog.replaceChildren();
    const domains = [...new Set(
      publicRepositories.map((item) => item.portfolio_domain)
    )].sort((left, right) => {
      if (left === "foundation_repositories") return -1;
      if (right === "foundation_repositories") return 1;
      return 0;
    });
    domains.forEach((domain) => {
      const repositories = visible.filter(
        (item) => item.portfolio_domain === domain
      );
      if (!repositories.length) return;
      const section = element("section", "repository-domain");
      const heading = element("div", "repository-domain-head");
      heading.append(
        element("h3", "", domainTitle(domain)),
        element("strong", "", String(repositories.length).padStart(2, "0"))
      );
      const grid = element("div", "repository-grid");
      repositories.forEach((repository) => {
        const card = element(
          "article",
          repository.archive_classification === "completed_and_migrated"
            ? "repository-card completed-archive-card"
            : "repository-card"
        );
        const top = element("div", "plugin-card-top");
        top.append(element("span", "plugin-code", repositoryValueLabel(repository.repository_role)));
        const badges = element("div", "plugin-badges");
        badges.append(
          badge(repositoryValueLabel(repository.lifecycle), `status-${repository.lifecycle}`)
        );
        top.append(badges);

        const name = element("a", "repository-name", repository.name);
        name.href = repository.url;
        name.target = "_blank";
        name.rel = "noopener noreferrer";
        const facts = element("dl", "plugin-component-facts");
        [
          [copy().relation, repositoryValueLabel(repository.relation_to_runtime)],
          [copy().artifacts, repository.canonical_artifacts.join(" · ")]
        ].forEach(([label, value]) => {
          const row = element("div");
          row.append(element("dt", "", label), element("dd", "", value));
          facts.append(row);
        });
        if (repository.successor) {
          const row = element("div");
          const successor = element("a", "repository-successor", repository.successor);
          successor.href = `https://github.com/${repository.successor}`;
          successor.target = "_blank";
          successor.rel = "noopener noreferrer";
          row.append(element("dt", "", copy().successor), element("dd", "", successor));
          facts.append(row);
        }
        const summary = element("p", "repository-summary", repository.canonical_artifacts[0]);
        card.append(top, name, summary, facts);

        if (repository.component_ids.length) {
          const components = element("div", "plugin-contracts");
          repository.component_ids.forEach((id) => {
            components.append(element("code", "", id));
          });
          card.append(components);
        }
        const footer = element("div", "plugin-card-footer");
        appendPublicRecord(footer, repository.url);
        if (footer.childElementCount) card.append(footer);
        grid.append(card);
      });
      section.append(heading, grid);
      repositoryCatalog.append(section);
    });
    repositoryStatus.textContent = visible.length
      ? `${visible.length} ${copy().repositories}`
      : copy().repositoryEmpty;
  }

  const reset = document.querySelector("[data-reset-filters]");
  reset.addEventListener("click", () => {
    resetCatalogFilters();
    renderFilters();
    renderDiscoveryNavigation();
    renderCatalog();
    document.querySelector('.mod-advanced').open = false;
    search.focus();
  });

  function renderBioCandidates(query) {
    const panel = document.getElementById("bio-candidates");
    const zh = language() === "zh";
    const visible = (selectedEngine === "bio" || (query && selectedEngine === "all")) &&
      ["all", "engine"].includes(selectedProduct) && selectedType === "extensions" &&
      selectedPhase === "all" && selectedScenario === "all" && !selectedModel;
    const matches = visible ? (engineModel.bio?.candidates || []).filter(c =>
      ("vllm-hust-engine-bio " + c.name + " " + c.id).toLowerCase().includes(query)) : [];
    panel.hidden = !matches.length;
    panel.replaceChildren();
    if (matches.length) {
      const title = element("h2", "", zh ? "Bio 候选 MOD · 待独立验证" : "Bio candidates · Independent validation pending");
      title.id = "bio-candidates-title";
      const list = element("dl", "");
      for (const item of matches) {
        const row = element("div", "");
        row.id = "bio-" + item.id;
        if (location.hash === "#" + row.id) row.setAttribute("aria-current", "location");
        row.append(element("dt", "", item.name), element("dd", "", zh ? item.reason_zh : item.reason_en));
        list.append(row);
      }
      panel.append(title, list);
    }
    return matches.length;
  }

  function renderCatalog() {
    reset.disabled = selectedEngine === "all" && !search.value && selectedType === "extensions" &&
      selectedPhase === "all" && selectedScenario === "all" && !selectedModel;
    const query = search.value.trim().toLowerCase();
    const candidateCount = renderBioCandidates(query);
    const visible = scopedProjects().filter((project) => {
      const matchesComponent = project.items.some((item) => {
        const itemScenarios = workloadNavigation.plugins[item.id] || [];
        const matchesPhase = selectedPhase === "all"
          || (taxonomyProfile(item).phases || []).includes(selectedPhase);
        const matchesScenario = selectedScenario === "all"
          || itemScenarios.includes(selectedScenario);
        return matchesSelectedType(item) && matchesPhase && matchesScenario
          && itemSearchText(item).includes(query);
      });
      const item = project.primary;
      const matchesModel = !isPerformanceCandidate(item) || !selectedModel
        || (performanceResults.get(item.id)?.modelLabel === selectedModel
          && (Number.isFinite(performanceResults.get(item.id)?.gain)
            || performanceResults.get(item.id)?.diagnostic_only));
      return matchesComponent && matchesModel;
    }).map((project) => ({
      ...project,
      releaseItems: project.items.map(item => currentComponents.get(item.id)).filter(Boolean),
      kind: selectedType === "extensions"
        ? taxonomyProfile(project.primary).kind
        : selectedType
    }));

    const expandedCards = new Set([...catalog.querySelectorAll('.plugin-card')]
      .filter(card => card.querySelector('.plugin-technical-details')?.open).map(card => card.id));
    const priority = { ready: 0, verified: 1, experimental: 2, external_service: 3, inspect_only: 4, source_scaffold: 5 };
    catalog.replaceChildren();
    let target = catalog;
    const appendGroup = (title, items, kind) => {
      if (!items.length) return;
      if (kind !== "current-release" && kind !== "lumina-text") items.sort((leftProject, rightProject) => {
        const left = leftProject.primary;
        const right = rightProject.primary;
        if (isPerformanceCandidate(left) && isPerformanceCandidate(right)) {
          const leftRank = priority[left.compatibility?.status] ?? 6;
          const rightRank = priority[right.compatibility?.status] ?? 6;
          return (window.PluginPerformance?.compare(left, right, performanceResults) || 0)
            || leftRank - rightRank || left.name.localeCompare(right.name);
        }
        return left.name.localeCompare(right.name);
      });
      const section = element("section", `plugin-category plugin-category-${kind}`);
      section.append(element("h2", "plugin-category-title", title));
      if (kind === "current-release") section.dataset.pinnedRelease = currentRelease.id;
      const grid = element("div", "plugin-grid workshop-grid");
      items.forEach((project) => {
        const card = renderCard(project.primary, project.items, project.releaseItems);
        card.querySelector('.plugin-technical-details').open = expandedCards.has(card.id);
        grid.append(card);
      });
      section.append(grid);
      target.append(section);
    };
    const groups = [
      ["runtime_mod", copy().runtimeMods],
      ["connector_mod", copy().connectorMods],
      ["tool_mod", copy().toolMods],
      ["control_plane", copy().controlPlanes],
      ["external_system", copy().externalSystems],
      ["retired", copy().retiredItems]
    ];
    ['engine', 'control-plane', 'continuum', 'archive'].forEach(product => {
      const matches = visible.filter(project => productView(project.primary) === product);
      const showPlan = selectedEngine === 'all' && product === 'continuum' && ['all', 'continuum'].includes(selectedProduct)
        && !query && selectedType === 'extensions' && selectedPhase === 'all' && selectedScenario === 'all';
      if (!matches.length && !showPlan) return;
      const [name, description, href] = productCopy(product);
      const section = element('section', 'mod-product-results');
      section.dataset.productScope = product;
      const header = element('header', 'mod-product-results-heading');
      const heading = element('div', '');
      heading.append(element('h2', '', name), element('p', '', description));
      header.append(heading);
      if (href) {
        const link = element('a', '', language() === 'zh' ? '查看主页 ↗' : 'Product home ↗');
        link.href = href;
        header.append(link);
      }
      section.append(header); target = section;
      if (selectedEngine === "bio") {
        for (const [stage, label] of [
          ["implemented", language() === "zh" ? "Bio 版 · 已实现（实验阶段）" : "Bio · Implemented (experimental)"],
          ["planned", language() === "zh" ? "Bio 版 · 规划接入" : "Bio · Planned integration"]
        ]) {
          appendGroup(label, matches.filter(project => project.items.some(item =>
            engineModel.profiles.get(item.id)?.bio === stage)), "bio-" + stage);
        }
        catalog.append(section);
        return;
      }
      const groupRelease = !["lumina", "shared"].includes(selectedEngine);
      const pinned = groupRelease ? matches.filter(project => project.releaseItems.length) : [];
      if (pinned.length) {
        const rank = project => Math.min(...project.releaseItems.map(item => item.rank));
        pinned.sort((left, right) => rank(left) - rank(right));
        const id = currentRelease.id.toUpperCase();
        appendGroup(language() === "zh" ? `${id} · 主引擎发布组合` : `${id} · Main engine release components`,
          pinned, "current-release");
      }
      let remaining = matches.filter(project => !pinned.includes(project));
      if (selectedEngine === "lumina" || selectedEngine === "hust") {
        const textMods = [engineModel.adapter, ...engineModel.workers]
          .map(item => remaining.find(project => project.primary.id === item?.id)).filter(Boolean);
        appendGroup(language() === "zh" ? "Lumina 文本服务 · 基于 vLLM-HUST R11" : "Lumina text serving on vLLM-HUST R11",
          textMods, "lumina-text");
        remaining = remaining.filter(project => !textMods.includes(project));
      }
      if (!groupRelease) {
        appendGroup(language() === "zh" ? "多模态独立进程" : "Standalone multimodal process",
          remaining.filter(project => matchesEngine(project, "other")), "lumina");
        appendGroup(engineLabels().shared, remaining.filter(project => matchesEngine(project, "shared")), "shared");
        catalog.append(section);
        return;
      }
      groups.forEach(([kind, title]) => {
        appendGroup(title, remaining.filter(project => project.kind === kind), kind);
      });
      if (showPlan) section.append(continuumPlan());
      catalog.append(section);
    });
    status.textContent = selectedProduct === 'continuum'
      ? (language() === 'zh' ? 'Continuum · 工作环境扩展规划' : 'Continuum · planned workspace extensions')
      : visible.length ? `${visible.length} ${copy().entries}` : copy().empty;
    if (selectedEngine === "bio" && candidateCount) {
      const implemented = visible.filter(project => engineModel.profiles.get(project.primary.id)?.bio === "implemented").length;
      const planned = visible.length - implemented;
      status.textContent = language() === "zh"
        ? `已实现 ${implemented} · 规划接入 ${planned} · `
        : `${implemented} implemented · ${planned} planned · `;
      const jump = element("a", "", language() === "zh" ? `优化候选 ${candidateCount} ↓` : `Candidates ${candidateCount} ↓`);
      jump.href = "#bio-candidates";
      status.append(jump);
    } else if (candidateCount) {
      status.textContent = language() === "zh"
        ? visible.length + " 项 MOD · 另有 " + candidateCount + " 项候选"
        : visible.length + " MODs · " + candidateCount + " separate candidates";
    }
    renderProductNavigation();
    const activeCount = window.EcosystemCatalog.summarize(registry, {schema_version: 'mod-taxonomy/v2', components: modTaxonomy}).total;
    const extraCount = catalogProjects().length - activeCount;
    const scope = element('p', 'plugin-catalog-scope', language() === 'zh'
      ? `公开 MOD ${activeCount} · 外部系统与归档项目 ${extraCount}`
      : `${activeCount} public MODs · ${extraCount} external or archived`);
    document.querySelector('.plugin-catalog-scope')?.remove();
    scope.hidden = selectedProduct !== 'all' || !reset.disabled;
    status.after(scope);
    if (more) {
      more.hidden = true;
    }
  }

  search.addEventListener("input", () => {
    if (registry) {
      renderDiscoveryNavigation();
      renderCatalog();
    }
    renderPortfolio();
  });
  modelSelect?.addEventListener("change", () => {
    if (!performanceData || !frontierData || !window.PluginPerformance) return;
    selectedModel = modelSelect.value;
    performanceResults = PluginPerformance.summarize(performanceData, frontierData, selectedModel || null);
    renderDiscoveryNavigation();
    renderCatalog();
  });
  function renderPageLabels() {
    const zh = language() === "zh";
    const values = {
      "plugins-search-label": zh ? "搜索" : "Search",
      "plugins-title": zh ? "MOD 目录" : "MOD catalog",
      "plugins-lede": zh ? "对照引擎组合，按适用范围筛选 MOD。" : "Compare engine configurations and filter MODs by scope.",
      "plugins-fact-items": zh ? "个公开 MOD" : "public MODs",
      "plugins-fact-runtime": zh ? "个兼容性已验证" : "compatibility verified",
      "plugins-fact-review": zh ? "个实验性或仅检查" : "experimental or inspection-only",
      "plugins-fact-publications": zh ? "项硬件或性能证据" : "hardware/performance evidence"
    };
    Object.entries(values).forEach(([id, value]) => {
      const node = document.getElementById(id);
      if (node) node.textContent = value;
    });
    if (modelSelect?.options.length) modelSelect.options[0].textContent = copy().allModels;
  }
  renderPageLabels();
  renderProductNavigation();
  search.placeholder = copy().searchPlaceholder;

  const supportsModTaxonomy = (taxonomy) => (
    taxonomy?.schema_version === "mod-taxonomy/v2"
    && taxonomy.components
    && typeof taxonomy.components === "object"
  );

  async function fetchModTaxonomy(url) {
    const request = async (target, cache) => {
      const response = await fetch(target, { cache });
      if (!response.ok) throw new Error(`MOD taxonomy request failed: ${response.status}`);
      return EngineMods.verified(response, target);
    };
    let taxonomy = await request(url, "no-cache").catch(() => null);
    if (supportsModTaxonomy(taxonomy)) return taxonomy;

    const refreshUrl = new URL(url, window.location.href);
    refreshUrl.searchParams.set("refresh", Date.now().toString());
    taxonomy = await request(refreshUrl, "reload");
    return taxonomy;
  }

  Promise.all([
    fetch(catalog.dataset.source, { cache: "no-cache" }).then((response) => {
      if (!response.ok) throw new Error(`ecosystem registry request failed: ${response.status}`);
      return EngineMods.verified(response, catalog.dataset.source);
    }),
    fetch(catalog.dataset.metadata, { cache: "no-cache" }).then((response) => {
      if (!response.ok) throw new Error(`Workshop metadata request failed: ${response.status}`);
      return response.json();
    }),
    fetch(workloadNavigationRoot.dataset.source, { cache: "no-cache" }).then((response) => {
      if (!response.ok) throw new Error(`Workload navigation request failed: ${response.status}`);
      return response.json();
    }),
    fetchModTaxonomy(catalog.dataset.taxonomy),
    (currentReleaseRoot ? EngineMods.read(currentReleaseRoot.dataset.source).catch(() => null) : Promise.resolve(null)),
    Promise.all([
      fetch("./data/mod-test-evidence.json?v=mod-catalog-20261106", { cache: "no-cache" }).then(response => { if (!response.ok) throw new Error("MOD evidence unavailable"); return response.json(); }),
      fetch("./data/mod-result-bindings.json?v=mod-catalog-20261106", { cache: "no-cache" }).then(response => { if (!response.ok) throw new Error("MOD result bindings unavailable"); return response.json(); })
    ]).then(([evidence, bindings]) => ({ evidence, bindings })),
    Promise.all([
      fetch("./data/plugin-performance.json?v=effects-20261030", { cache: "no-cache" }).then(response => { if (!response.ok) throw new Error("Performance metadata unavailable"); return response.json(); }),
      fetch("./data/leaderboard_frontier.json?v=ecpa-final-20261009", { cache: "no-cache" }).then(response => { if (!response.ok) throw new Error("Benchmark settings unavailable"); return response.json(); })
    ]).then(([data, frontier]) => ({ data, frontier })).catch(() => null)
  ])
    .then(([payload, metadata, navigation, taxonomy, releaseHistory, resultPublication, performance]) => {
      if (payload.schema_version !== "1.0" || payload.canonical_owner !== "vLLM-HUST/vllm-hust-benchmark" || !Array.isArray(payload.components)) {
        throw new Error("unsupported ecosystem registry");
      }
      if (metadata.schema_version !== "plugin-workshop-metadata/v1" || !metadata.plugins) {
        throw new Error("unsupported Workshop metadata");
      }
      if (navigation.schema_version !== "plugin-workload-navigation/v1" || !navigation.traits || !navigation.plugins) {
        throw new Error("unsupported workload navigation");
      }
      if (!supportsModTaxonomy(taxonomy)) {
        throw new Error(language() === "zh"
          ? "MOD 分类数据版本与页面不匹配，刷新后可重试。"
          : "The MOD classification data is temporarily out of date. Refresh the page and try again.");
      }
      if (resultPublication.evidence.schema_version !== "mod-test-evidence/v1"
        || resultPublication.bindings.schema_version !== "mod-result-bindings/v1") {
        throw new Error("unsupported MOD result publication");
      }
      registry = payload;
      modTaxonomy = taxonomy.components;
      engineModel = EngineMods.build(releaseHistory, registry, modTaxonomy);
      currentRelease = engineModel.release;
      currentComponents = engineModel.enabled;
      modEvidence = resultPublication.evidence;
      modResultBindings = resultPublication.bindings;
      indexModResults();
      performanceData = performance?.data;
      frontierData = performance?.frontier;
      if (performance && window.PluginPerformance) {
        try {
          performanceResults = PluginPerformance.summarize(performanceData, frontierData);
          if (modelSelect) {
            modelSelect.replaceChildren(new Option(copy().allModels, ""));
            PluginPerformance.models(performanceData, frontierData).forEach((model) => {
              modelSelect.append(new Option(model, model));
            });
          }
        } catch (error) {
          console.warn("Performance metadata unavailable:", error);
          performanceData = undefined;
          frontierData = undefined;
          performanceResults = new Map();
        }
      }
      workshopMetadata = metadata.plugins;
      workloadNavigation = navigation;
      renderPageLabels();
      search.placeholder = copy().searchPlaceholder;
      const catalogSummary = window.EcosystemCatalog.summarize(registry, taxonomy);
      document.querySelectorAll("[data-plugin-count]").forEach((node) => { node.textContent = String(catalogSummary.total); });
      const supported = catalogSummary.verified;
      const incubating = catalogSummary.evaluating;
      const evidence = catalogSummary.evidenced;
      const external = payload.components.filter((item) => item.artifact_type === "external_system").length;
      document.querySelectorAll("[data-runtime-count]").forEach((node) => { node.textContent = String(supported).padStart(2, "0"); });
      document.querySelectorAll("[data-review-target-count]").forEach((node) => { node.textContent = String(incubating).padStart(2, "0"); });
      document.querySelectorAll("[data-publication-count]").forEach((node) => { node.textContent = String(evidence).padStart(2, "0"); });
      document.querySelectorAll("[data-adjacent-count]").forEach((node) => { node.textContent = String(external).padStart(2, "0"); });
      renderFilters();
      renderDiscoveryNavigation();
      renderCatalog();
      renderBoundaries();
      revealCatalogAnchor();
    })
    .catch((error) => {
      status.textContent = (language() === "zh" ? "生态目录加载失败：" : "The ecosystem catalog could not be loaded: ") + error.message;
      status.title = error.message;
    });

  if (repositoryCatalog && repositoryStatus) {
    fetch(repositoryCatalog.dataset.source, { cache: "no-cache" })
      .then((response) => {
        if (!response.ok) {
          throw new Error(`repository portfolio request failed: ${response.status}`);
        }
        return response.json();
      })
      .then((payload) => {
        if (
          payload.schema_version !== "1.0"
          || payload.canonical_owner !== "vLLM-HUST/vllm-hust-benchmark"
          || !Array.isArray(payload.repositories)
        ) {
          throw new Error("unsupported repository portfolio");
        }
        portfolio = payload;
        search.placeholder = copy().searchPlaceholder;
        renderPortfolio();
      })
      .catch((error) => {
        repositoryStatus.textContent = language() === "zh"
          ? "仓库目录加载失败。"
          : "The repository portfolio could not be loaded. Check the canonical registry.";
        repositoryStatus.title = error.message;
      });
  }

  const renderLanguage = () => {
    renderPageLabels();
    renderProductNavigation();
    if (!registry) return;
    search.placeholder = copy().searchPlaceholder;
    renderFilters();
    renderDiscoveryNavigation();
    renderCatalog();
    renderBoundaries();
    renderPortfolio();
  };
  function revealCatalogAnchor() {
    if (!registry || !location.hash) return;
    let id;
    try {
      id = decodeURIComponent(location.hash.slice(1));
    } catch {
      return;
    }
    // Keep shared website links to former cards and candidates pointing at their owner.
    const owner = registry.components.find(item => isWorkshopMod(item) &&
      item.internal_component_ids?.some(key => id === key || id === "bio-" + key));
    if (owner) {
      id = owner.id;
      history.replaceState(history.state, "", "#" + id);
    }
    document.querySelector("#bio-candidates [aria-current]")?.removeAttribute("aria-current");
    if (engineModel.bio?.candidates.some(c => id === "bio-" + c.id)) {
      if (!document.getElementById(id)) {
        // A shared candidate link takes precedence over an incompatible product filter.
        if (!["all", "engine"].includes(selectedProduct)) {
          selectedProduct = "engine";
          const url = new URL(location.href);
          url.searchParams.set("product", selectedProduct);
          history.replaceState(history.state, "", url);
        }
        resetCatalogFilters();
        setEngine("bio");
        renderFilters();
        renderDiscoveryNavigation();
        renderCatalog();
      }
      const candidate = document.getElementById(id);
      candidate?.setAttribute("aria-current", "location");
      candidate?.scrollIntoView({block: "center"});
      return;
    }
    if (id === "plugin-catalog" || id === "engine-map") {
      document.getElementById(id).scrollIntoView();
      return;
    }
    if (currentReleaseRoot?.id === id && !currentReleaseRoot.hidden) {
      currentReleaseRoot.open = true;
      currentReleaseRoot.scrollIntoView();
      return;
    }
    const project = catalogProjects().find(({ items }) => items.some(item => item.id === id));
    if (!project) return;
    let target = document.getElementById(id);
    if (!target || !catalog.contains(target)) {
      if (!matchesProduct(project.primary)) {
        selectedProduct = 'all';
        const url = new URL(location.href);
        url.searchParams.delete('product');
        history.replaceState(null, '', url);
      }
      resetCatalogFilters();
      renderFilters();
      renderDiscoveryNavigation();
      renderCatalog();
      target = document.getElementById(id);
    }
    if (!target || !catalog.contains(target)) return;
    const details = target.closest('.plugin-technical-details');
    if (details) details.open = true;
    target.scrollIntoView();
    const controls = document.querySelector(".plugin-controls");
    const topBar = document.querySelector(".site-nav");
    const obstruction = controls && getComputedStyle(controls).position === "sticky"
      ? controls.getBoundingClientRect().bottom
      : (topBar?.getBoundingClientRect().bottom || 0);
    window.scrollBy(0, -obstruction - 12);
  }

  function revealReferenceAnchor() {
    const node = document.getElementById(location.hash.slice(1));
    if (!node) return;
    let expanded = false;
    for (let ancestor = node.parentElement; ancestor; ancestor = ancestor.parentElement) {
      if (ancestor.classList.contains('mod-reference')) { ancestor.open = true; expanded = true; }
    }
    if (expanded) requestAnimationFrame(() => node.scrollIntoView());
  }
  window.addEventListener('hashchange', revealCatalogAnchor);
  window.addEventListener('hashchange', revealReferenceAnchor);
  window.addEventListener('load', revealReferenceAnchor);
  window.addEventListener("vllm-hust-language-change", renderLanguage);
  window.addEventListener("vllm-hust:langchange", renderLanguage);
})();
