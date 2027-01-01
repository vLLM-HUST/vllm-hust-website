# vLLM-HUST 公开实测离线包

将 ZIP 完整解压到可写的空目录，在含有本文件和 verify.py 的目录打开终端。需要 Python 3.10 或更新版本。无需登录、联网、安装依赖、下载模型或访问加速卡。

```sh
python -I -B -X utf8 verify.py
```

在 Windows 也可将 python 换为 py，在 macOS 或 Linux 上可换为 python3。运行后应看到 PASS 和基准提交号。程序先检查
SHA256SUMS、文件内容和来源清单，再把复算结果与 expected 逐项比较，最后在 results 下生成
CSV。可以重复运行。若文件不一致，原文件会保留，请在新的空目录解压重试。请先用官网公布的 ZIP 摘要核对下载来源。

## 查看数据

- 50项公开复核清单.md 与 records.json 按编号对应官网。标为仅有相关资料的条目不能据此还原原件。
- sources.csv 列出发布清单的每一项及另外组装的入口文件。source_sha256 对应公开源文件，sha256 对应包内文件。表中 file
  为空的条目属于非测量资料、展示图文或工具，原件仍可按 source 在官网查看。
- data 和 assets/data 保留结构化测试数据、归档表和配置。摘编隐藏了本机路径、设备编号、个人归属和部分链接，省略值用 [omitted] 标记或删除相应字段。R9
  的压缩证据仅导出测量投影。报告内引用的网页、路径和校验值可能指向原归档。解读指标时以各工况的原始契约为准。
- snapshot.json 记录公开数据版本、可见性策略和补取报告的哈希。hle-evidence.json 保留匿名判定与盲审票。data/extra/r10-context.json
  区分早期稳定版和独立候选。补充证据与正式成绩分开。
- 本包覆盖官网公开测量及列明的补充报告。未发布的实验、原始题目、模型答卷、裁判全文、受限实现和服务日志不在包内。硬件复跑和独立重判需要额外条件。

## 复算表与边界

@COUNTS@

- 推荐先看 pair_inputs。每组都有两侧输出 token
  数、秒数、公布速率、复算速率与来源。变化率按候选与对照的差值除以对照计算，以百分比展示。单卡费率与用卡数均相同时，单位成本比为对照吞吐除以候选吞吐。verified_at_published_precision
  表示按原表的小数位核对。
- ratios 保留轻量版的显示精度。两列 recomputed 只说明单用 records.json 能否重算速率。完整包用附加证据逐侧复算，详见
  pair_inputs。两个表的变化率可能因原表舍入有细微差异。
- measurements 按版本、任务和运行侧列出 B0/B1 等数据。单臂、正式配对与开发对照不可拼接。rate_verified
  表示核过输出数和实际耗时，supplement_verified 使用补充来源，reused_control_verified
  表示核对了复用的原始对照。interval_arithmetic_verified 仅核算量区间的算术，timing_only_4.1_ineligible 不具备有效算量。SWE 与
  Terminal 的回放吞吐不代表解题通过率。不同表可能引用同一轮实验。
- sr_inputs 逐行说明 SR 的复算依据。分别用 SR1 请求分布、SR2 和 SR4 归档的输出长度分布及原始计时核对每秒输出量。对照组通过封存摘要确认来源，复用记录只计一次。
- sr_additional 单列 SR2 早期 C8、SR4 无配对的 C1 和裁判流量。SR2 裁判只有复算速率，传输量包括未解析响应，不能作为有效判分数。
- data/extra/sr/paired.json 收录项目对照、PegaFlow 的 C8 阶段记录、请求耗时和裁判统计以及 GDN 的 MMLU
  摘要。固定观测窗只计窗内输出，另列排空数。连续请求的正式阶段包含排空。各记录保留原计时口径。
- data/extra/reports 是基准仓库中 B0、B1 和 R8 至 R11 等归档的补充数字摘编。按 index.json 中的 SHA-256 对照
  snapshot.json，空值可能表示源文件本来为空或文本未导出。多个来源存在重叠，测量资格和最终成绩以官网对应版本为准。
