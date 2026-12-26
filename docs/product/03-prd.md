# 03 - 产品需求文档（PRD）

> **阶段 3 产物** · 上游真源：[02-jtbd-and-scope.md](./02-jtbd-and-scope.md)、[02b-design-traceability-matrix.md](./02b-design-traceability-matrix.md)（唯一权威编号真源：`UN-01~10` / `DI-01~10` / `INV-01~05`）、[00-dev-plan.md](./00-dev-plan.md)。  
> **核心拍板口径（Gate 2 已签核）**：**英文海外主战 · Innolitics 钩子模式 · T 型双栏纯静态公开站（`$0/月` 托管）**。  
> - **Primary Tab (80%)**：聚焦 7 个经 `accessdata.fda.gov` 核验的 Class II FDA Product Code——`GWO` (21 CFR 882.5320)、`HRS` (21 CFR 888.3030)、`MAX` (21 CFR 888.3080)、`ODP` (21 CFR 888.3080)、`NKB` (21 CFR 888.3070)、`OLO` (21 CFR 882.4560)、`HAW` (21 CFR 882.4560)，覆盖骨科/颅颌面植入物与手术机器人/导航核心赛道。  
> - **Secondary Tab (20%)**：跨品类重磅 FDA 获批（De Novo / PMA / 高关注 510(k)）与 **Class I 高危召回红灯**置顶雷达。  
> - **分发与增长闭环**：GitHub Actions（`.github/workflows/weekly-meddev-intel.yml`）自动周更部署至 GitHub Pages / Cloudflare Pages（`$0/月`），零登录秒开 + 一键导出 `UTF-8-SIG` 审计 CSV + 每周英文社媒拆解 Markdown 素材，驱动页头/页脚双钩子 CTA。

---

## 1. 产品目标与成功指标

### 1.1 北极星指标（North Star Metric · 14 天验证线）
- **14 天高意向商业验证线**：公开站上线后 14 天内达成 **`≥ 3` 条真实海外同行私信/定制询盘**（LinkedIn DM / Email / 定制表单，询问自定义 Product Code 追踪或竞品 510(k)/MAUDE 深度拆解）**且** **`≥ 30` 位精准海外 MedTech 访客留邮或收藏**。

### 1.2 MVP 核心成功指标
| 指标类别 | 指标名称 | 目标值（14 天窗口） | 对应追溯 ID | 采集方式 |
| :--- | :--- | :--- | :--- | :--- |
| **增长转化** | 真实海外同行私信 / 定制询盘数 | `≥ 3` 条 | `UN-10`, `VAL-10` | `custom_inquiry_cta_click` + 私信/邮箱手工核验 |
| **增长留存** | 精准访客留邮订阅 / 收藏数 | `≥ 30` 位 | `UN-10`, `VAL-10` | `newsletter_cta_click` + 邮件列表新增计数 |
| **核心任务完成** | 免登录首次访问 30 秒内完成筛选或导出比例 | `≥ 40%` 活跃会话 | `UN-07`, `UN-08` | `filter_apply` / `csv_export` 会话占比 |
| **信任与溯源** | 官方编号直链点击率（核验 FDA/PubMed 原文） | `≥ 25%` 活跃会话 | `UN-03`, `VAL-03` | `official_link_click` 会话占比 |
| **内容分发** | 每周社媒数据拆解帖发布数（LinkedIn/Reddit/X） | `≥ 2` 篇 / 14 天 | `UN-10`, `VAL-10` | 基于 `weekly_social_teardown.md` 人工发布记录 |

### 1.3 护栏指标（Guardrail Metrics）
- **首屏加载性能**：纯静态页面首屏可交互时间（TTI / LCP） **`< 1s`**（GitHub Pages / Cloudflare Pages CDN 直出）。
- **前端稳定性**：桌面（`≥ 1280px`）与窄视口（`≤ 768px`）均保持 **浏览器控制台零报错（0 Console Errors）** 且无横向滚动条溢出。
- **100% 官方编号溯源（`INV-01`）**：进入前端展示、JSON 归档与导出 CSV 的记录，`official_id` 与合法 `http(s)://` 官方直链完整率恒为 **100%**。
- **低噪信噪比（`INV-02`）**：Primary Tab 骨科/颅颌面/手术机器人主栏人工抽检 50 条误标率 **`≤ 5%`**，历史负样本回归集误标数恒为 **`0`**。
- **零登录摩擦与零月度运维成本**：全站 **0 注册/登录墙**，后端动态服务器与付费数据库依赖为 **`0`**，月度托管运维成本 **`$0/月`**。

