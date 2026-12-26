# 02b - 设计控制双向追溯矩阵（Design Traceability Matrix, DTM）

> **跨阶段活文档** · 参照 ISO 13485:2016 §7.3 与 FDA 21 CFR 820.30 设计控制思路建立（说明：本项目为医械行业情报软件工具，非受监管医疗器械，借用该框架以确保需求→规格→实现→验证→确认的工程零遗漏）。  
> **上游真源**：[01-market-research.md](./01-market-research.md)、[02-jtbd-and-scope.md](./02-jtbd-and-scope.md)、实跑基线 [../../outputs/digest_latest.md](../../outputs/digest_latest.md) 与 [../../sources.json](../../sources.json)。  
> **关联计划**：[00-dev-plan.md](./00-dev-plan.md) | **工作流**：[WORKFLOW.md](./WORKFLOW.md)  
> **当前状态**：**✅ Gate 2 已通过**（`/grill-me` 8 轮最终拍板为 **Innolitics 钩子模式 + T 型双栏 7 码纯静态英文公开站**）；`MR-01~06` 与 `UN-01~10` 已签字冻结，当前进入 **Stage 3** 冻结 `DI-01~10` 量化规格与 OpenSpec 提案。

---

## 一、编码规则、Verification vs Validation 区分与证据标签

### 1.1 追溯实体编码规则（6 级链路）

| 编码前缀 | 全称 | 对应阶段 | 定义与真源位置 |
| :--- | :--- | :--- | :--- |
| **`MR-xx`** | Market Research | 阶段 1 | 可追溯的一手市场痛点、竞品短板或 v1 实跑供需缺口（真源：`01-market-research.md`、`digest_latest.md`） |
| **`UN-xx`** | User Needs | 阶段 2 | 与技术方案解耦的用户需求/JTBD 目标（真源：`02-jtbd-and-scope.md`、本表 `UN-01`~`UN-10`） |
| **`DI-xx`** | Design Input | 阶段 3 | 可量化、可测试的产品与技术规格输入（真源：`03-prd.md`、`04-design-and-tech-spec.md`、本表第三节） |
| **`DO-xx`** | Design Output | 阶段 4 | 实际交付的代码逻辑、规则配置、数据结构、纯静态站点产物与 GitHub Actions 工作流（基于现有 `run.py` / `sources.json` / `outputs/*` 增量演进；未创建模块明确标注 `[待阶段4实现]`） |
| **`DV-xx`** | Design Verification | 阶段 4–5 | **设计验证**：客观证据证明 `DO` 满足 `DI`（离线单测、契约测试、fixture 回归、编码/格式校验、桌面+窄视口检查、人工抽检误标率） |
| **`VAL-xx`** | Design Validation | 阶段 6 | **设计确认**：真实使用环境下证明产品满足 `UN`（海外 MedTech 同行留邮/收藏、LinkedIn/Reddit/X 拆解帖互动、真实私信/定制询盘与 14 天验证线） |

### 1.2 Verification（验证）vs Validation（确认）铁律

- **Verification（`DV-xx`）= “Did we build the thing right?”**：只看产出是否严格符合量化规格 `DI-xx`（例如：误标率 ≤ 5%、100% 条目携带官方编号与直链、CSV 首 3 字节为 `UTF-8-SIG` BOM、GitHub Actions 断源不覆盖线上旧版）。**在阶段 4–5 必须 100% 全绿方可上线。**
- **Validation（`VAL-xx`）= “Did we build the right thing?”**：只看海外/出海 MedTech 同行是否真用、真收藏、真留邮并主动发私信询盘（14 天验证线：`≥30` 位精准访客留邮或收藏 + `≥3` 条真实海外同行私信或定制询盘）。**在阶段 6 通过真实社区分发与同行反馈闭环，严禁以工程单测替代用户确认。**

### 1.3 证据标签纪律

- **`direct_evidence`**：来自一手公开证据（Reddit / 知乎 / `app-pain-api` 差评聚类 / `outputs/digest_latest.md` 实跑结果 / `accessdata.fda.gov` 核验）。
- **`inferred`**：基于一手证据与行业工作流的合理工程/商业推导。
- **`candidate`**：尚未经真实海外分发与同行询盘证实的假设，必须在 Stage 6 校验。

