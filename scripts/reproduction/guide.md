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

- ratios 比较输出吞吐。变化率按候选与对照的差值除以对照计算，以百分比展示。单卡费率与用卡数均相同时，单位成本比为对照吞吐 ÷ 候选吞吐。两列 recomputed 标明是否由 token
  数和计时独立复算。
- measurements 按版本、任务和运行侧列出 B0/B1 等数据。单臂、正式配对与开发对照不可拼接。rate_verified 表示核过输出数和实际耗时。reported_rate_only
  只保留报告速率。interval_arithmetic_verified 仅核算量区间的算术，timing_only_4.1_ineligible 不具备有效算量。SWE 与 Terminal
  的回放吞吐不代表解题通过率。不同表可能引用同一轮实验。
- sr_inputs 继续核查 measurements 中只给速率的 SR 数据。sr1_csv_count_and_report_clock
  用请求统计和报告计时复算。matching_control_metrics_only 只说明公开对照指标相符，未证明来自同一份封存。missing
  开头的状态列明缺少计数、计时或两者。未用报告速率反推输入。
- data/extra/reports 是基准仓库中 B0、B1 和 R8 至 R11 等归档的补充数字摘编。按 index.json 中的 SHA-256 对照
  snapshot.json，空值可能表示源文件本来为空或文本未导出。多个来源存在重叠，测量资格和最终成绩以官网对应版本为准。
- R5 在服务就绪前失败。R10 初版 4.1 沿用连续写回 V2 结果，后续补丁对照单列。初版 4.3 归档只有阶段汇总和已报窗口比，不能从中恢复逐窗口分位数。修订版的 32K
  全部窗口可核对。未将候选实验替换成正式结果。
- hle 分列原始、复判、补充三种口径。hle_diagnostics 是独立诊断，未决项不补分。accuracy 另核指定数据集矩阵的分组正确数和分母。
- validation 逐项保留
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
inapplicable fields. Shared observations are not independent trials. Reported-only rates lack counts
or times. No hardware qualification, inference, answer grading or official score change is
performed.

Benchmark revision · @REVISION@