### 1.4 严格冻结的 Non-Goals（MVP 明确不做）
1. **无中文 AI 翻译流水线**：全站面向海外与出海英文工作流，保持原始英文临床/法规术语，避免翻译失真与 LLM 成本。
2. **无飞书专属表适配**：废弃旧版飞书中文列格式，统一输出国际通用英文表头 `UTF-8-SIG` 审计 CSV。
3. **无小报童 / 知识星球 / 自建支付中台**：不做国内付费社群与收款闭环，聚焦 Innolitics 公开钩子 + 定制咨询反推模式。
4. **无 NMPA / 集采爬虫**：MVP 仅覆盖 FDA / PubMed / ClinicalTrials.gov / 英文权威行业 RSS 等 7 个稳定公开源。
5. **无登录墙、无账号权限系统、无动态后端数据库、无移动端原生 App**。

---

## 2. 目标用户与核心流程

### 2.1 角色定义
| 角色 | 典型背景 | 核心任务（JTBD） | 核心痛点 |
| :--- | :--- | :--- | :--- |
| **骨科/机器人 RA/QA 工程师** | 海外或出海器械企业法规与质量团队 | 每周追踪竞品 510(k) Predicate 谱系、MAUDE 故障模式（服务 PMS / ISO 14971）及 Class I 召回红灯 | 手工翻 FDA 网页与 PDF 极慢；MAUDE 单日导出受限于 500 条且噪音大；商业库年费数万美元 |
| **产品经理（PM）与研发工程师（R&D）** | 脊柱、创伤、颅颌面、骨科导航/机器人团队 | 监控 7 个核心 Product Code 的新获批技术特征、临床试验动向与同类产品失效模式 | 通用新闻聚合充斥无关癌症基础科研，缺少按 FDA Product Code 精准归类的单一视图 |
| **独立 MedTech 法规/临床顾问** | 欧美自由执业 RA/Clinical Consultants | 快速检索某 Product Code 近半年 510(k) 与 MAUDE 基准数据，导出干净 CSV 写入客户交付报告 | 现有免费工具强登录、检索弱、导出数据需要二次清洗，且静态 PDF 报告出版即过时 |

### 2.2 主流程（Happy Path）
```text
入口（LinkedIn/Reddit/X 每周英文拆解帖 或 书签直达公开站）
  -> 步骤 1：免登录秒开（<1s），默认进入 Primary Tab（80%：7 个核验 Product Code 骨科/颅颌面/手术机器人主栏）
  -> 步骤 2：顶部浏览本期 KPI 指标条与 7 码 MAUDE 故障模式水平条形图，快速掌握周度异常信号
  -> 步骤 3：按 Product Code（GWO/HRS/MAX/ODP/NKB/OLO/HAW）、信号类型、厂家、关键词进行多维组合过滤
  -> 步骤 4：点击官方编号徽章（K-number / MDR / Recall ID / NCT / PMID）一键跳转 FDA/官方原文核验，或点击 `Export Audit CSV` 导出带 BOM 的 `UTF-8-SIG` 审计表格直接用于 Excel
  -> 步骤 5：切换 Secondary Tab（20%），10 秒巡检跨品类重磅 FDA 获批与 Class I 高危召回红灯
  -> 步骤 6：通过页头/页脚双钩子 CTA 留邮订阅每周英文摘要，或发起自定义 Product Code 追踪/深度拆解私信询盘
```

