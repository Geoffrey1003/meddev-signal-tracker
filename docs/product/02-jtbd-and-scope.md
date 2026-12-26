# 02 - 问题定义与需求过滤（JTBD & Scope）

> **阶段 2 产物** · 对齐 `product-lifecycle` Playbook 模板与 `jtbd-principles` 证据纪律 | 状态：**✅ Gate 2 通过（`/grill-me` 8 轮拍板落盘，已取代旧版 A+B 双视图草案）**  
> 上游真源：[01-market-research.md](./01-market-research.md)（完整底稿：[../01_market_demand_research.md](../01_market_demand_research.md)）与实跑产出 [../../outputs/digest_latest.md](../../outputs/digest_latest.md)。  
> 关联追溯与计划：[02b-design-traceability-matrix.md](./02b-design-traceability-matrix.md)（`UN-01~10` 双向追溯矩阵）｜[00-dev-plan.md](./00-dev-plan.md)（M0–M5 开发总计划）。  
> **证据标签说明**：`direct_evidence`（直接证据）/ `inferred`（合理推导）/ `candidate`（待验证假设）。当前无真实问卷分，不编造 Opportunity Score。

## 1. 核心问题陈述（Problem Statement）
> **最终拍板物种：Innolitics 钩子模式（English Open MedTech Signal Hub + Weekly Teardown）** — 彻底放弃旧版 A+B 双视图草案与中文翻译/收费墙路径，聚焦打造**免费公开的高水准英文 MedTech 情报站**（纯静态站点 + GitHub Actions 自动周更，`$0/月` 运维、零登录秒开），搭配每周 1 篇 LinkedIn / Reddit（`r/MedicalDevices`、`r/RegulatoryAffairs`）/ X 数据拆解帖，建立海外医疗器械领域的专业名片，通过精准同行私信与定制询盘反推后端高客单服务（后端服务形态暂不锁死单一方向）。

- **核心目标用户与痛点**：当 `[海外或出海中小医械企 RA/QA、独立注册顾问、骨科/颅颌面/手术机器人研发与 PM]` 处于 `[510(k) 立项/申报、季度 PMS 风险评估或竞品监管追踪]` 时，他们想要 `[在目标 FDA Product Code 下快速获取干净、可审计的 510(k) Predicate 谱系、MAUDE 故障信号与 Class I 高危召回红灯]`，但受限于 `[FDA PDF 难读、MAUDE 500 条日限额且噪音极大、Clarivate/Basil 等商业大库年费动辄数万美元]`，导致 `[耗费数天手工清洗 Excel 仍担心漏掉关键安全先例，且缺乏可随时复核的公开基准视图]`。

### T 型双栏内容焦点（经 `accessdata.fda.gov` 核验）
- **Primary Tab (80%) — Ortho / Craniofacial / Surgical Robotics**：锁定 7 个 Class II FDA Product Code：
  - `GWO` (Preformed Alterable Cranioplasty Plate, 21 CFR 882.5320, Class II)
  - `HRS` (Bone Fixation Plate, 21 CFR 888.3030, Class II)
  - `MAX` (Intervertebral Fusion Device with Bone Graft, Lumbar, 21 CFR 888.3080, Class II)
  - `ODP` (Intervertebral Fusion Device with Bone Graft, Cervical, 21 CFR 888.3080, Class II)
  - `NKB` (Thoracolumbosacral Pedicle Screw System, 21 CFR 888.3070, Class II)
  - `OLO` (Orthopedic Stereotaxic Instrument, 21 CFR 882.4560, Class II)
  - `HAW` (Neurological Stereotaxic Instrument, 21 CFR 882.4560, Class II)
- **Secondary Tab (20%) — Major Cross-MedTech FDA Signals**：跨品类重磅 FDA 获批与 Class I 高危召回红灯，作为广度锚点兼顾泛 MedTech 同行转发与讨论。

## 2. Jobs-to-be-Done（JTBD）与四力分析

