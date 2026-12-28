# 免费资源核验库 · Verified Free API Resources

> 免费 LLM API / 免费额度资源库，带每日探活状态与注册门槛结构化字段（免手机 / 免绑卡）。
> Free-tier API resources with liveness checks and structured signup-requirement fields.
>
> 免费额度到期提醒：Telegram 频道「AI免费额度雷达」[@wzrjjl](https://t.me/wzrjjl)，每天核免费额度与限免到期，写清截止、门槛、绑卡冻结。

## 定位 / What this is

现有免费 API 清单只告诉你「有这家」，不告诉你「还活着吗、要不要绑卡、要不要手机号」。
本库每条资源带：免费额度、免手机、免绑卡、注册门槛、探活状态、最后核验时间、来源链接。
查不到的字段标 `unknown`，绝不编造。

Existing lists tell you a provider exists. This database also tells you whether its
site is alive today, whether signup needs a phone or a card, and when it was last verified.
Unknown fields are marked `unknown`, never guessed.

## 数据 / Data

- `data.json` — 机器可读全量数据（entries 数组，字段见下）
- `status.json` — 最近一次探活结果
- 种子数据来源：[awesome-free-llm-apis](https://github.com/mnfst/awesome-free-llm-apis)
  （CC0-1.0）整理 + 官网逐条引用，每条附 `source_url`。

字段：`name / category / site_url / api_base_url / free_quota / no_phone /
no_card / signup_requirement / source_url / evidence / evidence_note /
last_verified / probe_status`

## 核验方法 / Verification

`python3 probe.py` 对每条资源的官网做一次公开 HTTP GET：
遵守 robots.txt、请求间隔 ≥2 秒、不绕登录、不调用 API 接口、不用任何密钥。
记录状态码、响应时间、页面是否含免费额度关键词，结果写回 `status.json` 与 `data.json`。

Probing is a single public GET per homepage: robots-aware, ≥2s apart,
no login bypass, no API calls, no keys.


## 字段覆盖率（2026-12-28 核验，60 条）

| 字段 | 已证是 | 已证否 | unknown |
|---|---|---|---|
| 免手机 no_phone | 14 | 8（需手机/实名） | 38 |
| 免绑卡 no_card | 42 | 8（需绑卡） | 10 |

核验口径：逐条查官方定价页/注册页/文档/FAQ，结论附 `evidence`（URL+原文要点）；
公开页查不到的保持 unknown，不凭常识填、不注册实测。第三方清单口径与官方冲突时以官方为准
（例：SiliconFlow 免绑卡因无官方原文由 true 降为 unknown；Brave Search 免费额度官方明示须绑卡）。
GitHub Models 已于 2026-07-30 退役，条目标记 retired 保留作记录。

品类：LLM API 34、Search API 6、Hosting 5、Database 3、Vector Database 3、
Voice 2、Image 2、Web Scraping 2、Email 1、Embedding 1、Search/Reader 1。

## 状态徽章 / Badge

提供方可以在自己仓里挂状态徽章（shields.io 动态 JSON 或直接引用本库数据）：

```markdown
![free tier verified](https://img.shields.io/badge/free%20tier-verified-brightgreen)
```

正式徽章端点随 GitHub Pages 上线后提供 per-entry JSON。

## 提交新条目 / Contribute

提 Issue 或 PR，附：名称、官网、免费额度原文链接、是否免手机/免绑卡的证据链接。
没有证据的字段请写 unknown，维护者核验后合并。

## 声明 / Disclaimer

非官方项目，与所列厂商无关。免费额度随时可能变更，以官网为准；
探活「可用」只代表官网页面可达，不保证 API 额度未变。

## 特性 / Features

- 60 条免费资源逐条结构化：免费额度、免手机、免绑卡、注册门槛、探活状态、最后核验时间
- 每条结论附官方来源证据链接，查不到的字段标 `unknown`，不编造
- `data.json` 机器可读全量数据，`status.json` 最近一次探活结果
- `probe.py` 公开探活脚本：遵守 robots.txt、间隔 ≥2 秒、不绕登录、不用密钥

## 快速开始 / Quick Start

直接看数据：打开 `data.json`，按 `no_phone` / `no_card` / `category` 字段筛选。

自己跑探活（Python 3，无第三方依赖）：

```bash
git clone https://github.com/xwdeshenghuo/verified-free-apis.git
cd verified-free-apis
python3 probe.py
```

探活结果写回 `status.json` 与 `data.json` 的 `probe_status` 字段。

## 许可证 / License

MIT，见 [LICENSE](LICENSE)。种子数据整理自 awesome-free-llm-apis（CC0-1.0）并逐条附官网引用。