### 1.4 市场痛点与实跑基线映射（`MR-01` ~ `MR-06`）

| MR ID | 来源映射 | 核心事实摘要 | 证据标签 |
| :--- | :--- | :--- | :--- |
| **`MR-01`** | `01-market-research.md` P1 | 海外 RA/QA 与独立顾问手工翻 FDA 510(k) Summary PDF 追踪 Predicate 谱系极慢、易漏看；Clarivate/Basil 等商业大库年费动辄数万美元且有销售墙 | `direct_evidence` |
| **`MR-02`** | `01-market-research.md` P2 | FDA MAUDE 网页单日导出上限约 500 条、宽泛查询噪音极大，非结构化英文描述难直接用于 PMS / ISO 14971 故障归因 | `direct_evidence` |
| **`MR-03`** | `01-market-research.md` P3 | 商业情报产品普遍存在高年费、模块化套娃收费与静态长 PDF 出版即过时问题；垂直细分领域缺少免费、公开、持续更新且可审计的基准站 | `direct_evidence` |
| **`MR-04`** | `01-market-research.md` P4 | `app-pain-api` 实证：30% 抱怨检索过滤弱于官网、22% 反感无关推送轰炸、18% 反感强制登录、7% 数据丢失；用户偏好免登录 + 单一主表（*"One tracker beats five"*） | `direct_evidence` |
| **`MR-05`** | `outputs/digest_latest.md` v1 实跑 | v1 live 实跑 87 条：`openfda_510k` 14 天仅 1 条；`openfda_event` 30 条未按 Product Code 故障聚类；Top 10 混入认知障碍光疗误标及纯癌症基础科研噪音 | `direct_evidence` |
| **`MR-06`** | `02-jtbd-and-scope.md` Gate 2 拍板 | 锁定 **Innolitics 钩子模式**：纯静态 `$0/月` 英文公开站（零登录墙/无动态后端）+ 每周 1 篇 LinkedIn/Reddit/X 数据拆解帖，靠双钩子 CTA 反推后端高客单服务 | `inferred` |

### 1.5 首批锁定的 7 个 Class II FDA Product Code（`accessdata.fda.gov` 核验）

| Product Code | 英文官方名称 | 21 CFR 法规号 | 类别 | T 型归属 |
| :--- | :--- | :--- | :--- | :--- |
| **`GWO`** | Preformed Alterable Cranioplasty Plate | 21 CFR 882.5320 | Class II | Primary Tab (80%) |
| **`HRS`** | Bone Fixation Plate | 21 CFR 888.3030 | Class II | Primary Tab (80%) |
| **`MAX`** | Intervertebral Fusion Device with Bone Graft, Lumbar | 21 CFR 888.3080 | Class II | Primary Tab (80%) |
| **`ODP`** | Intervertebral Fusion Device with Bone Graft, Cervical | 21 CFR 888.3080 | Class II | Primary Tab (80%) |
| **`NKB`** | Thoracolumbosacral Pedicle Screw System | 21 CFR 888.3070 | Class II | Primary Tab (80%) |
| **`OLO`** | Orthopedic Stereotaxic Instrument | 21 CFR 882.4560 | Class II | Primary Tab (80%) |
| **`HAW`** | Neurological Stereotaxic Instrument | 21 CFR 882.4560 | Class II | Primary Tab (80%) |

---

## 二、主追溯矩阵表（10 条核心需求：`UN-01` ~ `UN-10`）

> 架构拍板（Gate 2 已通过）：**Innolitics 钩子模式 + T 型双栏纯静态英文公开站（`$0/月` 托管）**  
> - **数据底座与去噪溯源**：`UN-01` ~ `UN-03`  
> - **T 型双栏情报引擎（Primary 7 码 80% + Secondary 跨品类红灯 20%）**：`UN-04` ~ `UN-06`  
> - **公开站体验、历史归档与审计导出**：`UN-07` ~ `UN-08`  
> - **零成本静态运维与双钩子增长闭环**：`UN-09` ~ `UN-10`

