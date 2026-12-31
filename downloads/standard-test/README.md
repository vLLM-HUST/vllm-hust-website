# 固定参考 Engine 一键引导脚本

本脚本只复跑已冻结的参考 Engine 组合，不会自动装载任意 MOD。评估待测 MOD 时，请在执行指南中选择默认的 MOD 流程，使用项目实际执行器。

[官网下载 one_click.py](https://vllm-hust.sage.org.ai/downloads/standard-test/one_click.py)
和[查看固定版本源码](https://github.com/vLLM-HUST/vllm-hust-website/blob/0d0480c88975ec8498aa6895afb1031ba50dd0c0/downloads/standard-test/one_click.py)
都无需登录。这个公开引导脚本用于复跑历史 Engine r6，负责校验执行工具 r7 并启动工具包内同名的私有执行器。

- 引导脚本 SHA-256 为
  `395194f8ace873dc84d9fc18fd1d5143aefe1ca08f55bcd4ee99ae25fad96d3b`<!-- pragma: allowlist secret -->
- 私有 Engine 执行器固定在提交 `ceeff236d26e1922bc09448322defb7dcbf12b2d` <!-- pragma: allowlist secret -->
- [完整标准与执行指南](https://vllm-hust.sage.org.ai/dataset-standard.html?target=reference-engine) 提供配套 AI
  提示词和上述版本信息。

在独立目录保存引导脚本，运行前用 `sha256sum one_click.py` 核对文件。准备 Python 3.11+、双卡 Ascend 910B2、模型权重及固定 B1
SDK。原始数据需要另行取得访问权。

查看私有执行器源码和部署文档需登录有相应仓库读取权限的 GitHub 账号。下载固定工具包需提供有附件读取权限的 `GH_TOKEN` 或 `GITHUB_TOKEN`，也可用
`--env-file` 指定本地凭据文件。不要把凭据写进脚本、提示词或公开报告。

替换路径与物理卡号，使用全新结果目录运行以下命令。

```bash
python one_click.py \
  --model /path/to/model \
  --out /path/to/new-results \
  --b1-python /path/to/fixed-b1-sdk/bin/python \
  --physical-devices 0,1 \
  --datasets mmlu,hle,frontier,swe,terminal
```

快速检查将最后一行改为 `--datasets mmlu --performance-only`，仅测 MMLU200 性能。完整测试仍需运行五项。首次在本机执行须重新取得 C8 资格。下载脚本或执行
`--help` 不代表完成环境准备、推理测试或目标验收。
