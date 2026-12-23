# [vLLM-HUST 网站](https://vllm-hust.sage.org.ai/)

**数据提交规则：本仓库不接受数据 PR。** 实验结果、曲线、矩阵、基线、价格依据、元数据与证据 必须 PR 到
[llm-workloads-and-benchmarks](https://github.com/vLLM-HUST/llm-workloads-and-benchmarks)。
网站只接收展示和代码变更。详见 [贡献规则](CONTRIBUTING.md)。

## 产品主页

- [Engine](https://vllm-hust.sage.org.ai/engine.html)：按场景展示主引擎与专用引擎。每款引擎单独说明组件、发布状态和验证范围。负责人：张书豪。
- [SAGE Control Plane](https://vllm-hust.sage.org.ai/control-plane.html)：统一服务入口、模型路由与调度。负责人：毛言粲。
- [Continuum](https://vllm-hust.sage.org.ai/continuum.html)：面向 Agent 的智能体工作环境（Agent
  Workspace），规划覆盖上下文与记忆、文件与产物、沙箱及任务恢复；目前为架构规划，张书豪暂任负责人，招募合适的负责人。

RTC（Request Throttling Controller）属于服务控制产品的请求限流与程序调度组件；其
[实现与实测](https://vllm-hust.sage.org.ai/controlplane/) 从服务控制页进入，不在产品导航中另列。

**MOD 是三个产品共同的扩展机制**，分别承载执行优化、服务策略、上下文与沙箱扩展。

三个产品页共用 `assets/product-layout.css` 和 `assets/product-layout.js`；服务控制与工作环境页共用
`assets/product-home.js`，全站入口由 `assets/site.js` 维护。中英文文案、交互流程和阶段状态应同步更新；KV 存储、分层缓存和传输归 Engine，
上下文、记忆、文件、沙箱保存与恢复归 Continuum，资源分配与服务调度归 Control Plane。浏览器回归
`scripts/verify_product_homepages_browser.py` 已接入 CI； 产品流程图为本地架构示意，不调用模型或模拟线上性能。

<!-- BEGIN:VERSION_META -->

**vllm-hust 项目概览** vllm-hust 围绕上游 vLLM 展开，聚焦国产算力适配、AGI4S 服务场景和 benchmark 驱动验证。

## Project Highlights

- ✅ **上游兼容入口**：围绕 vLLM 兼容接口组织 CLI、服务与 benchmark 链路
- ✅ **国产算力使能**：面向 Ascend 等国产硬件扩展后端与部署能力
- ✅ **AGI4S 服务优化**：关注长上下文、工具调用与结构化输出场景
- ✅ **OpenAI 兼容 API**：完整支持 `/v1/chat/completions` 和流式响应
- ✅ **安装与依赖治理增强**：发布链路与版本一致性检查更稳健
- ✅ **Benchmark 驱动优化**：通过对比数据持续验证服务性能与稳定性

## Quick Start

请勿用下方 PyPI 包安装当前服务栈，它属于不同的版本组合；先查阅维护中的部署指南，选择经过验证的 core/plugin/镜像组合。

```bash
# 获取部署工具（并不直接安装运行时）
git clone https://github.com/vLLM-HUST/vllm-hust-dev-hub.git
```

[部署运维指南](https://github.com/vLLM-HUST/vllm-hust-dev-hub/blob/main/docs/sage-mate-production-runtime.md)

_该区块由 `data/version_meta.json` 驱动，运行 `python scripts/sync_version_meta.py` 自动更新。_

<!-- END:VERSION_META -->

## Version Metadata Maintenance

网站从固定的
[benchmark 发布目录](https://github.com/vLLM-HUST/llm-workloads-and-benchmarks/tree/main/website-publication)
读取 `data/version_meta.json`。`Sync Version Metadata` 每六小时或手动运行，按已审核的元数据生成上方简介和部署指引。 内容有变化时，工作流只为
README 发起更新。详见[维护流程](docs/VERSION_METADATA.md)。

## 引擎与 MOD

[MOD 目录](https://vllm-hust.sage.org.ai/plugins.html#engine-map)和引擎页通过 `assets/engine-mods.js` 共用组件
ID 和启用条件。主引擎组合取自默认稳定版的 `full_acceptance.enabled_components`。宿主兼容性只用于筛选，不代表随版启用。 引擎 MOD
以项目主组件为准，每个项目只计入一类。

按实现入口归类。跨引擎通用包括具有多套宿主适配器的项目，以及可脱离特定引擎使用的工具或策略函数，具体范围见卡片。 vLLM-HUST
适配按核心与昇腾后端的接入接口认定，保留各版本的适用限制。其他宿主包括独立进程、其他引擎及仅有示例或接口定义的项目。新增引擎时应按独立发布清单核对组件及条件，不沿用主引擎的组合。

[Lumina 组合](https://vllm-hust.sage.org.ai/plugins.html?product=engine&engine=lumina#plugin-catalog)中的文本适配器、Block
KV 和 U2 Ops 均接入 vLLM-HUST R11，归入「vLLM-HUST 适配」。两项优化分别使用自己的 Worker，依赖文本适配器，尚未作为同一组合验收。独立多模态 MOD 使用
torch-npu，归入「其他宿主」。扩展管理器归入「跨引擎通用」。

### MOD 目录核对

新增项目时核对默认分支的包入口、扩展清单、独立 Worker、连接器、控制器和引擎内的 MOD
注册表。逐个检查子目录中的独立安装包。同包的可选入口列入卡片的接入接口，保留原始名称供搜索。只有宿主和安装方式确实独立的组件才单独计数。

在 benchmark 发布源中同步维护组件、分类、负载导航和制作者信息。对照 `mod-implementation-review.json`
记录已审查的入口、提交和适用条件。目录测试核对登记信息，浏览器测试再验证公开投影中每个核查项目只显示一次、私有仓库不提供直接访问链接。公开页面检查无法发现尚未登记的新仓库，组织盘点还需使用有相应读取权限的仓库清单。

## 扩展任务 MOD

[扩展任务 MOD](https://vllm-hust.sage.org.ai/bonus.html) 只收录国重大项目指南之外的任务专用 MOD。

例如多模态生成、程序搜索和 Scientist-vLLM 科学模型表征。

模型兼容性、平台基线和通用性能优化留在各自的目录中。正式 B0/B1 测试流程保持独立。

在 benchmark 确认任务范围后，为公开的 `runtime_mod` 设置 `ecosystem.json` 的 `bonus_url` 为 `./bonus.html#<id>`。使用同一
MOD ID 在 `website-publication/data/bonus/catalog.json` 中提供 `entries` 样例，或在 `tasks` 下提供带同名 MOD 来源的
`example`。仅引用 MOD 的测试不会自动入选。 复验用例与研发计时分开记录。没有配对时省略 `timing`，不填估计值。页面校验发布清单中三个文件的字节数与 SHA256。 核验入口见
`scripts/verify_public_pages_browser.py` 和 `scripts/verify_plugin_effects_browser.py`。

## 首页应用展示

- [Sage Mate 学术分身](https://twin.sage.org.ai/) 提供研究方向、课题组和公开资料问答。
- [vLLM-HUST Workstation](https://ws.sage.org.ai/) 提供模型服务、对话与实时推理指标。
- [自动研报系统](https://lab.sage.org.ai/auto-research-report-website/) 提供推理研究日报、技术专题和按题调研。

三个应用在首页并列展示，入口地址由 `assets/product-catalog.js` 维护。生态详情页保留各应用的介绍。

## 导航与历史归档

站标返回首页。产品、MOD 目录、性能数据、社区和资源共用 `assets/site.js` 中的导航定义，页脚从同一份清单生成。
[历史归档](https://vllm-hust.sage.org.ai/archive.html) 收录报告和版本入口、新闻、会议及议题评审。
旧的新闻、会议和议题地址保留跳转，分享链接中的查询参数和定位标记继续有效。

## Public evaluation entry points

| To look up                                                     | Start here                                                                                                                             |
| -------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| Formal B0/B1 comparison and evidence for each B1 release       | [B0/B1 release comparison](https://vllm-hust.sage.org.ai/b0-b1.html)                                                                   |
| Designated datasets, test procedure and evaluation clients     | [Datasets and test guide](https://vllm-hust.sage.org.ai/dataset-introductions.html)                                                    |
| Published measurements, coverage and evidence by configuration | [Dataset validation matrix](https://vllm-hust.sage.org.ai/dataset-validation.html)                                                     |
| Topic 4 test procedure and historical reports                  | [Topic 4 test plan](https://vllm-hust.sage.org.ai/test-plan.html), [report archive](https://vllm-hust.sage.org.ai/report-history.html) |

For a reproducible citation, record the selected release, the applicable test configuration and the
linked evidence. The site's
[deployment provenance](https://vllm-hust.sage.org.ai/deployment-provenance.json) records the
presentation and benchmark source revisions serving those links.

## Architecture And Planning Notes

- vLLM 实际运行时架构与 9 个子任务映射：`docs/ARCHITECTURE_TASK_MAPPING.md`
- 首阶段实施优先级与验证清单：`docs/IMPLEMENTATION_PRIORITIES.md`

## Benchmark Publication And Preview

Production Pages assembles `vllm-hust-benchmark/website-publication` at a reviewed full commit,
checks its byte identities, applies the pinned public visibility projection, runs browser checks,
and deploys the resulting artifact. The source checkout contains historical evidence and build
outputs as well as presentation code. The assembled public artifact defines the served file set.

`.github/benchmark-publication.toml` owns the reviewed publication and visibility-policy revisions.
After reviewing a benchmark commit, update the corresponding revision in that file and run
`python scripts/update_benchmark_publication.py --write`, then
`python scripts/update_benchmark_publication.py --check`. CI checks all consuming workflow pins.
Dataset navigation retains its independent content hashes in
`scripts/assemble_dataset_entrypoints.py`.

The scheduled `Prepare Benchmark Data Artifact` workflow validates the legacy leaderboard snapshot
set and saves a preview artifact. It is a separate maintenance consumer, alongside the production
Pages workflow. Each target-bound baseline must match its registered runtime version. A `vllm-hust`
candidate retains its own engine version and transport addresses while matching the target's model,
hardware and workload parameters. Host, port and local model path follow benchmark's runtime-only
override rules.

The legacy leaderboard paints the bundled snapshot first, then checks GitHub in the background.
Hugging Face remains available as an explicit compatibility source. This matches
`assets/hf-data-loader.js`; older HF-first instructions in historical data documentation describe
the previous publication process.

[Repository maintenance and artifact ownership](docs/REPOSITORY_MAINTENANCE.md).

## Historical Leaderboard Export Contract

website does not ingest raw compare directories and does not hand-edit benchmark rows.

The dataset validation results surface is a separate, read-only path. The independent fixed-machine
validation service runs after a PR, then publishes a versioned result artifact for the website to
display at [`dataset-validation.html`](dataset-validation.html). The website does not trigger that
service and does not perform evaluation, admission, publication, or merge-gate work. The frontend
contract and empty local fixture are documented in
[`data/DATASET_VALIDATION_RESULTS.md`](data/DATASET_VALIDATION_RESULTS.md). The existing leaderboard
snapshot chain below remains a legacy compatibility surface until its replacement data contract is
explicitly migrated; it must not be used as the dataset validation service contract.

The historical standard leaderboard export chain is:

1. Any benchmark pipeline that exports standard leaderboard artifacts (`leaderboard_manifest.json` +
   `*_leaderboard.json`)
1. Snapshot publish in `vllm-hust-benchmark/leaderboard-data/snapshots`
1. HF publish from the same benchmark snapshot files to `intellistream/vllm-hust-benchmark-results`
1. Website sync workflow publishes a privacy-sanitized projection of those benchmark snapshots for
   offline/static fallback; machine-specific absolute paths never cross the public boundary:
   - `data/leaderboard_single.json`
   - `data/leaderboard_multi.json`
   - `data/leaderboard_historical.json` (recovered trend-only records)
   - `data/leaderboard_compare.json`
   - `data/last_updated.json`

The current source priority is described above. `leaderboard_compare.json` provides neutral
engine-vs-engine head-to-head views.

Leaderboard version rendering follows a split UI contract:

- The main table stays compact for scanability.
- Expanded details stay richer for provenance and reproduction.
- Design rule and regression anchor: `docs/VERSION_METADATA.md#leaderboard-version-display-contract`

`leaderboard_compare.json` now also carries a mandatory hard-constraint snapshot derived from
validated entries:

- single-chip effective utilization >= 90%
- typical scene throughput >= 2x baseline and TTFT/TPOT reduction > 20%
- long-context (>=32K) throughput + TTFT/TPOT P95/P99 stability
- single-business token-cost reduction >= 30% with high multi-tenant utilization

All hard-constraint records must declare `constraints.scenario_source = vllm-benchmark`, using the
vLLM benchmark inheritance path as the accountable scenario and dataset source.

## Repository Quickstart

本仓库提供统一的 `quickstart.sh` 模式入口：

- `--standard`：标准模式，依赖优先从 PyPI 安装（稳定/发布导向）
- `--dev`：开发模式，在 standard 基础上尝试本地 editable 覆盖（使用 `--no-deps`）
- `requirements-dev.txt`：本地校验依赖单一来源，供 quickstart、CI 和 `scripts/validate-local.sh` 统一复用
- 安装前会执行同前缀包动态清理（默认前缀：`vllm-hust-website`）

```bash
# 查看帮助
./quickstart.sh --help

# 标准模式
./quickstart.sh --standard

# 开发模式（默认）
./quickstart.sh --dev

# 可选：跳过清理或 hooks
./quickstart.sh --dev --skip-cleanup --skip-hooks
```

> 注意：脚本不会创建 `venv/.venv`，请使用当前已配置的非-venv Python 环境。

## Local Validation

本地校验依赖以 `requirements-dev.txt` 为唯一声明源。首次进入仓库后，执行下面任一方式即可获得和 CI 一致的基础 Python 工具链：

```bash
# 推荐：同时安装校验依赖并配置 hooks
./quickstart.sh --dev

# 或者仅安装校验依赖
python3.11 -m pip install -r requirements-dev.txt
```

在本地提交前，如果你想尽量一次性对齐 CI 的 `validate` job，直接运行：

```bash
./scripts/validate-local.sh
```

这个脚本会依次执行：

- `pre-commit run --all-files`
- `pytest tests/ -v`
- hook 模板与 `quickstart.sh` 安装语句校验

要求：

- 需要 `python3.11`
- 优先使用当前环境里的 `pre-commit` / `pytest`
- 如果当前环境缺少这些工具，但本机有 `uv`，脚本会自动使用 `uv run --python 3.11 --with-requirements requirements-dev.txt ...`
  兜底，继续复用同一份依赖声明

## systemd --user 本地常驻

如果要把静态站点在本机以 `systemd --user` 常驻方式挂起来，而不是手动执行 `python3 -m http.server 8000`，仓库现在内置了最小管理脚本：

```bash
# 一次性安装 / 更新 service
./scripts/deploy_website_service.sh install-service

# 安装并立即重启到最新配置
./scripts/deploy_website_service.sh deploy

# 查看状态 / 日志
./scripts/deploy_website_service.sh status
./scripts/deploy_website_service.sh logs
```

默认行为：

- 绑定地址：`127.0.0.1`
- 端口：`8000`
- 根目录：当前仓库根目录
- systemd 服务名：`vllm-hust-website`

可选环境变量：

```bash
export WEBSITE_HOST=127.0.0.1
export WEBSITE_PORT=8000
export WEBSITE_ROOT_DIR=/path/to/vllm-hust-website
export WEBSITE_SYSTEMD_SERVICE_NAME=vllm-hust-website
```

## 冻结数据集标准

[数据集标准](./dataset-standard.html)读取已提交的 benchmark 发布源，显示任务数、每臂请求、生成预算、
抽样规则和校验下载。网站只维护展示代码；标准内容和新版本提交到 benchmark， 经现有固定来源装配、公开投影、浏览器验证和 Pages artifact 链路发布。