| MR ID | UN ID（用户需求） | DI ID（设计输入概要） | DO ID（设计输出） | DV ID（设计验证） | VAL ID（设计确认） | 轨道 | 优先级 | 状态 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `MR-04`, `MR-05` | **`UN-01`** 7 源 + 7 个核验 Product Code 自动周更与健康度容错 | **`DI-01`** 7 个公开信源叠加 7 个核验 Product Code 自动采集，支持配置化 `days`/`fallbackDays`，单源超时/失败不阻断全局并输出源级健康度表，全源失败不覆盖线上旧版 | **`DO-01`** `[现有v1底座]` `run.py` + `sources.json` + `outputs/digest_latest.md`；`[待阶段4增量]` 7 码配置、健康度容错与原子写盘 | **`DV-01`** 离线 mock 单源超时/空结果/全源失败容错单测 + live 全量跑通校验 | **`VAL-01`** 海外同行持续每周访问最新信号，确认覆盖其日常必看 FDA 官源 | 数据底座 | **P0** | 🟡 v1 底座就绪，待 Stage 3 冻结 |
| `MR-04`, `MR-05` | **`UN-02`** T 型精准分栏与纯癌症/非器械基础科研噪音剔除 | **`DI-02`** 按 Primary Tab（Ortho/Craniofacial/Surgical Robotics 80%）与 Secondary Tab（Major Cross-MedTech Signals 20%）精准路由；负向排除纯癌症基础科研/非器械条目，人工抽检误标率 ≤ 5% | **`DO-02`** `[现有v1底座]` `sources.json` 分类规则；`[待阶段4增量]` T 型路由规则、负向词表与永久回归样本集 | **`DV-02`** 含历史误标样本的自动化回归单测（0 误标）+ 50 条随机抽检复核 | **`VAL-02`** 社区读者反馈信噪比明显高于通用新闻聚合与原始检索 | 数据底座 | **P0** | ⬜ 待 Stage 3 冻结规则 |
| `MR-01`, `MR-03` | **`UN-03`** 100% 官方编号直链溯源（K-number/MDR/Recall/NCT/PMID）与英文合规免责声明 | **`DI-03`** 每条输出记录强制携带非空 `official_id` 与合法官方直链 `url`；站点与导出摘要页脚强制展示英文合规免责声明（仅供情报参考，以 FDA/官方原文为准） | **`DO-03`** `[现有v1底座]` `outputs/latest.json` 链接字段；`[待阶段4增量]` `official_id` 强制 Schema 拦截与英文合规免责页脚 | **`DV-03`** JSON Schema 契约测试（`official_id` 与 `url` 非空率 = 100%）+ 脏记录拦截单测 | **`VAL-03`** RA/QA 与顾问确认 1 键可核验 FDA 原文，无合规幻觉顾虑 | 数据底座 | **P0** | ⬜ 待 Stage 3 冻结字段 |
| `MR-01`, `MR-05` | **`UN-04`** 7 个核心 Product Code（`GWO/HRS/MAX/ODP/NKB/OLO/HAW`）的 510(k) 覆盖补齐与 Predicate 线索结构化提取 | **`DI-04`** 按 7 码白名单扩展 `openfda_510k` 时间窗口（≥90 天）补齐覆盖缺口；结构化输出 `k_number`、`product_code`、`applicant`、`decision_date` 及可得 Predicate 线索与 510(k) Summary 直链 | **`DO-04`** `[待阶段4实现]` 7 码 510(k) 专项抓取器与 Predicate 线索提取模块（基于 `run.py` + `sources.json` 增量演进） | **`DV-04`** 7 码离线 fixture 单测 + 抽样 ≥7 条真实 K-number 与 `accessdata.fda.gov` 逐字段核对 | **`VAL-04`** 目标领域 RA/R&D 同行确认查 7 码有效 510(k) 谱系比手工翻 FDA 显著省时 | T 型主栏 | **P0** | ⬜ 待 Stage 3 冻结 Schema |
| `MR-02`, `MR-05` | **`UN-05`** MAUDE 不良事件按 7 个 Product Code 突破 500 条限制去噪与故障模式统计聚类 | **`DI-05`** 通过 openFDA API 分页/时间切片按 7 码拉取并去重 `openfda_event`，突破网页单日 500 条导出限制；按故障模式聚类统计并保留原始 `mdr_report_key` 溯源列表 | **`DO-05`** `[待阶段4实现]` MAUDE 7 码分页采集器、MDR 去重与故障模式聚类聚合模块 | **`DV-05`** 离线 MAUDE 分页/去重/聚类回归单测 + 抽检 ≥10 条核对原始 MDR 文本一致性 | **`VAL-05`** RA/QA 在 PMS / ISO 14971 场景中反馈故障聚类结果可直接辅助风险评估 | T 型主栏 | **P0** | ⬜ 待 Stage 3 冻结分类表 |
| `MR-02`, `MR-04` | **`UN-06`** 副栏跨品类重磅 FDA 获批与 Class I 高危 Recall 红灯雷达 | **`DI-06`** 独立生成 Secondary Tab (20%)，聚焦跨品类重磅 FDA 获批（如 De Novo / PMA / 高关注 510(k)）及 Class I 高危召回红灯置顶，低危无关召回不刷屏 | **`DO-06`** `[现有v1底座]` `sources.json` 权重配置；`[待阶段4增量]` Class I 红灯分级器与 Secondary Tab 数据管道 | **`DV-06`** Class I 召回置顶与跨品类重磅信号筛选单测 + 非高危低噪拦截测试 | **`VAL-06`** 泛 MedTech 读者因 Class I 红灯与重磅获批主动转发或收藏站点 | T 型副栏 | **P0** | ⬜ 待 Stage 3 冻结阈值 |
| `MR-04`, `MR-06` | **`UN-07`** 免登录秒开英文公开站（桌面 ≥1280px + 窄视口 ≤768px 多维组合过滤 + 空状态） | **`DI-07`** 全英文纯静态公开站，零注册/零登录墙；支持 T 型 Tab 切换、7 码筛选、信号类型、厂家与关键词组合过滤；桌面 ≥1280px 与窄视口 ≤768px 无横向溢出；0 命中提供清晰空状态与一键重置 | **`DO-07`** `[现有v1底座]` `outputs/index.html`；`[待阶段4重构]` 英文 T 型双栏公开站前端与多维客户端过滤引擎 | **`DV-07`** 桌面 ≥1280px 与窄视口 ≤768px 渲染检查、组合过滤/空状态/重置端到端验证、控制台零报错 | **`VAL-07`** 首次访问的海外同行 30 秒内免登录即可筛出目标 Product Code 信号 | 公开站体验 | **P0** | ⬜ 待 Stage 3 冻结交互 |
| `MR-03`, `MR-04` | **`UN-08`** 历史累积归档（不覆盖往期）与一键导出干净 `UTF-8-SIG` 审计 CSV | **`DI-08`** 每次周更按 `official_id` 幂等增量合并至历史归档 JSON，绝不覆盖往期记录；前端支持按当前筛选或全量一键导出 `UTF-8-SIG`（带 BOM）审计 CSV，含官方 ID 与直链且无 `None`/`null` 泄漏 | **`DO-08`** `[待阶段4实现]` 增量历史归档合并器 + 浏览器端/静态构建 `UTF-8-SIG` 审计 CSV 导出模块 | **`DV-08`** 连续两次运行幂等零丢失单测 + CSV 首 3 字节 `\xef\xbb\xbf` 断言 + Excel 实测零乱码/零错列 | **`VAL-08`** 用户直接导出 CSV 并入内部 Excel 审评/PMS 工作表，无需二次清洗 | 归档与导出 | **P0** | ⬜ 待 Stage 3 设计模型 |
| `MR-06` | **`UN-09`** 纯静态零成本托管（GitHub Pages/Cloudflare Pages）+ GitHub Actions 自动周更（`$0/月`） | **`DI-09`** 完整构建与发布流水线通过 GitHub Actions 定时每周自动运行（支持手动 `workflow_dispatch`），产出纯静态文件部署至 GitHub Pages / Cloudflare Pages；无动态后端数据库，月运维成本 = `$0` | **`DO-09`** `[待阶段4实现]` `.github/workflows/weekly-intel.yml` 自动周更与静态部署流水线 | **`DV-09`** GitHub Actions dry-run / 实跑绿灯验证 + 失败时保护线上已有静态产物不被覆盖测试 | **`VAL-09`** 连续 ≥2 周无人值守自动周更稳定运行，公开站持续在线秒开 | 运维底座 | **P0** | ⬜ 待 Stage 3 设计流程 |
| `MR-06` | **`UN-10`** 站内双钩子 CTA（每周英文摘要订阅 + 自定义 Product Code 定制询盘）与每周社媒拆解素材一键导出 | **`DI-10`** 站点页头/页脚植入双钩子 CTA（① 免费订阅每周英文摘要 Mail/Substack；② 自定义 Product Code 追踪或竞品/MAUDE 深度拆解联系作者 LinkedIn/Email/简短需求表，URL 配置化）；内置每周社媒拆解素材（Markdown/要点包）导出供 LinkedIn / Reddit / X 发布 | **`DO-10`** `[待阶段4实现]` 配置化双钩子 CTA 组件 + 周度社媒拆解素材导出脚本（`outputs/social_teardown_latest.md`） | **`DV-10`** 双钩子 CTA 链接可达性与占位降级测试 + 社媒拆解素材含真实官方编号与统计数据校验 | **`VAL-10`** 14 天内达成验证线：`≥30` 位精准访客留邮或收藏 + `≥3` 条真实海外同行私信或定制询盘 | 增长闭环 | **P0** | ⬜ 待 Stage 3 冻结配置 |