### 2.3 关键异常与空状态（4 类必覆盖）
| 异常 / 空状态场景 | 触发条件 | 系统预期表现 | 关联不变量 |
| :--- | :--- | :--- | :--- |
| **1. 组合筛选 0 命中** | 用户叠加 Product Code、信号类型、厂家与关键词后匹配记录数为 `0` | 列表区渲染清晰英文空状态卡片（`No signals match the current filter criteria.`）并提供一键 **`Reset Filters`** 按钮；严禁白屏或报错 | `DI-07` |
| **2. 单源拉取失败 / 全源失败降级** | 某公开 API 超时、触发 HTTP 429/5xx 或网络抖动；极端情况下全部 7 源失败 | 单源失败记录 `status="error"` 写入健康度报告并展示在页脚 Source Health 徽章，其余信源正常生成发布；**全源失败或校验不通过时进程以非零状态码退出，GitHub Actions 中止部署，绝不覆盖线上已有旧版静态站与 `history.json`** | `INV-05`, `DI-01`, `DI-09` |
| **3. FDA API 缺失 Predicate 或 MAUDE 文本为空** | openFDA 510(k) 记录未返回 `predicate` 线索，或 MAUDE `mdr_text` 为空/过短 | 510(k) 卡片平滑降级显示 `See FDA 510(k) Summary PDF` 并附官方直链；MAUDE 归入 `Unspecified / Review Required` 分桶并保留 `mdr_report_key` 溯源；严禁模型臆造或抛出未捕获异常 | `INV-05`, `DI-04`, `DI-05` |
| **4. 外部 CTA 链接未配置 / 占位态** | 订阅表单或定制询盘外部 URL 尚未配置或为空字符串 | 渲染可见的优雅降级联系提示（如预设 `mailto:` 或 `Coming soon — reach out via LinkedIn` 状态文案），杜绝死链 `404` 或点击无响应 | `DI-10` |

---

## 3. 功能需求与验收标准（User Stories & AC）

> 以下 10 个核心 User Stories 严格 1:1 映射 DTM `UN-01~10` 与 `DI-01~10`，覆盖数据底座、T 型主副双栏、公开站交互、历史归档与 CSV 导出、`$0/月` 自动化运维及双钩子增长闭环。

### Story 1：7 源 + 7 核验 Product Code 自动周更与源级健康度容错（`UN-01` / `DI-01` / `INV-05`）
- **用户故事**：作为海外骨科 RA/QA 工程师，我希望每周自动汇总 7 个权威公开源并精准覆盖 7 个核验 Class II Product Code（`GWO`/`HRS`/`MAX`/`ODP`/`NKB`/`OLO`/`HAW`），且单源故障不拖垮整期更新，以便我能稳定依赖该站作为每周必看雷达。
- **验收标准（Given / When / Then）**：
  - **Given** `sources.json` 配置了 7 个启用信源（`pubmed`、`openfda_510k`、`openfda_recall`、`openfda_event`、`clinicaltrials_v2`、`medtechdive`、`orthospinenews`）与 7 个核验 Product Code 白名单，**When** 执行采集管线，**Then** 系统按各源 `days` 窗口拉取数据，若某源返回 0 条则自动按 `fallbackDays` 阶梯回退重试，并生成包含 7 源状态、拉取数、入库数与耗时的 `RunHealthReport`。
  - **Given** 模拟其中 1 个信源发生超时或 HTTP 500 报错，**When** 执行采集管线，**Then** 该源在健康度报告中标记为 `status="error"` 并记录错误摘要，其余 6 个信源照常完成采集与静态站点构建。
- **边界与异常**：若全部 7 个信源均失败或有效总条数为 `0`，管线必须以非零退出码终止，严禁覆盖线上已存在的 `site/index.html`、`site/data/latest.json` 与 `site/data/history.json`。

