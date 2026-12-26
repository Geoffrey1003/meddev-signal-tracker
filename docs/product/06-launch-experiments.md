# 06 - 上线验证与增长实验（Launch & Growth Experiments）

> **阶段 6 产物** · 项目：`Project_21_MedDev_Intel`（`Ortho & Robotics FDA Signal Tracker`）  
> **验证周期**：`2026-12-26 → 2027-01-09`（14 天首轮冷启动验证）  
> **核心物种**：Innolitics 钩子模式（免费零登录公开英文情报站 + 每周社媒数据拆解帖 → 留邮 & 精准同行询盘）

## 1. 上线资产与冷启动分发计划
- **公开站点（`HTTP/2 200`）**：https://geoffrey1003.github.io/meddev-signal-tracker/ （跳转至 `./site/`）
- **公开仓库**：https://github.com/Geoffrey1003/meddev-signal-tracker
- **免费订阅 (`newsletter_url`)**：https://meddevsignal.substack.com
- **定制询盘 (`inquiry_url`)**：https://github.com/Geoffrey1003/meddev-signal-tracker/issues/new?template=custom-code-request.yml
- **一句话卖点**：*Free, zero-login weekly FDA 510(k), MAUDE failure-mode & Class I signal tracker across 7 verified ortho, spine & surgical robotics codes — direct official links + UTF-8-SIG audit CSV.*
- **目标渠道与首周实发记录（`2026-12-26`，D0 已启动）**（发布成稿见 [week1-social-posts.md](../launch/week1-social-posts.md)）：
  - **LinkedIn**（主阵地）：✅ **已发布** — https://www.linkedin.com/feed/update/urn:li:activity:7542461693545566208/
  - **X / Twitter**：✅ **已发布** — https://x.com/Geoffrey999A/status/2136687038200270989
  - **Reddit**（`r/MedicalDevices`、`r/RegulatoryAffairs`）：⚠️ **被自动过滤器删除**（常见原因：新号/外链密度/直贴 Substack+GitHub 链接）——**下轮对策**：改发纯文字数据拆解 + 表格，不放多条外链，仅在评论区应问补充追踪器链接或先私信版主确认规则。

## 2. 上线数据基线（`2026-12-26` 起算，14 天目标线）
| 漏斗环节 | 指标定义 | 基线数据（D0） | 14 天目标值 | 实际记录 |
|---|---|---|---|---|
| 曝光 / 访问 | 帖子浏览 / 独立访客（LinkedIn + Reddit + X + GitHub Traffic） | `0`（刚上线） | `≥ 1,500` 曝光 / `≥ 150` 访问 | 待填 |
| 留邮 / 收藏 | Substack 订阅数 + 仓库 Star + 帖子 Save/Bookmark 合计 | `0` | **`≥ 30`**（北极星门槛 1） | 待填 |
| 激活（Aha） | 站内主动筛选 / 导出 CSV / 点开官方 FDA 直链 | 本地已通 | ≥ 20% 访客触发至少 1 次 | 待填 |
| 同行询盘 | 真实海外同行私信 / GitHub `custom-request` Issue | `0` | **`≥ 3` 条**（北极星门槛 2） | 待填 |
| 留存（D7） | 第 2 周发布时 Substack 打开率 / 回访 | N/A | ≥ 35% 打开率 | 待填 |

## 3. 增长与留存实验（14 天首轮 3 个实验）
| 实验编号 | 假设 | 改动方案 | 成功阈值与周期 | 实际结果与决策 |
|---|---|---|---|---|
| **EXP-1** | 若用 **「1,567 条 MAUDE 中 20.4% 为软件/导航漂移」** 数据钩子开头，比普通产品上新介绍获得更高互动与点击 | LinkedIn 与 X 已实发数据拆解帖；Reddit 首帖被过滤待改版重发 | D7 互动率 ≥ 3% 且带来 ≥ 10 次留邮/收藏 | 🔄 进行中（`2026-12-26` 起，X/LinkedIn 已发） |
| **EXP-2** | 若把 **「免费加追你的 FDA Product Code」** 作为软 CTA 放进帖尾与右抽屉，可自然筛选出高付费意愿的真实 RA/QA 需求 | 引导至 GitHub Issue Form（`custom-code-request.yml`），记录提问角色与产品代码 | 14 天内收到 ≥ 3 条真实产品代码请求或私信 | 进行中（`2026-12-26` 起） |
| **EXP-3** | 若提供 **开箱即用 `UTF-8-SIG` 审计 CSV + 零登录直达**，可降低医疗器械从业者收藏门槛 | 在帖子中明确强调 "No login wall, one-click Excel-safe CSV export" | 至少 1 条 Reddit/LinkedIn 评论正面提及 CSV 或免登录便利性 | 进行中（`2026-12-26` 起） |

## 4. 运维提醒与反馈回收模板
- **CI/CD 状态更新（`2026-12-26`）**：已由 Nyx/用户在 GitHub **Settings → Pages → Source** 从 `Deploy from a branch` 切换为 **`GitHub Actions`**（与 `.github/workflows/weekly-meddev-intel.yml` 原生对齐；下次手动 `workflow_dispatch` 或周一 `06:00 UTC` 自动跑后，将直接以 `site/` 为根发布至 `https://geoffrey1003.github.io/meddev-signal-tracker/`）。
- **已完成项 A（v2.1 P2 数据清洗调优，`2026-12-26`）**：`orthospinenews` live 命中 `0/10 → 4/10`、剔除 2 条软组织试验（保留全部 57 条 Class I）、MAUDE `unspecified_review` `55.0% → 51.0%`（`loosening_migration` `60 → 103`、`software_navigation` `320 → 331`、`mechanical_material` `272 → 283`）、FDA `¿`/`\ufffd` 乱码 `343 → 0`。单测 `9/9 OK`、`INVARIANTS_OK`。
- **反馈回收区（发布后按周填写）**：
  - D0 观察：Reddit 自动过滤器拦截多外链直发帖，后续社区分发优先纯文本洞察 + 低外链口径。
  - 高频新痛点 / 同行点名想追的产品代码：
  - 下轮回写 `01-market-research.md` 与 `sources.json`：

## Gate 6 自检清单
- [x] 已记录 D0 基线与 14 天北极星目标（`≥30` 留邮/收藏 + `≥3` 同行询盘）
- [x] 已定义 3 个带明确成功阈值的冷启动实验（`EXP-1~3`）
- [ ] D14（`2027-01-09`）回收真实数据并将结论回流至 `01-market-research.md`