---

## 三、P0 级 DI 量化规格卡（可直接转化为自动化测试 / 验收用例）

> 以下为 `DI-01` ~ `DI-10` 的 P0 级量化规格基线，将于 Stage 3 同步并冻结至 `03-prd.md` 与 `04-design-and-tech-spec.md`。

| DI ID | 量化指标与硬性约束 | 边界 / 异常行为 | 自动化 / 客观验证方法（DV） |
| :--- | :--- | :--- | :--- |
| **`DI-01`** | 7 个配置源（`pubmed`、`openfda_510k`、`openfda_recall`、`openfda_event`、`clinicaltrials_v2`、`medtechdive`、`orthospinenews`）+ 7 个核验 Product Code 自动周更；单源超时或 HTTP 5xx 记录 `status=error` 并继续其余源；空结果按 `fallbackDays` 回退 | 全部信源失败时以非零退出码终止，**绝不覆盖**线上已有成功静态产物与历史归档 | 离线 mock 模拟单源超时/空结果/全源失败；断言健康度表完整且旧产物完好 |
| **`DI-02`** | Primary Tab 覆盖 7 码（`GWO`/`HRS`/`MAX`/`ODP`/`NKB`/`OLO`/`HAW`）及骨科/颅颌面/手术机器人领域；Secondary Tab 仅收录跨品类重磅获批与 Class I 召回；负向排除纯癌症基础科研/非器械条目；人工抽检误标率 **≤ 5%** | 未命中 Primary 7 码且非跨品类重磅/Class I 红灯的条目不得污染主副双栏 | 含 ≥10 条历史正负样本的永久离线回归集，断言负样本误标数 = `0` |
| **`DI-03`** | 100% 输出条目必须包含非空 `official_id`（K-number / MDR / Recall Event ID / NCT / PMID / 规范化 GUID）及合法 `http(s)://` 官方直链 `url`；页面与导出文档强制带英文合规免责声明 | 缺失 `official_id` 或非法 URL 的脏记录在清洗阶段直接丢弃并记日志，严禁进入前端或 CSV | JSON Schema 断言 `len(items) > 0` 且 `all(i.get("official_id") and i.get("url", "").startswith("http") for i in items)` |
| **`DI-04`** | 按 7 码白名单（`GWO`, `HRS`, `MAX`, `ODP`, `NKB`, `OLO`, `HAW`）拉取 ≥90 天 `openfda_510k` 窗口；每条结构化输出 `k_number`、`product_code`、`applicant`、`decision_date` 及 Predicate 线索 | FDA API 暂缺某条 Predicate 字段时平滑降级标为 `See FDA 510(k) Summary PDF` 并附官方直链，严禁编造 | 7 码离线 fixture 断言必填字段完整；抽样 ≥7 条真实 K-number 与 FDA 官网逐字段核对 |
| **`DI-05`** | 按 7 码分页/时间切片拉取 `openfda_event`（突破网页 500 条限制），按 `mdr_report_key` 去重，输出标准化故障模式聚类（如 Mechanical/Breakage、Loosening/Migration、Software/Navigation、Sterility/Packaging、Use Error/Other）及溯源 MDR 列表 | 原始叙述为空或过短时平滑降级归入 `Unspecified / Review Required`，不得捏造归因 | 离线 MAUDE 分页与去重聚类单测；抽检 ≥10 条核对原始 MDR 文本一致性 |
| **`DI-06`** | Secondary Tab (20%) 自动识别并置顶 FDA Class I 高危 Recall 红灯（带召回等级、原因与官方直链）及跨品类重磅 FDA 获批；单周副栏展示条数受控且不混入低危无关条目 | 当周无新增 Class I 召回时展示明确空态提示 `No new Class I recalls in current window`，不拿低危凑数 | Class I 置顶排序单测 + 非高危过滤断言 + 零召回空态测试 |
| **`DI-07`** | 全英文纯静态公开站，零登录墙；支持 Tab 切换、7 码筛选、事件类型、厂家与关键词至少 5 维过滤；在 ≥1280px 桌面端与 ≤768px 窄视口下无横向滚动条、无控制台报错 | 组合筛选命中 0 条时展示清晰英文空状态与一键 `Reset Filters` 按钮，不白屏 | 桌面 + 窄视口布局检查 + 组合过滤/重置/空状态端到端验证 |
| **`DI-08`** | 增量合并至历史归档文件（按 `official_id` 去重，单调非减）；一键导出 CSV 首 3 字节恒为 `UTF-8-SIG` BOM（`\xef\xbb\xbf`），含官方编号与直链，列结构固定 | 空字段统一输出 `""`，严禁出现 `None` / `null` 字面量或未转义换行破坏列结构 | 连续二次合并幂等单测 + 首 3 字节 `\xef\xbb\xbf` 断言 + `csv.DictReader` 全行完整性校验 |
| **`DI-09`** | GitHub Actions 周度定时触发 + 手动触发；仅输出纯静态资源至 GitHub Pages / Cloudflare Pages；零动态数据库与零付费运行时依赖（`$0/月`） | 采集或构建步骤返回非零退出码时中止发布步骤，保护线上现有版本不受影响 | Workflow 语法/dry-run 校验 + 构建失败拦截发布验证 |
| **`DI-10`** | 站内页头/页脚渲染配置化双钩子 CTA（订阅链接 + 自定义 Product Code 询盘入口，不硬编码私密信息）；自动产出周度英文社媒拆解素材（含核心数据与官方编号）供 LinkedIn / Reddit / X 发布 | 外部订阅或表单链接未配置时优雅降级为可见的联系占位提示，杜绝死链 `404` | CTA 配置渲染/无 404 检查 + 社媒素材非空与官方编号校验 |