### Story 2：T 型双栏精准去噪与非器械科研噪音剔除（`UN-02` / `DI-02` / `INV-02`）
- **用户故事**：作为骨科/手术机器人 PM 与 R&D，我希望主栏只展示与骨科、颅颌面植入物及手术机器人/导航高度相关的信号，彻底过滤纯癌症基础科研或非器械误标噪音，以便把阅读时间全部花在高信噪比情报上。
- **验收标准（Given / When / Then）**：
  - **Given** 采集管线输入包含 7 码骨科/导航记录、跨品类 Class I 召回记录以及历史误标噪音样本（如认知障碍光疗、乳腺癌 MOF 材料、肾癌荧光探针），**When** 执行 T 型路由与负向排除规则，**Then** 7 码及相关骨科/颅颌面/手术机器人信号进入 `tab_lane="primary"`，跨品类重磅获批与 Class I 召回进入 `tab_lane="secondary"`，纯癌症基础科研与非器械噪音全部被拦截剔除。
  - **Given** 从真实周度运行结果中随机抽取 50 条 Primary Tab 记录进行人工复核，**When** 核验领域相关性，**Then** 误标率 `≤ 5%`，且永久离线负样本回归集误标数恒等于 `0`。
- **边界与异常**：未命中 7 码主栏规则且不符合 Secondary Tab 重磅/Class I 条件的低相关条目直接丢弃并计入过滤日志，不得回退塞入任一栏目。

### Story 3：100% 官方编号直链溯源与英文合规免责声明（`UN-03` / `DI-03` / `INV-01`）
- **用户故事**：作为独立 MedTech 法规顾问，我希望每一条情报都附带真实的官方编号与一键直达官方页面的链接，并带有清晰的合规免责声明，以便我直接核验原文并在客户沟通中零顾虑引用。
- **验收标准（Given / When / Then）**：
  - **Given** 清洗管线收到一批原始采集记录（含部分缺失编号或非法 URL 的脏记录），**When** 执行 Schema 校验拦截器，**Then** 缺失非空 `official_id` 或 `url` 非 `http://`/`https://` 开头的记录被强制丢弃并记入 `dropped_invalid_count`；进入 `latest.json`、`history.json`、`index.html` 与 `ortho_fda_signals.csv` 的记录 `official_id` 与合法 `url` 覆盖率恒为 `100%`。
  - **Given** 用户打开公开站或导出周度文档，**When** 查看任意条目与页面页脚，**Then** 每条记录均展示可点击的官方编号徽章（`K-number` / `MDR` / `Recall ID` / `NCT` / `PMID`），新标签页直达官方页面，且页脚明确展示英文合规免责声明。
- **边界与异常**：RSS 新闻条目若无官方监管编号，必须生成规范化唯一 GUID/Slug 作为 `official_id` 并附带原始权威媒体 URL，严禁留空或填充 `"None"` / `"null"`。

### Story 4：7 码 510(k) 覆盖补齐与 Predicate 线索结构化提取（`UN-04` / `DI-04` / `INV-05`）
- **用户故事**：作为骨科 RA 工程师，我希望按 `GWO`、`HRS`、`MAX`、`ODP`、`NKB`、`OLO`、`HAW` 7 个核验 Product Code 查看近 180 天（≥90 天）的 510(k) 获批记录及 Predicate 线索，以便快速梳理竞品实质等同（SE）谱系。
- **验收标准（Given / When / Then）**：
  - **Given** openFDA 510(k) 采集器配置 7 码白名单与 `days=180`（回退 `365` 天），**When** 执行采集与映射，**Then** 每条 510(k) 记录均结构化输出 `k_number`（作为 `official_id`）、`product_code`、`applicant`、`decision_date`、`predicate_hint` 及指向 `accessdata.fda.gov` 510(k) 数据库的直链 `url`。
  - **Given** 某条真实 510(k) 记录通过 openFDA API 返回但未携带可解析的 Predicate 字段，**When** 执行映射与前端渲染，**Then** `predicate_hint` 平滑降级为 `"See FDA 510(k) Summary PDF"` 并保留官方直链，绝不编造 K-number。
- **边界与异常**：单个 Product Code 在 180 天内若恰无新获批，健康度与统计卡片显示 `0`，不误报为采集错误。

