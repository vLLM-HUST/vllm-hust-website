# 网站检查与外链巡检

## 提交与部署

PR、主分支和生产部署都在生成的公开站点上验证全部页面，包括子目录和跳转入口。390 像素使用深色，1440
像素使用浅色。检查标题、语言、脚本异常、本站请求、整页横向溢出、资源和片段导航。外站脚本、字体和图片不参与离线渲染，外链另行检查。页面不能靠删除入口来通过检查。计划下线时同步更新
`scripts/site_rules.py` 的发布范围、引用和对应测试。

保留既有来源锁定和正式版本检查。生产检查以公开投影为准。数据集、榜单、插件和 Controller 的动态入口另做浏览器验证。 `scripts/check_site_freshness.py`
防止已确认的旧地址和不正确的版本声明回流。正式升级推理版本或替换制品时，先复核发行记录，再同步更新该脚本、`scripts/check_downloads.py` 和测试中的版本边界。

R10 历史报告的原始 HTML 保持独立的证据地址和 SHA-256。构建时使用 `scripts/build_r10_view.py` 生成响应式阅读页
`/archive/r10.html`，原件下载保留源文件名。校验器从原始字节重建阅读页并逐字节核对，只允许线上交付末尾受限的单个 Cloudflare 统计标签。原件与下载的摘要见
`pages.json` 的 `archive`。阅读页额外验证 320 像素，溢出没有特例。

## 线上巡检

[Public site health](https://github.com/vLLM-HUST/vllm-hust-website/actions/workflows/public-site-health.yml)
每日北京时间 05:17 运行，也可以在 Actions 选择默认分支后点击 Run workflow。巡检只读，不能部署。检查线上页面、发布附件的 SHA-256 和从实际页面提取的外链。按固定
Git 提交合并核对文件树，对下载站只取必要的文件头。重定向逐跳校验。重要下载文件按固定清单核对完整摘要。对本轮已校验的下载，按完整地址（含版本参数）和预置 SHA-256
匹配并复用结果。失败项不会因重复探测而转为成功。

- 打开 Actions 运行摘要，下载 `production-site-health` 查看 `pages.json`、`external.json` 和
  `downloads.json`。构建阶段的 `build-site-health` 保存本次页面结果和链接清单。线上报告保留 30 天，构建报告保留 14 天。
- `broken` 包括复查后仍为 404 或 410 的公开入口、HTTPS 降级、固定提交缺文件和下载返回 HTML。发现确定错误或全部无法核实时，任务失败。按 `sources`
  定位页面，修正原始引用，提交后再跑一次巡检。
- `blocked`、`restricted`、`retry` 分别表示外站拦截、需要权限和待复查。它们单列告警，不计为已验证。若问题持续，核实权限和来源再决定是否迁移。CI
  不会自动删除链接或改变历史报告。

## 私有链接的只读授权

外链检查在独立 runner 上运行，不安装第三方库。仅主分支的 `site-link-audit` 环境在检查步骤注入以下细粒度只读令牌。仓库范围与
`scripts/check_external_links.py` 的 `GROUPS` 保持一致，不选全部仓库。只读 Metadata 为默认权限，不需要组织权限。到期前按相同范围轮换。

| 环境密钥                    | 资源所有者    | 选择范围                                                                                                                                                                                                                | 额外权限      |
| --------------------------- | ------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------- |
| SITE_VLLM_CONTENTS          | vLLM-HUST     | SuperLoad、pegaflow-hust、vllm-hust-bidkv、vllm-hust-colonels-moe、vllm-hust-engine                                                                                                                                     | Contents 只读 |
| SITE_VLLM_ISSUES            | vLLM-HUST     | vllm-hust-kv-transfer-observability                                                                                                                                                                                     | Issues 只读   |
| SITE_VLLM_METADATA          | vLLM-HUST     | extension-manager、vllm-ascend-mapped-kv-offload-hust、vllm-hust-kv-materialization-arrival-control、vllm-hust-opset、vllm-hust-prefill-microflow、vllm-hust-request-lifecycle-profiler、vllm-hust-scheduler-policy-lab | 无            |
| SITE_RIDE_METADATA          | RIDE-Lab      | SAGE                                                                                                                                                                                                                    | 无            |
| SITE_INTELLISTREAM_METADATA | intellistream | cccf-domestic-inference-engine-survey                                                                                                                                                                                   | 无            |

任一密钥配置后，所有受限仓库均须核验。配置完成时将环境变量 `SITE_AUDIT_REQUIRED` 设为 `true`，确保所有密钥缺失时也会失败。验证只调用 GitHub API
的固定读取端点，不跟随鉴权重定向，不向报告写入私有响应内容。没有配置时，受限目标只计入 `restricted`。

## 论文和登录入口

ComStar 的 DOI 必须指向对应 IEEE 文档，并与 Crossref 的题名、卷期、页码和出版方一致。IEEE 的人机验证响应单独注明，不能据此推断全文可访问。其他站点的 HTTP 202
仍为待复查。

对已知登录入口，验证登录页和目标一致。GitHub 工单入口必须返回原表单地址，其他链接意外跳转到登录页仍会告警。巡检不登录用户账号，也不提交工单。

## 在本地复核

使用 Python 3.12 和 Chromium。在仓库根目录运行以下命令。将 `PUBLIC` 换成已生成的站点目录，`--live` 用于复查正式域名。产物放在发布目录外。

```bash
python -m pip install playwright
python -m playwright install chromium
python scripts/check_site_freshness.py
python scripts/build_r10_view.py PUBLIC
python scripts/check_site.py --root PUBLIC --output ../audit-build
python scripts/check_site.py --live --output ../audit-live
python scripts/check_downloads.py --output ../audit-live/downloads.json
python scripts/check_external_links.py --input ../audit-live/links.json --downloads ../audit-live/downloads.json --output ../audit-live/external.json
```