### 3.2 系统硬不变量与属性测试基线（`INV-01` ~ `INV-05`）

> 对齐新版 `PLAYBOOK.md` 第六节「**往大了提**」与「**交活要实证**」：将关键约束固化为可机检的系统硬不变量；**所有 `DV-01`~`DV-10` 签核必须附真实命令输出 / 测试日志 / 截图路径作为实证，不得仅口头勾选。**

| 不变量 ID | 映射 DI | 硬不变量陈述（恒为 True，违者即阻断上线） | 属性 / 回归测试要求 |
| :--- | :--- | :--- | :--- |
| **`INV-01`** | `DI-03` | **官方溯源不变量**：对任意进入最终静态站点、JSON 或 CSV 的有效记录，`official_id` 非空且 `url` 以 `http://` 或 `https://` 开头恒为 `True`；缺失者必须在清洗阶段拦截并记日志。 | 全量产物 JSON 遍历断言 + 脏记录注入拦截测试 |
| **`INV-02`** | `DI-02`, `DI-06` | **防退化去噪不变量**：历史上每修过 1 条分类误标或科研噪音（如认知障碍光疗、乳腺癌 MOF、肾癌荧光探针），必须追加进永久离线回归测试集，恒保持 7 码主栏误标数 = `0`。 | 永久正负样本回归集（随 Bug 修复只增不减） |
| **`INV-03`** | `DI-08` | **幂等归档不变量**：连续执行 `N` 次周度采集与归档合并，历史库记录数单调非减且按 `official_id` 去重后无重复主键，绝不覆盖或丢失往期记录。 | 连续二次/多次模拟合并幂等测试 |
| **`INV-04`** | `DI-08` | **导出编码与结构不变量**：生成审计 CSV 首 3 字节恒为 `UTF-8-SIG` BOM（`\xef\xbb\xbf`），每行记录列数与表头严格一致、无 `None` / `null` 字面量泄漏。 | 字节头断言 + `csv.DictReader` 全行完整性校验 |
| **`INV-05`** | `DI-01`, `DI-04`, `DI-05`, `DI-09` | **容错、旧版保护与平滑降级不变量**：单源超时/HTTP 5xx 不阻断其余信源；全源失败或构建异常时以非零状态退出且**绝不覆盖线上已有静态旧版与历史归档**；API 缺失 Predicate 或 MAUDE 文本为空时平滑降级为明确占位文案，不崩溃、不编造。 | 故障注入测试（单源超时 / 全源失败保护旧版 / 空字段平滑降级） |