### Story 5：MAUDE 不良事件按 7 码突破 500 条限制分页去噪与故障模式聚类（`UN-05` / `DI-05` / `INV-05`）
- **用户故事**：作为质量与 PMS 工程师，我希望系统按 7 个核验 Product Code 分页采集 MAUDE 不良事件（突破官网单日 500 条导出上限）、按 `mdr_report_key` 去重并聚类成标准化故障模式，同时保留原始 MDR 编号溯源，以便直接辅助 ISO 14971 风险分析。
- **验收标准（Given / When / Then）**：
  - **Given** openFDA MAUDE 接口按 7 个 `device.device_report_product_code` 返回多页数据（总量超过单页 100 条或官网 500 条上限，且包含重复 `mdr_report_key`），**When** 执行分页采集、去重与规则归因聚类，**Then** 管线输出按 `mdr_report_key` 去重后的精准计数与标准化故障模式分布（`Mechanical / Breakage`、`Loosening / Migration / Dislocation`、`Software / Navigation / Tracking`、`Sterility / Packaging / Labeling`、`Infection / Tissue / Biological`、`Unspecified / Review Required`），每个聚类均附带可点击的溯源 `sample_mdr_keys` 与官方直链。
  - **Given** 前端页面加载完成，**When** 用户点击 MAUDE 故障模式水平条形图中的某一分类（如 `Software / Navigation / Tracking`），**Then** 下方信号列表联动过滤展示该故障模式对应的 MDR 溯源条目。
- **边界与异常**：若某条 MDR 的事件叙述文本为空或不足 15 字符，自动归入 `Unspecified / Review Required`，严禁强行猜测机械或软件故障。

### Story 6：副栏（20%）跨品类重磅 FDA 获批与 Class I 高危召回红灯雷达（`UN-06` / `DI-06` / `INV-02`）
- **用户故事**：作为关注全行业监管风向的 MedTech 从业者，我希望在副栏快速扫一眼本周全行业跨品类重磅 FDA 获批与 Class I 最高级别高危召回红灯，且不被大量低危 Class III 召回刷屏。
- **验收标准（Given / When / Then）**：
  - **Given** 本期采集到跨品类 Class I 召回、Class II/III 普通召回以及跨品类高分 FDA 获批，**When** 构建 Secondary Tab 数据集，**Then** 所有 `classification == "Class I"` 的召回以红灯徽章置顶排序展示（含召回原因、厂家与官方 Recall Event ID 直链），非目标 7 码的低危 Class III 召回被过滤不进入副栏。
  - **Given** 某周监测窗口内无新增 Class I 召回，**When** 用户切换至 Secondary Tab，**Then** 红灯区明确展示英文空态提示 `"No new Class I recalls in current window"`，不拿低危召回充数。
- **边界与异常**：副栏总展示条数保持受控（如 Top 20 跨品类重磅信号 + 全部本期 Class I 召回），确保 80/20 T 型信息密度不失衡。

### Story 7：免登录秒开英文公开站与 5 维组合过滤（`UN-07` / `DI-07`）
- **用户故事**：作为首次从 LinkedIn/Reddit 点击进站的海外同行，我希望无需注册或登录即可在 1 秒内打开站点，并在桌面或手机上通过多维组合过滤在 30 秒内找到我关心的 Product Code（如 `OLO` 或 `GWO`）情报。
- **验收标准（Given / When / Then）**：
  - **Given** 匿名用户在未登录状态下分别使用桌面端（视口 `≥ 1280px`）与移动端（视口 `≤ 768px`）访问 `site/index.html`，**When** 页面加载完成，**Then** 无需任何登录弹窗即可直接交互，首屏 `< 1s` 呈现，控制台零报错，两种视口均无横向溢出滚动条。
  - **Given** 用户处于 Primary Tab，**When** 依次叠加筛选条件：① Tab 切换、② Product Code 芯片（如 `OLO`）、③ 信号类型（如 `510(k)`）、④ 厂家名称、⑤ 关键词搜索，**Then** 列表与命中计数实时更新；当组合命中为 `0` 时展示英文空状态与一键 `Reset Filters` 按钮，点击后恢复默认全量视图。
- **边界与异常**：用户输入包含特殊正则字符（如 `[`、`(`、`*`）的搜索词时，客户端过滤采用安全字面量匹配，不得抛 JS 异常。

