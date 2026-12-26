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
- **目标渠道与首周素材**（可直接复制发布稿见 [week1-social-posts.md](../launch/week1-social-posts.md)）：
  - **LinkedIn**（主阵地）：配 `1440×900` 暖白桌面看板截图 + MAUDE 20.4% 导航软件漂移数据拆解，评论区放公开站与 Substack 链接。
  - **Reddit**（`r/MedicalDevices`、`r/RegulatoryAffairs`）：纯数据拆解帖（无硬广），文末自然邀请同行反馈想加追的 FDA Product Code。
  - **X / Twitter**：4 条精简 thread（概览数字 → 3 条近期 510(k) → MAUDE 分布 → 公开站）。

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
| **EXP-1** | 若用 **「1,567 条 MAUDE 中 20.4% 为软件/导航漂移」** 数据钩子开头，比普通产品上新介绍获得更高互动与点击 | LinkedIn 与 Reddit 分别发数据拆解帖（带官方 K/MDR 编号与直链） | D7 互动率 ≥ 3% 且带来 ≥ 10 次留邮/收藏 | 进行中（`2026-12-26` 起） |
| **EXP-2** | 若把 **「免费加追你的 FDA Product Code」** 作为软 CTA 放进帖尾与右抽屉，可自然筛选出高付费意愿的真实 RA/QA 需求 | 引导至 GitHub Issue Form（`custom-code-request.yml`），记录提问角色与产品代码 | 14 天内收到 ≥ 3 条真实产品代码请求或私信 | 进行中（`2026-12-26` 起） |
| **EXP-3** | 若提供 **开箱即用 `UTF-8-SIG` 审计 CSV + 零登录直达**，可降低医疗器械从业者收藏门槛 | 在帖子中明确强调 "No login wall, one-click Excel-safe CSV export" | 至少 1 条 Reddit/LinkedIn 评论正面提及 CSV 或免登录便利性 | 进行中（`2026-12-26` 起） |

## 4. 运维提醒与反馈回收模板
- **CI/CD 1 分钟核查**：当前 GitHub Pages 为 branch-deploy（`main` 根目录 `index.html` → `./site/`），而 `.github/workflows/weekly-meddev-intel.yml` 末尾含 `deploy-pages@v4`。周一 `06:00 UTC` 自动跑之前，可在 **Settings → Pages → Source** 切换为 **GitHub Actions**（推荐，URL 更干净且原生匹配 workflow），或删除 `deploy-pages` 3 步维持 branch-deploy。
- **反馈回收区（发布后按周填写）**：
  - 高频新痛点 / 同行点名想追的产品代码：
  - 下轮回写 `01-market-research.md` 与 `sources.json`（含 P2 调优：`orthospinenews` 路由、收紧 `"robot"` 排除软组织试验、降低 MAUDE `unspecified_review` 55% 占比、清洗 `¿` 字符）：

## Gate 6 自检清单
- [x] 已记录 D0 基线与 14 天北极星目标（`≥30` 留邮/收藏 + `≥3` 同行询盘）
- [x] 已定义 3 个带明确成功阈值的冷启动实验（`EXP-1~3`）
- [ ] D14（`2027-01-09`）回收真实数据并将结论回流至 `01-market-research.md`