---

## 四、双向追溯完整性检查与 Stage 3 衔接

### 4.1 正向追溯审计（Forward Audit：`MR → UN → DI → DO → DV → VAL`）

- `MR-01`（510(k)/Predicate 手工极慢与商业库天价）→ 已由 `UN-03`、`UN-04` 承接，链路闭合至 `VAL-03`、`VAL-04`。
- `MR-02`（MAUDE 500 条限制与故障归因噪音）→ 已由 `UN-05`、`UN-06`、`UN-08` 承接，链路闭合至 `VAL-05`、`VAL-06`、`VAL-08`。
- `MR-03`（商业大库套娃与静态长 PDF 过时）→ 已由 `UN-03`、`UN-08` 承接，链路闭合至 `VAL-03`、`VAL-08`。
- `MR-04`（检索弱/噪音/强登录/丢数据红线）→ 已由 `UN-01`、`UN-02`、`UN-06`、`UN-07`、`UN-08` 承接，链路闭合。
- `MR-05`（v1 实跑 510(k) 覆盖缺口、MAUDE 未聚类、分类误标）→ 已由 `UN-01`、`UN-02`、`UN-04`、`UN-05` 全部定向覆盖，无遗漏。
- `MR-06`（Innolitics 钩子模式与 `$0/月` 纯静态红线）→ 已由 `UN-07`、`UN-09`、`UN-10` 承接，链路闭合至 14 天验证线 `VAL-10`。

