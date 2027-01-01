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

## 14B 工具调用复核 · 14B tool call diagnostics

复核日期见 data/serving-coverage-v1.json 的 hermes_audit。以下数据只用于诊断。原有正式成绩、专项成绩和计时均保留。

@HERMES@

**τ² 空参数。** vLLM 0.18.0 的
[Hermes 流式分支](https://github.com/vllm-project/vllm/blob/v0.18.0/vllm/tool_parsers/hermes_tool_parser.py#L385-L410)
按真假值判断参数，显式空对象 `{}` 会被跳过。采集端未收到任何参数片段时只留下空串，τ² 严格解码 JSON 时中断。最终批次仅将零字节参数转为 `{}`。 两次误用模拟用户工具
`run_speed_test` 仍记为错误。前两批中断请求不计分。历史回执未保存逐帧内容和生成 token ID。下文的逐条核验使用本次复测新采集的证据。

**上游修复。** [vLLM #38168](https://github.com/vllm-project/vllm/pull/38168) 重写了增量处理，按参数文本长度传递差量。0.18.0
和 0.18.1 使用旧逻辑。0.19.0、0.30.0 及核验时的
[0.36.0](https://github.com/vllm-project/vllm/blob/770a0d5eab903ce8c34f7fd24334cb190dabae94/vllm/tool_parsers/hermes_tool_parser.py#L174-L202)
和
[main](https://github.com/vllm-project/vllm/blob/04eaaa35cab637a65c5d659ab188c4c0a61fe6c7/vllm/tool_parsers/hermes_tool_parser.py#L174-L202)
已包含修复。上表的分片对照覆盖无参、有参及两种调用顺序。仅在 CPU 验证解析器，简化外围依赖，未重测新版推理性能。

**ToolBench 第 608 题。** 在另一张同型号 910B2 上用原 0.18.0 配置重放五个历史前缀。每步各跑流式和非流式，输入和生成 token ID 逐步一致。
前三步解析正常。后两步生成的 `Finish` 参数字符串包含未转义的换行，均正常结束。流式仅保留非法参数前缀，非流式回退为普通文本。
这两步各额外重发一次原请求，再绕过解析器直接补全一次。直接补全生成的 token ID 与两条聊天路径相同，说明非法 JSON 已出现在模型输出中。 0.36.0
的解析器离线回放保留更多字符，仍无法得到合法参数。单独把换行转义为 `\n` 后，两步在两版本、两模式均可解析。 第 4 步提前选择 `Finish`，第 5
步才应结束。单独转义只增加有效提交和终止模式匹配，不能证明答案正确。

**复算。** results/hermes_diagnostics.csv 每行一个前缀，step 从 1 开始，log_index 从 0 开始。 inputs、outputs
为每次请求的输入、生成 token 数，分别乘 requests 后汇总。stream 和 nonstream 是服务实际返回的解析状态，replay 指新版解析器回放。
参数长度以字符计，空白代表没有相应调用或未做该项对照。

`stream_historical_fields_match`（JSON 中为 `historical_fields_match`）及
`nonstream_historical_fields_match` 分别比对本次流式、非流式与历史流式的工具名、参数、文本、停止原因和用量。流式五步均一致，非流式仅前三步一致。历史流式未存生成
token ID，逐 token 对照仅限本次重放。 脚本比对本次配对的 token 摘要、历史用量和专项计数，按两种模式核对原三题汇总，另外两题沿用原回执。
逐帧原文、生成序列和题面未随包公开。离线可复核汇总关系，不能据此重建原文或独立判分。

## 14B τ² 六题补充实验 · Supplemental 14B τ² retest

本次在同一张卡上依次运行原 0.18 环境和未打补丁的 0.30。正式成绩和专项原表不变。下表的参数统计取自客户端兼容处理之前。

@TAU14@

**计分复测。** 两版沿用相同的电信领域题目、顺序、模型和分词器，代理与模拟用户都使用 Qwen2.5-14B-Instruct。单卡 FP16、TP1、温度 0、并发 1，每题一次。YaRN
扩展倍数和服务上限相同，0.30 按要求显式声明扩展后的容量。版本、镜像摘要、随机种子与计数见 data/serving-coverage-v1.json 的 `tau14_retest`。计分批次为
`run18` 和 `run30`。双方首次生成分叉时，每题输入 ID 均相同，且该轮均无工具调用。

在 results/tau14_tasks.csv 中，original 是历史得分，reward18 和 reward30 是本次官方 ALL 评分复算结果。逐题计算时，action
为空就取环境断言 env，否则取 env 与 action 的乘积。reward_delta 为 reward30 减 original。只有一题得分发生变化。两版都通过了该题的环境断言，0.18
调用了 `transfer_to_human_agents`，0.30 未调用，动作检查失败。first_turn 和 first_token 从 1 开始。将兼容逻辑加回已保存的 0.30
答复，未改写任何参数，六题全部奖励明细一致。将其从 0.18 答复移除后，τ² 无法解码空串，没有有效总分。分差来自对话轨迹变化。样本量小，两版的运行环境也有差异，不能据此判定版本总体优劣。

**逐条核验。** 用历史回执重建请求并核对摘要。0.18 复测的文本、工具名、聚合参数、结束原因和用量都与历史回执一致。新采集的原始帧与 token ID 表明，所有目标调用都写出了
`"arguments":{}`，但 0.18 Hermes 流式增量都缺参数键，聚合得到零字节。只在送入评分客户端前补为 `{}`。模拟用户调用的工具无需参数，两次代理误用模拟用户工具的错误均保留。

results/tau14_calls.csv 中每行对应一个历史零字节调用。id、episode、message、request 从 1 开始，index 是从 0
开始的响应内工具下标。同一请求的多个工具共享一组 token 计数，按 request 去重求和。另将这些请求固定回放，`fixed18` 和 `fixed30` 的输入 ID 均匹配，生成 ID
是否一致见 same_output。raw18 和 raw30 表示生成的 JSON 参数，bytes18 和 bytes30 记录固定回放的流式参数字节数。stream30 记录 0.30
固定回放的解析状态。固定回放不计分，只对表中的目标调用计算空对象传递率，完整请求还包含带字段的调用。

**标签异常。** 未闭合的工具标签出现在第二个调用中。JSON 已完整生成，0.30 将后文也拼进了参数，形成非法 JSON。该异常未出现在 0.30 计分轨迹。CPU 上另将同一组 0.18 生成
ID 送给两版解析器，流式结果见 cpu18 和 cpu30，非流式结果见 nonstream18 和
nonstream30。两版非流式都未识别该异常响应中的两个调用。在诊断副本中只补上结束标签，0.30 即可解析两个空对象，0.18
流式仍漏传。包内仅提供脱敏记录供核计数和评分分项，未公开原始帧、token 序列和对话，不能据此重新解码或独立判题。

@FOLLOWUP_BEGIN@

### Hermes 上游解析器追踪 · Hermes upstream replay

@FOLLOWUP_TABLE@

**范围。** 本次仅在 CPU 上复用上述 0.18 复测保存的生成序列。我们抽取 Hermes 类，简化外围依赖，交叉核对直接调用和 Python
前端委派的结果。两项候选分别将对应的解析器类替换到所列 main 版本中。未启动完整服务，也未在 NPU 上重新推理。候选结果只适用于表中提交，不改变 τ² 计分或正式成绩。

**结果。** 所列稳定版和 main 的流式解析仍会将未闭合标签后的文字拼进参数。两项候选在所有测试分片下都能取出完整空对象。非流式路径仍漏掉该响应中的两个调用。合成对照 synthetic
使用合法 JSON、缺失结束标签和额外尾文。另一个反例 malformed_outer 使用
`{"name":"noop","arguments":{} garbage}`。两项候选对反例也返回空对象，因此仅凭提取成功无法断定整个工具调用合法。

**离线核对。** results/hermes_followup.csv 每个版本一行，revision 和 parser_blob 标识被测提交与解析器文件。对异常响应去掉 EOS 后，在每个相邻
token 之间切成两块，再按 intervals 中每个步长分别分片。分片方案总数 partitions 等于 token_splits 加步长个数。chunks_ok 与
chunks_invalid 之和应等于 partitions。流式按 stream_empty 与 stream_invalid、非流式按 nonstream_empty 与
nonstream_missing 分别核对目标调用数。离线包核算公开记录，不含原始序列。

The CPU check reused generated sequences from the 0.18 retest. It compared direct calls to the
extracted Hermes class with the Python delegation path using simplified dependencies. Each candidate
replaced only the corresponding class in the listed main snapshot. This experiment ran neither a
full service nor NPU inference. The results apply to the listed revisions and leave all scores
unchanged.

In streaming mode the stable and main snapshots included trailing text in the arguments. Both
candidates recovered the empty object across all tested partitions. Non-streaming still missed both
calls in the affected response. The synthetic case used complete JSON with a missing closing tag
followed by text. Both candidates also extracted an empty object from the malformed_outer
counterexample above. Successful argument extraction alone cannot establish that the enclosing call
is valid.

In results/hermes_followup.csv each row identifies a commit and parser blob. Exclude EOS and split
at every internal token boundary, then test each fixed stride in intervals. The sum of chunks_ok and
chunks_invalid equals token_splits plus the number of strides. Compare each mode against targets
separately. The package checks the published counts and excludes raw sequences.

@FOLLOWUP_END@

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

### 14B tool calls

See the bilingual table above and `hermes_audit` in data/serving-coverage-v1.json. In vLLM 0.18.0,
Hermes skipped explicit empty objects while streaming. With no argument delta, the collector
retained an empty string and the τ² JSON decoder failed. Only zero-byte arguments were mapped to
`{}`. The two agent attempts to use a simulator-only tool remained errors. Aborted batches were
excluded. The original archive lacks frames and token IDs. See the retest below for new frame-level
evidence. The upstream length-based fix in #38168 is present in 0.19.0, 0.30.0, 0.36.0 and the
checked main revision. The chunk tests cover four legal call patterns on CPU with simplified
dependencies. They do not measure inference performance.

For ToolBench 608, each row of results/hermes_diagnostics.csv pairs two chat modes on one archived
prefix using the original 0.18.0 configuration on another 910B2. Both modes produced identical token
IDs. Steps 1–3 parsed normally. At steps 4 and 5 the model already emitted unescaped line feeds in
`Finish` arguments. Streaming truncated the malformed text and non-streaming returned plain text.
Each of those steps also had an original-request repeat and a direct completion bypassing the
parser. The direct output token IDs matched both chat modes. Offline 0.36.0 replay retained more
characters but still failed to parse. Escaping line feeds alone restored parsing, but the fourth
step still finished too early. A valid submission does not establish answer correctness.

The CSV fields `stream_historical_fields_match` (JSON `historical_fields_match`) and
`nonstream_historical_fields_match` compare each mode against the archived stream. Tool name,
arguments, text, stop reason and usage agreed on all five streaming steps and only the first three
non-streaming steps. The archive lacks generated token IDs. Token equality refers only to this
replay.

Multiply inputs and outputs by requests per row and sum. Blank cells denote absent calls or controls
that were not run. The verifier checks paired digests, historical token counts and aggregate grades
with the other two G1 cases held fixed. Raw text and token sequences are excluded. All scores and
timings are unchanged.

### Supplemental 14B τ² retest

The bilingual tables above separate scored runs from fixed-request replay. See `tau14_retest` in
data/serving-coverage-v1.json for the configuration, seeds, image digest and counts. Both versions
ran sequentially on the same chip with Qwen2.5-14B-Instruct in both roles, FP16, TP1, temperature
zero, concurrency one and one trial per episode. The original 0.18 environment and stock 0.30 used
the same YaRN factor and served limit. Version 0.30 explicitly declared the extended capacity.

In results/tau14_tasks.csv, original is the historical reward. For each ALL rescore, use env when
action is blank, otherwise multiply env by action. reward_delta equals reward30 minus original. Only
one reward changed. Both runs passed the environment check. Version 0.18 called
`transfer_to_human_agents` while 0.30 missed the required action. At the first divergence in each
episode, prompt IDs matched and neither response invoked a tool. first_turn and first_token start at
one. Restoring the adapter on recorded 0.30 replies changed no arguments or rewards. Removing it on
0.18 replies led to a JSON decoding error and no valid score. The small sample and different
runtimes limit any general comparison.

Each row of results/tau14_calls.csv traces an original zero-byte call. Reconstructed requests
matched archived digests. Text, tools, aggregate arguments, stop reasons and usage matched the 0.18
rerun. Frame and token evidence comes from this retest. The model wrote explicit empty objects
throughout. The streaming parser in 0.18 omitted the argument key, leaving zero bytes. Only the
scored 0.18 run restored `{}` before the client decoded the arguments. Simulator tools needed no
parameters. Both agent tool errors remained errors.

The scored batches are run18 and run30. Separate fixed18 and fixed30 replays cover the same
historical requests with identical prompt IDs. Multiple tools in one response share token counts.
Count each request once when summing tokens. id, episode, message and request start at one. index
starts at zero. raw18 and raw30 record decoded arguments. bytes18 and bytes30 count streamed
argument bytes in fixed replay. stream30 describes the 0.30 replay. Additional calls with fields
share some responses and stay outside the target denominator.

In the exceptional response, the second tool call had complete JSON but lacked its closing tag.
Version 0.30 included trailing text in its arguments during fixed replay. This did not occur in its
scored run. Replaying the same 0.18 generated IDs on CPU yielded cpu18 and cpu30 for streaming,
nonstream18 and nonstream30 for non-streaming. Both non-streaming parsers missed both calls in that
response. Adding only the closing tag in a diagnostic copy recovered both empty objects in 0.30,
while 0.18 streaming still omitted them. The kit verifies projected counts and reward components.
Raw frames, token sequences and conversations remain private. All historical results stand.

@EXTRA_BEGIN@

## 其他实测与复核 · Additional experiments

本节各表均为补充，保留历史成绩。离线核对已发布的数值和统计关系。原始对话、生成序列和工具返回内容未公开，离线运行不会调用模型或执行工具。

- historical_tails.csv 根据封存请求的相对时钟和输出量复算 13 个工况。TTFT 和 TPOT 各自升序排列，第 `ceil(n × p / 100)` 项为第 p 百分位，从
  1 计数。在 measurements.csv 中仅填入 46 个空值，另核对了 6 个已有值。0.18 C8 属于历史窗口。
- hermes_calls.csv 和 hermes_segments.csv 分别列出计分轨迹的调用统计与闭合标签后非空正文。去掉首尾空白，按位置计数。23 条响应中有 24 段，其中 5
  段在两个调用之间。缺少结束标签的第 53 次调用另计。非空正文丢失没有出现在唯一降分题中。
- hermes_pairs.csv 记录同一张 910B2 上复用 23 个请求的流式与非流式对照。origin 和 request 标明历史来源，version 是重跑版本。same_ids
  同时要求这对重跑的输入和输出 ID 完全一致。分母取各次实际生成。
- hermes_replay.csv 与 hermes_partitions.csv 核对 CPU 解析器回放。matched 要求工具名和参数对象均正确，零字节不等于 `{}`。逐 token
  保留正文不代表多 token 分块时顺序一致。每次将一条非 EOS 序列切为两块，另送 EOS，exact 包括空白，permuted 统计可见字符调序。组合从 #51937
  起，仅叠加注明的引擎代码。data/serving-coverage-v1.json 中 extra_checks.sample 的两项是两个连续输入块，拼接时不加换行，预期正文为 A12D。
- hotpot_runs.csv 与 hotpot_items.csv 对照同一批 100 个 HotpotQA 固定菜单任务。每版本顺序为 a、b、c、d、e、f。a/d 用 96，b/c 用
  256，e/f 用 96 并在原系统提示末尾添加换行和 extra_checks.hotpot.reminder。first_same 比较首轮输入与 0.18 a 的 token
  ID。单题在各轮中按 id 对齐。未完成计零，F1 取 100 题均值。length_limit 表示已收到触及上限的响应，原探针将其排除在 ok 之外。

All eight tables are supplementary. The offline checks validate published values and relationships.
Raw conversations, token vectors and tool outputs are private. The verifier does not run a model or
invoke tools.

- historical_tails.csv recovers 46 missing TTFT and TPOT percentiles across 13 settings and checks
  six existing values. Sort each metric separately and use one-based rank `ceil(n × p / 100)`. The
  0.18 C8 window remains historical.
- hermes_calls.csv and hermes_segments.csv cover the two scored runs. Count nonblank spans by
  position after complete closing tags, trimming outer whitespace. Five of 24 spans occur between
  calls. The missing tag in call 53 is tracked separately. The only episode with a reward drop had
  no such spans.
- hermes_pairs.csv pairs streaming and non-streaming generations on one 910B2. origin and request
  identify the archived input. version identifies the new run. same_ids requires both prompt and
  generated IDs to agree within a pair. Count spans in each actual output.
- hermes_replay.csv and hermes_partitions.csv cover CPU parser replays. matched checks tool names
  and argument objects. Zero bytes do not encode `{}`. Split each sequence at every internal non-EOS
  token boundary and send EOS separately. exact includes whitespace. permuted counts visible text
  reordering. Apply the indicated engine changes to #51937. Feed the two extra_checks.sample chunks
  in data/serving-coverage-v1.json without an intervening newline. Expect A12D.
- hotpot_runs.csv and hotpot_items.csv cover 100 fixed-menu tasks per phase. Run a to f in order.
  Use 96 tokens for a/d and 256 for b/c. For e/f use 96 and append a newline plus
  extra_checks.hotpot.reminder to the original system prompt. first_same compares initial token IDs
  with 0.18 phase a. Align tasks by id, score unfinished tasks as zero and average F1 over all 100.
  A length_limit response was received but excluded from the probe's ok count.

### 可选回归用例 · Optional regression test

`replay/hermes-51937.patch` 只添加合成测试。复核记录无需运行本节。若有完整 vLLM 开发环境和 Qwen3-32B 分词器，可在 #51937 对应提交
[114df317](https://github.com/vllm-project/vllm/commit/114df3174757cd8fdb535c5b9a368885bf170f58)
的独立工作副本中试验。将下方文件路径换成已解压的补丁路径。单独迁移版预期未通过正文断言。我们在简化 CPU 环境装载了该函数和原分片助手，叠加 #72084 与 #75006
的相关改动后通过。未运行完整 vLLM 测试套件。

The patch adds only a synthetic test. The offline verifier does not apply it. With the full vLLM
development environment and Qwen3-32B tokenizer, use a separate checkout of the #51937 commit above.
Substitute the path to the extracted patch. Expect the content assertion to fail on the migration
alone. We loaded the test and upstream helper in a simplified CPU environment. The test passed with
both engine changes. The full upstream suite was outside this check.

```sh
git apply --check /path/to/replay/hermes-51937.patch
git apply /path/to/replay/hermes-51937.patch
.venv/bin/python -m pytest -q tests/tool_parsers/test_hermes_tool_parser.py::test_hermes_content_between_and_after_tool_calls
```

@EXTRA_END@

Benchmark revision · @REVISION@