### Story 8：幂等历史累积归档与一键导出 `UTF-8-SIG` 审计 CSV（`UN-08` / `DI-08` / `INV-03` / `INV-04`）
- **用户故事**：作为需要将法规信号并入内部 Excel 追踪表的 RA/QA 与顾问，我希望网站每周增量沉淀历史记录而非覆盖清空往期，且能一键导出在 Excel 中零乱码、零错列的审计 CSV。
- **验收标准（Given / When / Then）**：
  - **Given** 已有包含 `M` 条历史记录的 `site/data/history.json`，**When** 连续执行 2 次相同周度采集与归档合并，**Then** 归档记录按 `official_id` 幂等去重合并，总记录数单调非减（`>= M`），无重复主键，往期记录的 `first_seen_at` 保持不变且零丢失。
  - **Given** 用户在站点点击 `Export Audit CSV`（支持导出当前筛选结果或全量归档），**When** 浏览器下载 CSV 文件或 CI 预生成 `site/data/ortho_fda_signals.csv`，**Then** 文件首 3 字节恒为 `UTF-8-SIG` BOM（`\xef\xbb\xbf`），表头固定为英文审计列（含 `official_id`、`product_codes`、`url` 等），每行列数与表头严格一致，缺失字段输出空字符串 `""`，绝不出现 `"None"` / `"null"` 字面量或未转义换行符。
- **边界与异常**：当当前筛选结果为 `0` 条时，`Export Filtered CSV` 按钮置灰禁用并提示无可导出记录，防止下载空壳误导文件。

### Story 9：`$0/月` 纯静态自动周更流水线与线上旧版保护（`UN-09` / `DI-09` / `INV-05`）
- **用户故事**：作为独立运营该情报站的维护者，我希望全链路通过 GitHub Actions 每周定时自动采集、校验并部署至 GitHub Pages / Cloudflare Pages，月运维成本为 `$0`，且任何构建失败都不会弄坏线上已有页面。
- **验收标准（Given / When / Then）**：
  - **Given** 仓库配置了 `.github/workflows/weekly-meddev-intel.yml`（含每周 `schedule` cron 与 `workflow_dispatch` 手动触发），**When** 定时触发或手动触发工作流，**Then** 自动执行采集、历史归档合并、静态站点生成与 `INV-01~05` 校验测试，全部通过后才执行 Pages 部署。
  - **Given** 模拟采集全失败或任一 `INV-01~05` 校验失败返回非零退出码，**When** GitHub Actions 运行至校验步骤，**Then** 工作流立即失败中止，跳过部署与提交步骤，线上已有静态站与历史归档完好无损。
- **边界与异常**：工作流不依赖任何付费数据库、常驻服务器或强制付费 API Key（`OPENFDA_API_KEY` 设为可选 Secret，缺省时自动按公开匿名配额限流运行）。

### Story 10：站内双钩子 CTA 与每周社媒拆解 Markdown 素材一键导出（`UN-10` / `DI-10`）
- **用户故事**：作为采用 Innolitics 钩子模式验证市场需求的作者，我希望站点页头与页脚自然植入“每周英文摘要订阅”和“自定义 Product Code 追踪/深度拆解询盘”双钩子 CTA，并且每周构建自动产出一份带真实官方编号与统计数据的英文社媒拆解 Markdown，以便我 10 分钟内发往 LinkedIn / Reddit / X 引流。
- **验收标准（Given / When / Then）**：
  - **Given** `sources.json` 中配置了 `cta_config`（包含 `newsletter_url` 与 `custom_inquiry_url`），**When** 构建生成 `site/index.html`，**Then** 页头与页脚渲染双钩子 CTA 按钮并指向配置链接（无硬编码私密凭据），点击后分别触发 `newsletter_cta_click` 与 `custom_inquiry_cta_click` 埋点事件。
  - **Given** 本期采集管线成功跑通，**When** 执行产物写出步骤，**Then** 自动生成 `site/data/weekly_social_teardown.md`，内容包含本期 7 码 510(k) 亮点、MAUDE Top 故障模式统计、Class I 召回红灯摘要、至少 3 个真实官方编号直链及公开站回流链接。
