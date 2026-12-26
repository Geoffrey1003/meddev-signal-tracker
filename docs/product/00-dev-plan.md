# 00 - 产品开发总计划（Development Plan）

> **跨阶段执行总览** · 严格对齐 [WORKFLOW.md](./WORKFLOW.md) 6 阶段 Playbook 门禁与 [02b-design-traceability-matrix.md](./02b-design-traceability-matrix.md) 双向追溯矩阵（DTM）。  
> **最终拍板架构（Gate 2 已通过）**：**Innolitics 钩子模式 + T 型双栏纯静态英文公开站（`$0/月` 托管）** — 锁定 7 个经 `accessdata.fda.gov` 核验的 Class II Product Code（`GWO` / `HRS` / `MAX` / `ODP` / `NKB` / `OLO` / `HAW`）作为 Primary Tab (80%)，跨品类重磅 FDA 获批与 Class I 高危召回红灯作为 Secondary Tab (20%)；通过 GitHub Actions 自动周更部署至 GitHub Pages / Cloudflare Pages，配合免登录秒开、`UTF-8-SIG` 审计 CSV、页脚双钩子 CTA 与每周 1 篇 LinkedIn/Reddit/X 数据拆解帖，跑通 14 天验证线（`≥30` 留邮/收藏 + `≥3` 条真实海外同行私信/定制询盘）。  
> **执行铁律**：
> 1. 未通过 Gate 3 签核与 OpenSpec 提案前，严禁修改 `run.py`、`sources.json` 与 `outputs/`。
> 2. 贯彻新版 Playbook「**AI 协作 5 条提效指令**」：每阶段开干前先复述对齐；涉及陌生子领域先补 10 个内行词；讨论决策坚持一次一问；Stage 3/4 围绕 `INV-01~05` 做架构级与属性测试设计；每次交付与过 Gate 必须附命令/测试/截图实证。

---

## 一、M0–M5 里程碑总览表（对应 Playbook 6 阶段）

| 里程碑 | 对应 Playbook 阶段 | 核心目标 | 关键产物 | 门禁（Gate）与通过条件 | 当前状态 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **M0** | 阶段 1：市场需求与痛点挖掘 | 夯实一手痛点、竞品短板与 v1 实跑缺口基线 | `01-market-research.md`、`docs/01_market_demand_research.md`、`outputs/digest_latest.md` | **Gate 1**：≥3 条一手痛点 + ≥3 竞品对比 + 切入假设 | ✅ **已通过** |
| **M1** | 阶段 2：问题定义与需求过滤 | 完成 `/grill-me` Q1–Q8 拍板，冻结 Innolitics 钩子模式、T 型 7 码范围（`UN-01~10`）与 Non-Goals | `02-jtbd-and-scope.md`、`02b-design-traceability-matrix.md`、`00-dev-plan.md`、`WORKFLOW.md` | **Gate 2**：Q1–Q8 落盘 + Top 3 风险假设 + MVP `UN-01~10` & Non-Goals 签字 + DTM 就绪 | ✅ **已通过** |
| **M2** | 阶段 3：产品设计与规格输入 | 将 `UN-01~10` 冻结为可测 `DI-01~10`、纯静态架构、7 码采集/聚类模型、UI 规格与 OpenSpec 提案 | `03-prd.md`、`04-design-and-tech-spec.md`、`openspec/changes/v2-ortho-fda-public-hub/proposal.md` | **Gate 3**：Given/When/Then 验收标准 + 异常/空状态 + `$0/月` 静态架构与 `INV-01~05` 无阻塞 + DTM `DI` 冻结 | ✅ **已通过** |
| **M3** | 阶段 4：原型与开发实现 | 基于 v1 底座增量实现 7 码 510(k)/MAUDE、T 型双栏英文公开站、增量归档、`UTF-8-SIG` CSV、GitHub Actions 周更与双钩子 CTA | 升级后的 `run.py` / `sources.json` / `intel_core.py` / `site_renderer.py` / `.github/workflows/weekly-meddev-intel.yml` / `scripts/verify_invariants.py` / `tests/` | **Gate 4**：Happy Path 与关键异常端到端跑通 + 单测与 `INV-01~05` 全绿 + 与 PRD/DTM 一致 | ✅ **已通过** |
| **M4** | 阶段 5：测试、审查与上线 | 执行全部 `DV-01~10` 验证、代码审查、旧版保护演练与 GitHub Pages/Cloudflare Pages 公开上线 | `05-release-checklist.md`、公开英文情报站、双钩子 CTA 配置 | **Gate 5**：E2E 与人工抽检无 P0/P1 + 安全/配置核对 + 回滚就绪 + OpenSpec 归档 | ✅ **已通过**（Public Launch GO） |
| **M5** | 阶段 6：市场验证与增长运营 | 每周发布 LinkedIn/Reddit/X 数据拆解帖引流，回收 14 天真实访客留邮/收藏与海外同行私信询盘（`VAL-01~10`） | `06-launch-experiments.md`、14 天实验复盘与私信需求归纳、回写 `01-market-research.md` | **Gate 6**：检验 14 天验证线（`≥30` 留邮/收藏 + `≥3` 同行私信/询盘）+ 反推后端服务方向并回写新痛点 | 🔄 **进行中**（2026-12-26 → 2027-01-09） |