| 维度 | 核心内容（面向海外/出海 MedTech RA·QA、顾问与骨科/机器人研发） |
| :--- | :--- |
| **主任务（Functional Job，无方案绑定）** | 在特定器械分类（FDA Product Code）及重大跨品类监管信号下，持续监控竞品上市准入路径与上市后真实安全风险，并快速导出可审计证据。 |
| **核心 Desired Outcomes** | 1. `Minimize` 追踪目标 Product Code 有效 510(k) 获批与 Predicate 谱系的人工耗时（`direct_evidence`）<br>2. `Minimize` 从 MAUDE 与召回记录中过滤无关条目与低信噪比噪音的工作量（`direct_evidence`）<br>3. `Minimize` 在 ISO 14971 风险管理与 PMS 审评中漏掉竞品高危召回或复发故障的概率（`candidate`） |
| **情绪 / 社交任务（Emotional / Social Job）** | 审评与审计前心里有底、确信关键官方先例无遗漏；在 LinkedIn/团队内部展现专业的数据驱动监管洞察（`inferred`） |
| **消费链约束（Consumption Chain）** | 零登录秒开（规避 18% 强登录差评）、100% 附官方原始编号与直链、一键导出 `UTF-8-SIG` 审计 CSV 直接并入 Excel 工作流（`direct_evidence`） |
| **切换动力（Push / Pull）** | **Push**：官方 PDF/MAUDE 手工清洗极慢、商业大库天价且有销售墙（`direct_evidence`）<br>**Pull**：零登录打开即看 7 个核验 Product Code 的去噪看板 + 跨品类 Class I 红灯 + 一键审计 CSV + 每周高密度拆解帖（`candidate`） |
| **切换阻力（Anxiety / Habit）** | **Anxiety**：担心第三方工具出现 AI 幻觉、数据滞后或漏报导致合规失误（`inferred`）<br>**Habit**：继续手工下载 openFDA CSV 并用 Excel/自写脚本凑合（`direct_evidence`） |

> **必须靠产品设计先消灭的阻力**：① 100% 官方编号与原始直链溯源（K-number / MDR / Recall / NCT / PMID）并附免责声明，消灭合规幻觉焦虑；② 纯静态零登录秒开，零摩擦建立信任；③ 一键导出 `UTF-8-SIG` 审计 CSV，无缝融入既有 Excel 审计流。

## 3. `/grill-me` 8 轮决策表与 Top 3 高风险假设

### `/grill-me` Q1–Q8 最终决策记录
| 轮次 | 质询议题 | 最终拍板结论 |
| :--- | :--- | :--- |
| **Q1** | 产品物种与商业模式 | 放弃旧版双视图与直接卖订阅，采用 **Innolitics 钩子模式**：免费公开英文 MedTech 情报站 + 每周社媒数据拆解帖，靠精准同行私信反推后端高客单服务（后端暂不锁死单一服务）。 |
| **Q2** | 核心受众与语言定位 | 纯英文面向全球 MedTech 同行（海外及出海 RA/QA、独立顾问、骨科/颅颌面/手术机器人 R&D 与 PM），彻底砍掉中文 AI 翻译流水线。 |
| **Q3** | 内容范围与品类配比 | 采用 **T 型双栏结构**：Primary Tab (80%) 聚焦 Ortho / Craniofacial / Surgical Robotics；Secondary Tab (20%) 覆盖 Major Cross-MedTech FDA Signals（重磅获批与 Class I 高危召回红灯）。 |
| **Q4** | 首批 FDA Product Code 锁定 | 经 `accessdata.fda.gov` 逐一核验锁定 7 个 Class II 代码：`GWO`、`HRS`、`MAX`、`ODP`、`NKB`、`OLO`、`HAW`（已纠偏骨科导航代码为 `OLO`）。 |
| **Q5** | 技术形态与运维成本 | 纯静态英文公开站（GitHub Pages / Cloudflare Pages）+ GitHub Actions 自动周更，实现 `$0/月` 运维、零登录秒开、无动态后端数据库负担。 |
| **Q6** | 核心交付与导出能力 | 提供多维筛选、历史周报/信号累积检索、100% 官方原始编号溯源，以及一键导出 `UTF-8-SIG` 审计 CSV。 |
| **Q7** | 转化钩子与双 CTA 设计 | 站内植入双钩子 CTA：① 免费订阅每周英文摘要（Mail/Substack）；② 自定义 Product Code 追踪或竞品/MAUDE 深度拆解联系作者（LinkedIn/Email/简短需求表）。 |
| **Q8** | 分发节奏与 14 天验证线 | 每周 1 篇 LinkedIn / Reddit（`r/MedicalDevices`, `r/RegulatoryAffairs`）/ X 数据拆解帖引流；14 天核心验证线为 `≥30 位精准访客留邮或收藏 + ≥3 条真实海外同行私信或定制询盘`。 |