- **边界与异常**：若 `newsletter_url` 或 `custom_inquiry_url` 未配置（为空），前端自动降级为可见的联系占位提示（不渲染死链 `404`）。

---

## 4. 非功能需求与埋点清单

### 4.1 性能、安全、隐私与合规要求
- **性能要求**：纯静态 HTML + JSON + 原生 JS/CSS（零重型前端框架包），总首屏传输体积控制在 `≤ 250 KB`（Gzip 后），CDN 首屏可交互 `< 1s`；前端客户端过滤在 5,000 条历史归档内响应 `< 50ms`。
- **安全要求**：所有外部文本（设备名、厂家、摘要、RSS 标题）渲染入 DOM 时严格转义防 XSS；所有外部官方直链统一携带 `rel="noopener noreferrer"`；仓库代码与静态产物严禁硬编码 API Key 或个人隐私信息。
- **隐私要求**：无登录、无用户账号、不写入跨站追踪 Cookie、不采集任何 PII（个人身份信息），符合欧美 GDPR 最小化隐私友好实践。
- **强制英文合规免责声明（站点页脚 + 导出文档页脚固定展示）**：
  > **Disclaimer:** *This site is an independent medical device regulatory intelligence tracker and is **not** affiliated with, endorsed by, or an official publication of the U.S. Food and Drug Administration (FDA). All data is aggregated from public sources (openFDA, PubMed, ClinicalTrials.gov, and public RSS feeds) for informational purposes only and does **not** constitute regulatory, legal, quality, or medical advice. Always verify critical decisions directly against primary FDA records and official source documents.*

### 4.2 核心埋点事件清单（无登录隐私友好）
> 实现机制：前端统一封装轻量 `trackEvent(eventName, props)` 钩子；默认兼容 Cloudflare Web Analytics / Plausible 自定义事件（若未配置统计 ID 则静默降级，不阻塞交互、不报 Console Error）。

| 事件名称 | 触发时机 | 关键属性（非 PII） | 对应成功指标 |
| :--- | :--- | :--- | :--- |
| **`tab_switch`** | 用户点击切换 Primary Tab 与 Secondary Tab | `from_tab`, `to_tab` (`primary` \| `secondary`) | T 型双栏内容消费分布 |
| **`filter_apply`** | 用户更改 Product Code、信号类型、厂家、关键词或点击 MAUDE 聚类柱条 | `tab`, `product_codes_count`, `signal_type`, `has_keyword`, `result_count` | 30 秒核心任务完成率 |
| **`official_link_click`** | 用户点击任意条目的官方编号徽章或原文直链 | `official_id_type` (`510k` \| `maude` \| `recall` \| `nct` \| `pmid` \| `rss`), `product_code`, `tab` | 官方溯源信任度（`VAL-03`） |
| **`csv_export`** | 用户点击导出 `UTF-8-SIG` 审计 CSV | `export_scope` (`filtered` \| `all`), `row_count`, `tab` | 审计导出核心价值验证（`VAL-08`） |
| **`newsletter_cta_click`** | 用户点击页头或页脚的“订阅每周英文摘要”钩子 CTA | `placement` (`header` \| `footer`) | 14 天留邮/收藏指标（`≥ 30`） |
| **`custom_inquiry_cta_click`** | 用户点击页头或页脚的“自定义 Product Code / 深度拆解询盘”钩子 CTA | `placement` (`header` \| `footer`) | 14 天同行私信/询盘北极星指标（`≥ 3`） |

---

## Gate 3（PRD 部分）自检清单
- [x] 所有核心 Story（10 条，完整映射 `UN-01~10` / `DI-01~10`）均具备可测试的 Given/When/Then 验收标准
- [x] 4 类关键异常状态、空状态与免登录/合规免责边界已完整覆盖
- [x] 6 个隐私友好埋点事件已定义并与北极星指标、MVP 成功指标一一对应

> **签核说明**：PRD 部分自检已就绪，**待用户与 `04-design-and-tech-spec.md` 及 OpenSpec 提案一并完成 Gate 3 最终签核后，方可解锁 Stage 4 编码权限**（签核前严禁修改 `run.py`、`sources.json` 与 `outputs/`）。