- R5 在服务就绪前失败。R10 初版 4.1 沿用连续写回 V2 结果，后续补丁对照单列。初版 4.3
  归档只有阶段汇总和已报窗口比，可重算全程的平均输出速率。缺少早期逐窗计数和时钟，无法独立恢复逐窗口分位数。修订版的 32K 全部窗口可核对。未将候选实验替换成正式结果。
- hle 分列原始、复判、补充三种口径。hle_diagnostics 单列控制器、BF16 和 PegaFlow 的独立诊断，保留未决项，不补分。accuracy
  另核指定数据集矩阵的分组正确数和分母。
- replay 文件夹提供自备原件后的输入重建脚本。复算成绩无需运行这些脚本。重建时按子目录说明取得授权数据、分词器和对应依赖。企业原始请求、生成文本和原始日志不随包分发。
- serving.csv 逐格解释原有未测项。按 model、dataset、metric 定位。reused 引用具体配置中已有的实测， measured 为新增独立服务测试，specialist
  表示普通服务指标不适用，missing 表示缺输入， restricted 表示仅公开核验状态。查看 data/serving-coverage-v1.json 可核对取样、运行参数、来源和摘要。
  两个模型分别使用对应的分词器。InfiniteBench 仅测 math_find 首尾截断输入，BurstGPT 回放长度， BFCL、SchemaStore
  等只测文本服务。均不推断任务准确率。旧版 GSM8K 工程配对在 serving_history.csv 单列，三项吞吐和成功率按计数复算，两项延迟取原均值。
- 同一模型可以分多次启动服务。用 serving.csv 的 session 和 measured_at 核对每个批次对应的服务记录及日期。受限实测只提供配置、摘要和核验状态，不附企业数值或原文。
  其中 35B 补测 Prefix-Shared 与 Reuse-Conv，35B 和 14B 各补测一次 LongText。各取原顺序前 200 条。LongText 按模型分词后保留首尾各至多
  15,360 个 token，遇到不完整字符时向内调整，正文合计至多 30,720。此项只核对窗口化服务，不推断全长性能、准确率或缓存收益。
- 普通服务补测每批 200 个请求，不限制到达率，最多并行 16 个序列。TTFT 包括排队时间。以会话日志核对请求数、服务配置、时间范围和退出状态。
- 普通服务补测按成功次数及输入、输出 token 总量除以同一次压测的时长计算三项吞吐。成功率分母为计划数。 requests 每行依次是输入 token 数和首 token 延迟（秒）。TTFT
  取平均并换算为毫秒。固定输出长度下， TPOT 为客户端平均端到端时间减平均 TTFT 后除以每条输出 token 数减一。客户端预检不计入样本。
- specialist.csv 用 model、dataset、metric 对应 serving.csv 中的 60
  个专项格。每种模型各有五个专项，每个专项六项指标。普通服务表保留不适用状态，专项观测独立列出，不改变正式成绩或 B0/B1 配对。14B 纯文本模型无法接收 VisionArena
  原图，六个值留空并标记 unsupported。
- 同一专项的六行共用一组任务和请求计数，只计一次。planned 和 completed 为计划数和按协议走完流程的数量。ToolBench 计完整回放的轨迹，τ²
  计获得评分的对话，均不代表答对。calls 和 success 为模型请求总数和成功数。counts、scores、note_zh 和 note
  说明轨迹、工具调用或图像等专项核验结果与范围。请求成功并不保证任务答对。raw_sha256 标识原始结果，包内没有原文和模型回答，不能据此重新判题。
- 在 data/serving-coverage-v1.json 的 specialist 列表中，requests 各行依次为开始、首个有效输出、结束的相对秒数，输入和输出 token
  数，以及成功标记。失败时首个输出时间为空。三项吞吐用成功请求数、成功输出 token 数、成功输入与输出 token 总数分别除以最早开始到最晚结束的秒数，含失败请求和轮间间隔。成功率为
  success 除以 calls 后乘 100。
- 专项 TTFT 取成功请求首个有效输出时间减开始时间的均值。TPOT 仅统计至少输出两个 token 的成功请求，逐条用结束时间减首个有效输出时间，除以输出 token
  数减一，再对各条取平均。两项均从秒换算为毫秒。