### 4.2 反向追溯审计（Backward Audit：`DO → DI → UN → MR`）

- 全部 10 条设计输出 `DO-01`~`DO-10` 均严格对应 1 条 `DI` 与 `UN`，并可上溯至 `MR-01`~`MR-06`，**无孤儿项、无无源镀金功能（No Gold-Plating）**。
- **Non-Goals 防蔓延与旧版清理确认**：已彻底清除旧版中文翻译流水线、国内第三方表格专用适配与国内付费社群收款链路；重账号/登录墙、动态后端数据库、NMPA/集采爬虫、自建支付中台与移动端 App 均未进入 `UN`/`DI`/`DO`。

### 4.3 Stage 3（当前进行中）规格冻结重点

1. **`03-prd.md` 冻结**：细化 T 型双栏 7 码交互流程、Given/When/Then 验收标准、空态/异常态、英文合规免责声明及双钩子 CTA 转化埋点。
2. **`04-design-and-tech-spec.md` 冻结**：定稿统一 JSON Schema、7 码 510(k)/MAUDE 分页抓取与聚类规则、增量历史归档结构、GitHub Actions 周更工作流及 `INV-01`~`INV-05` 机检策略。
3. **OpenSpec 变更提案**：执行 `/openspec-propose` 冻结 `DI-01`~`DI-10` 并签核 Gate 3 后，方可进入 Stage 4 修改 `run.py` 与 `sources.json`。