---

## 二、详细开发任务清单（`T-01` ~ `T-18`）

> **执行分工说明**（对齐 `WORKFLOW.md` 第四节）：
> - **产品负责人（用户）**：拍板 Gate 决策、复核 7 个 FDA Product Code 与英文专业表述、执行 LinkedIn/Reddit/X 每周拆解帖分发及海外同行私信沟通。
> - **Antigravity（本地主控）**：执行 `openspec` 工作流、运行本地测试与构建、审阅 `changed_files`、逐项核对 Gate 与 DTM 状态。
> - **Gemini Web（经 GemLatch 委派）**：长文档起草（DTM/PRD/Tech Spec）、多文件代码实现与离线单测编写。

| 任务 ID | 里程碑 / 阶段 | 任务名称与交付物 | 关联追溯 ID | 轨道 | 执行分工 | 前置依赖 | 验收标准 | 状态 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`T-01`** | M0 / 阶段 1 | 完成市场痛点调研、竞品差距分析与 v1 7 源 live 实跑基线（`01-market-research.md`、`digest_latest.md`） | `MR-01`~`MR-06` | 全域 | Antigravity + 用户 | 无 | Gate 1 自检清单 3 项全勾，无编造数据 | ✅ 已完成 |
| **`T-02`** | M1 / 阶段 2 | 完成 `/grill-me` Q1–Q8 8 轮拍板，落盘 Innolitics 钩子模式与 T 型 7 码（`GWO`/`HRS`/`MAX`/`ODP`/`NKB`/`OLO`/`HAW`），重构 `02-jtbd-and-scope.md`、`WORKFLOW.md`、`02b-design-traceability-matrix.md` 与 `00-dev-plan.md`，签核 Gate 2 | `UN-01`~`UN-10` | 全域 | 用户 + Gemini Web + Antigravity | `T-01` | Gate 2 清单 3 项全勾，10 条 UN 双向追溯闭合，旧版残留清零 | ✅ 已完成 |
| **`T-03`** | M2 / 阶段 3 | 撰写 `03-prd.md`：T 型双栏交互流程、7 码与 Class I 红灯展示规范、Given/When/Then 验收标准、空/异常状态、英文合规免责声明与双钩子 CTA 埋点 | `DI-01`~`DI-10` | 全域 | Gemini Web + Antigravity | `T-02` | 覆盖全部 `UN-01~10`，每条 DI 具备可测试的 Given/When/Then | ✅ 已完成 |
| **`T-04`** | M2 / 阶段 3 | 撰写 `04-design-and-tech-spec.md`：统一 JSON Schema、7 码 510(k)/MAUDE 分页与聚类设计、增量历史归档、`$0/月` 纯静态架构与 GitHub Actions 流水线（锁定 `INV-01~05`） | `DI-01`~`DI-10`, `DO-01`~`DO-10`, `INV-01`~`INV-05` | 全域 | Gemini Web + Antigravity | `T-03` | 架构、数据模型、容错保护旧版与 `INV-01~05` 硬不变量无阻塞项 | ✅ 已完成 |
| **`T-05`** | M2 / 阶段 3 | 执行 OpenSpec 变更提案（`v2-ortho-fda-public-hub`），同步冻结 DTM `DI-01~10` 并签核 Gate 3 | `DI-01`~`DI-10` | 全域 | Antigravity + 用户 | `T-04` | OpenSpec proposal 就绪，Gate 3 通过，解冻代码修改权限 | ✅ 已完成 |
| **`T-06`** | M3 / 阶段 4 | 数据底座：升级 `sources.json` 与 `run.py` 分类器，落地 T 型分栏路由与负向排除词表，彻底剔除纯癌症/非器械基础科研噪音 | `UN-01`, `UN-02`, `DI-01`, `DI-02`, `DO-01`, `DO-02`, `INV-02` | 数据底座 | Gemini Web + Antigravity | `T-05` | 历史误标样例 100% 修正，负向回归集 0 误标 | ✅ 已完成 |
| **`T-07`** | M3 / 阶段 4 | 数据底座：强制 `official_id` 与官方直链 Schema 校验、源级健康度容错与原子写盘保护、全站英文合规免责声明 | `UN-01`, `UN-03`, `DI-01`, `DI-03`, `DO-01`, `DO-03`, `INV-01`, `INV-05` | 数据底座 | Gemini Web + Antigravity | `T-05` | `official_id` 与 `url` 非空率 = 100%，全源失败不覆盖旧产物 | ✅ 已完成 |
| **`T-08`** | M3 / 阶段 4 | T 型主栏：实现 7 个核验 Product Code（`GWO`/`HRS`/`MAX`/`ODP`/`NKB`/`OLO`/`HAW`）的 `openfda_510k` ≥90 天覆盖补齐与 Predicate 线索结构化提取 | `UN-04`, `DI-04`, `DO-04`, `INV-05` | T 型主栏 | Gemini Web + Antigravity | `T-07` | 7 码 510(k) 有效拉取，缺失 Predicate 平滑降级，抽检 7 条与 FDA 官网一致 | ✅ 代码完成（live 抽检转 T-15） |
| **`T-09`** | M3 / 阶段 4 | T 型主栏：实现 7 码 `openfda_event`（MAUDE）分页采集（突破 500 条限制）、MDR 去重与故障模式统计聚类及原始 MDR ID 溯源 | `UN-05`, `DI-05`, `DO-05`, `INV-05` | T 型主栏 | Gemini Web + Antigravity | `T-07` | 分页与去重计数可复现，每类聚类可溯源至原始 MDR ID，空文本平滑降级 | ✅ 代码完成（live 抽检转 T-15） |
| **`T-10`** | M3 / 阶段 4 | T 型副栏：实现 Secondary Tab (20%) 跨品类重磅 FDA 获批筛选与 Class I 高危 Recall 红灯置顶雷达 | `UN-06`, `DI-06`, `DO-06`, `INV-02` | T 型副栏 | Gemini Web + Antigravity | `T-06`, `T-07` | Class I 召回精准置顶，低危无关召回不刷屏，零召回空态正常 | ✅ 已完成 |
| **`T-11`** | M3 / 阶段 4 | 归档与导出：实现按 `official_id` 幂等增量合并的历史归档逻辑与一键导出干净 `UTF-8-SIG` 审计 CSV（支持按当前筛选与全量导出） | `UN-08`, `DI-08`, `DO-08`, `INV-03`, `INV-04` | 归档与导出 | Gemini Web + Antigravity | `T-07`~`T-10` | 连续二次运行零丢失无重复；CSV 首 3 字节 `\xef\xbb\xbf` 且 Excel 打开零乱码 | ✅ 已完成 |
| **`T-12`** | M3 / 阶段 4 | 公开站与增长闭环：重构免登录秒开英文纯静态公开站（桌面 ≥1280px + 窄视口 ≤768px、T 型双栏 + 5 维组合过滤 + 空态重置），植入双钩子 CTA 与每周社媒拆解素材一键导出 | `UN-07`, `UN-10`, `DI-07`, `DI-10`, `DO-07`, `DO-10` | 公开站 / 增长 | Gemini Web + Antigravity | `T-08`~`T-11` | 免登录秒开、双视口无溢出无报错、双钩子 CTA 配置化无 404、社媒拆解素材可导出 | ✅ 代码完成（浏览器截图转 T-15） |
| **`T-13`** | M3 / 阶段 4 | 运维底座：编写 `.github/workflows/weekly-meddev-intel.yml` 自动周更与 GitHub Pages / Cloudflare Pages 纯静态部署流水线（`$0/月`），内置失败拦截保护线上旧版 | `UN-09`, `DI-09`, `DO-09`, `INV-05` | 运维底座 | Gemini Web + Antigravity | `T-12` | Workflow 校验通过，构建失败时中止发布且不覆盖线上旧版 | ✅ 已完成（远端实跑转 T-15） |
| **`T-14`** | M3 / 阶段 4 | 编写离线 Fixture 单元测试、契约测试与 `INV-01`~`INV-05` 属性/回归测试套件（覆盖 `DV-01`~`DV-10`），同步更新 `04-design-and-tech-spec.md` | `DV-01`~`DV-10`, `INV-01`~`INV-05` | 全域 | Gemini Web + Antigravity | `T-06`~`T-13` | 本地测试全绿并附命令输出实证，Gate 4 自检通过 | ✅ 已完成（8/8 OK） |
| **`T-15`** | M4 / 阶段 5 | 执行端到端 live 回归验证（桌面+窄视口截图、CSV 校验、7 码 510(k)/MAUDE 原文抽检、修复健康表字段不匹配）+ **完成 Google Stitch 出图并拍板锁定 Concept B+C 混血版 UI** | `DV-01`~`DV-10`, `INV-01`~`INV-05` | 全域 | Antigravity + 浏览器 QA | `T-14` | 无 P0/P1 缺陷，官方溯源率 = 100%，附命令/日志/截图实证 | ✅ 已完成（B+C UI 锁定 + 1,756 条 live 全过） |
| **`T-16`** | M4 / 阶段 5 | 公开上线：建 GitHub 仓 `Geoffrey1003/meddev-signal-tracker`、开 Pages、建 Substack `meddevsignal`、配 Issue 询盘表单、回填 `sources.json` `cta_config`、加根目录 `index.html` 跳转并 `git push` | `DV-01`~`DV-10`, `UN-09`, `UN-10` | 全域 | 用户 + Nyx + Antigravity | `T-15` | 公开站 `HTTP/2 200`，双钩子 CTA 可达，Gate 5 签核通过 | ✅ 已完成（2026-12-26） |
| **`T-17`** | M5 / 阶段 6 | 更新 `06-launch-experiments.md`，连续 2 周在 LinkedIn / Reddit（`r/MedicalDevices`, `r/RegulatoryAffairs`）/ X 发布英文数据拆解帖引流，追踪留邮/收藏与私信询盘 | `VAL-01`~`VAL-10` | 增长闭环 | 用户 + Nyx + Antigravity | `T-16` | 至少发布 2 篇带官方编号的数据拆解帖，真实记录漏斗与同行反馈 | 🔄 进行中（W1：X/LinkedIn 已发，Reddit 被过滤待改版） |
| **`T-18`** | M5 / 阶段 6 | 14 天验证线复盘：核验是否达成 `≥30` 留邮/收藏 + `≥3` 条真实海外同行私信/定制询盘，归纳后端高客单服务需求并回写新痛点至 `01-market-research.md` 与 DTM | `MR-xx`, `VAL-01`~`VAL-10` | 全域 | 用户 + Antigravity | `T-17` | 输出基于真实数据的复盘与后端服务切入结论，Gate 6 签核通过 | ⬜ 未开始 |