### Top 3 高风险假设
| 编号 | 关键假设（价值 / 增长 / 可行性） | 风险等级 | 最小验证方式与退出/调整阈值 |
| :--- | :--- | :--- | :--- |
| **A1** | **获客与信任假设（Innolitics 钩子有效性）**：高质量免费英文看板 + 每周数据拆解帖，能在海外社区（LinkedIn / Reddit / X）引发真实 RA/QA 与 R&D 同行的收藏、留邮与主动私信。 | **高** | 上线后连续发布 2 周拆解帖，14 天内检验是否达到 `≥30 位精准访客留邮或收藏 + ≥3 条真实海外同行私信或定制询盘`。 |
| **A2** | **信噪比与数据覆盖假设（7 码 + 红灯止痛度）**：基于 openFDA 等公开源与 7 个核验 Product Code（`GWO`/`HRS`/`MAX`/`ODP`/`NKB`/`OLO`/`HAW`）+ 跨品类 Class I 召回红灯，能做到足够干净且不漏关键信号。 | **高** | 离线回归测试 + 人工抽检 100% 官方编号直链可访问率，确保无误标噪音与失效代码。 |
| **A3** | **后端需求显现假设（私信反推服务可行性）**：通过双钩子 CTA 收到的定制 Product Code 追踪或 MAUDE/竞品拆解需求，具备清晰的高客单服务共性而非零散白嫖。 | **中** | 记录每条私信/表单的真实痛点、角色与预算信号，在 Stage 6 复盘并决定后端服务产品化方向。 |

## 4. MVP 范围锁定（In-Scope vs. Non-Goals）

### In-Scope（MVP 必做，`UN-01~10`，已签字锁定）
- **`UN-01` 跨源官方数据周度自动采集**：通过 GitHub Actions 每周自动拉取并归档 FDA 510(k) / MAUDE / Recall 及公开临床/文献信号，`$0/月` 运维。
- **`UN-02` 7 个核验 Product Code 精准聚焦（Primary Tab 80%）**：覆盖 `GWO`、`HRS`、`MAX`、`ODP`、`NKB`、`OLO`、`HAW` 七大骨科/颅颌面/手术机器人 Class II 代码，精准去噪。
- **`UN-03` 跨品类重磅信号与 Class I 红灯（Secondary Tab 20%）**：独立呈现 Major Cross-MedTech FDA Signals 与 Class I 高危召回预警。
- **`UN-04` 100% 官方原始编号溯源与合规免责**：每条情报强制绑定官方编号（K-number / MDR / Recall Event / NCT / PMID）与原始直链，消除 AI 幻觉焦虑。
- **`UN-05` 纯静态零登录英文公开站**：部署于 GitHub Pages / Cloudflare Pages，零登录墙、桌面端优先且兼容窄视口秒开。
- **`UN-06` 多维即时过滤与关键词检索**：支持按 Tab、Product Code、事件类型（510(k) / MAUDE / Recall）、厂家与时间窗快速筛选。
- **`UN-07` 历史周度信号累积与时间线追溯**：保留历史周更归档，支持按代码与时间范围回溯竞品动态。
- **`UN-08` 一键导出 `UTF-8-SIG` 审计 CSV**：基于当前过滤视图一键生成兼容 Excel 的带 BOM 审计 CSV，保留官方编号与来源链接。
- **`UN-09` 双钩子 CTA 转化组件**：站内嵌入 ① 免费订阅每周英文摘要（Mail/Substack）与 ② 自定义 Product Code 追踪/深度拆解联系作者（LinkedIn/Email/简短需求表）。
- **`UN-10` 社媒分发与 14 天验证埋点**：支撑每周 1 篇 LinkedIn / Reddit（`r/MedicalDevices`, `r/RegulatoryAffairs`）/ X 数据拆解帖的落地承接，并统计访客、留邮/收藏与私信询盘。

### Non-Goals（严格冻结，本阶段明确不做）
- **不做中文 AI 翻译流水线**：坚持原生英文输出，避免翻译损耗与额外 Token/维护成本。
- **不做飞书专属表**：不针对飞书多维表格做专用同步或格式适配，统一以标准 `UTF-8-SIG` CSV 对接 Excel。
- **不做小报童 / 知识星球 / 支付中台**：不自建支付、发票、会员或国内付费社群收款链路。
- **不做 NMPA / 集采爬虫**：不触碰高反爬成本的国内药监全量库与各省招投标/集采抓取。
- **不做登录墙与账号系统**：杜绝强制注册、登录、RBAC 权限，保持公开秒开体验。
- **不做动态后端数据库**：坚持纯静态产物 + GitHub Actions 构建，零服务器运维。
- **不做移动端 App**：B2B 医疗器械情报与审计导出以桌面浏览器 + Excel 为核心场景，仅保证 Web 端基础响应式可读。

## Gate 2 自检清单
- [x] 核心问题与 JTBD 清晰聚焦，已拍板 Innolitics 钩子模式与 T 型双栏 7 码范围，无多目标混杂
- [x] 已完成 `/grill-me` Q1–Q8 8 轮反方质询，明确列出 Top 3 高风险假设与 14 天验证线
- [x] MVP 必做项（`UN-01~10`）与 Non-Goals 已明确签字锁定，准予进入 Stage 3