- 服务端 token 增量用全部请求核对，τ² 另加 simulator_tokens 中的用户模拟用量。从 task_rows 逐题复核专项计数及分数。去重使用模型和数据集。τ²
  的请求表只计代理，计时包含各轮之间模拟用户的等待。视觉双向投票另计，SyFi 保留原始轮次长度。专项脚本、字段顺序、固定样本和评分边界见 replay/specialist/README.md。
- validation.csv 展示核对结果，original_status 记录原状态。引用已有配置时，不再算一次新实测。 validation_archive.csv 逐项保留
  passed、baseline_only、not_tested、not_applicable。未测、缺少候选和不适用均不填零。不同契约的同名任务分别列出。leaderboard
  逐项列出已发布指标，未重新评定参榜资格。trials 保留失败记录。
- 其他归档由清单逐文件核对，未逐项重做统计。所有检查均为离线核对，不能证明硬件资格或推理可重复性。

## Offline use

Extract the entire archive into an empty, writable directory. Run the command above next to
verify.py with Python 3.10 or later. Only the standard library is needed. Verify the ZIP digest on
the website first. PASS means that the input hashes, coverage checks and recalculated tables agree
with this snapshot. Outputs in results can be regenerated without overwriting different files.

The source inventory distinguishes published digests from sanitized exports. The tables cover paired
arithmetic, individual measurements, HLE grading stages and separate diagnostics, dataset quality
and coverage, published leaderboard metrics and tuning trials. Blanks indicate missing or
inapplicable fields. Shared observations are not independent trials. Use pair_inputs for rates
rebuilt from counts and elapsed times. The flags in ratios refer only to the lightweight export.
Rounded published rates may yield slightly different deltas. The SR tables identify reused controls
and distinguish judge traffic. No hardware qualification, inference, answer grading or official
score change is performed.

Use serving.csv to trace each former gap by model, dataset and metric. The resolved validation.csv
adds references, independent measurements, specialist applicability and restricted receipts. The
session and measured_at columns link tests to the corresponding server launch and observation date.
PAIO uses the first 200 rows in source order. LongText keeps up to 15,360 tokens from each end,
adjusting inward to complete character boundaries within a 30,720-token text budget. Only settings,
digests and verification status are available for controlled runs. No full-length, quality or cache
benefit claims follow. validation_archive.csv preserves the published cells. Linked controls recur
in different views. The ordinary service tests use fixed output lengths. Mean TPOT uses the client
mean end-to-end time minus mean TTFT, divided by output length minus one. The InfiniteBench subset
uses middle truncation. BurstGPT uses length replay. These measurements assess serving performance
only. Each new ordinary service run submits 200 requests with no arrival rate limit and at most 16
active sequences. TTFT includes queue time.

Join specialist.csv to the 60 specialist rows in serving.csv by model, dataset and metric. These
separate observations leave the ordinary cells inapplicable and the official comparisons unchanged.
The text-only 14B model cannot process VisionArena images. Its six unsupported values stay blank.
Count each group once, as its six metrics share the same task counts (planned and completed) and
model call counts (calls and success). For ToolBench, completed counts replayed traces. For τ², it
counts scored episodes, including zero rewards. The counts and scores objects and notes describe
task-specific checks. A successful model call says nothing about answer correctness. The raw result
digest identifies the source. This package does not include the original responses for independent
grading.

The verifier rebuilds counts and scores from task_rows. For τ², agent throughput includes
intervening user-simulator waits. The VisionArena order swap is separate. See
replay/specialist/README.md for inputs, columns and evaluation limits.

In data/serving-coverage-v1.json, each specialist request records start, first output and end in
relative seconds, then input tokens, output tokens and the success flag. Failed calls have no first
output time. Rates divide successful call and token totals by the wall time from the earliest start
to the latest end, including errors and gaps. Request success is 100 × success / calls. TTFT
averages first output minus start over successful calls. For successful calls with two or more
output tokens, compute (end − first output) / (output tokens − 1) per call, then average those
values for TPOT. Both latency metrics are converted to milliseconds.

Benchmark revision · @REVISION@