---

## 三、Gate 2 已冻结基线与 Stage 3 执行焦点

### 3.1 Gate 2 已冻结的产品与工程基线
- **产品物种**：Innolitics 钩子模式（免费公开高水准英文 MedTech 情报站 + 每周 1 篇社媒数据拆解帖，靠精准同行私信反推后端高客单服务）。
- **T 型双栏范围**：Primary Tab (80%) 锁定 7 个经 `accessdata.fda.gov` 核验的 Class II Product Code（`GWO`、`HRS`、`MAX`、`ODP`、`NKB`、`OLO`、`HAW`）；Secondary Tab (20%) 聚焦跨品类重磅 FDA 获批与 Class I 高危召回红灯。
- **架构与成本**：纯静态 `$0/月` 托管（GitHub Pages / Cloudflare Pages）+ GitHub Actions 自动周更 + 免登录秒开 + 一键导出 `UTF-8-SIG` 审计 CSV + 页脚双钩子 CTA。
- **严格冻结 Non-Goals**：不做中文翻译流水线、不做登录墙与账号系统、不做动态后端数据库、不自建支付/会员中台、不做 NMPA/集采爬虫、不做移动端 App。

### 3.2 Stage 3（M2，当前进行中）解锁编码前的 3 项必过项
1. 完成 `03-prd.md`（`T-03`），为 `UN-01~10` 逐条落盘 Given/When/Then 验收标准、空态/异常态与埋点。
2. 完成 `04-design-and-tech-spec.md`（`T-04`），冻结 7 码 510(k)/MAUDE 抓取与聚类 Schema、增量归档结构、GitHub Actions 旧版保护机制与 `INV-01~05` 机检方案。
3. 完成 OpenSpec 变更提案并签核 Gate 3（`T-05`），随后解冻 Stage 4 编码权限进入 `T-06`~`T-14`。

