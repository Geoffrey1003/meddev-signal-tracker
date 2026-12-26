# 04 - 设计规范与技术规格（Design & Tech Spec）

> **阶段 3 / 4 产物** · 上游真源：[02b-design-traceability-matrix.md](./02b-design-traceability-matrix.md)（`UN-01~10` / `DI-01~10` / `INV-01~05`）、[03-prd.md](./03-prd.md)、[00-dev-plan.md](./00-dev-plan.md) 与现有 `run.py`（764 行纯 Python 3 标准库基线）。  
> **架构拍板**：**英文海外主战 · T 型双栏纯静态公开站（`$0/月` 托管）**——基于 `run.py` 增量扩展 + 静态产物目录 `site/` + GitHub Actions（`.github/workflows/weekly-meddev-intel.yml`）自动周更至 GitHub Pages / Cloudflare Pages。

---

## 1. 信息架构与 UI/UX 规范

### 1.1 设计参考与视觉定位（2026-12-26 锁定为 Concept B+C 混血版）
- **参考标杆**：融合 **Quartr / Stripe Docs**（暖白编辑感、清晰层级、常驻阅读抽屉）与 **Koyfin / PitchBook Modern**（T 型双轨切换条、Top Active Applicants 排行、7 列高密度可排序数据表），经 Google Stitch 3 套概念稿对比后拍板锁定 **Concept B+C Hybrid（Surgical Editorial + Analyst Workbench）**。
- **核心原则**：零营销花哨动效、零登录拦截、零外部 CDN/字体依赖、数据与官方编号优先（Evidence-First），确保 RA/QA 与顾问在 3 秒内扫出核心信号并 1 键直达 FDA 原文。

### 1.2 核心页面结构与组件清单（单页纯静态三栏工作台：`site/index.html`）
1. **左窄导航栏（`236px`，`#F4F5F7`，Sticky）**：
   - 极简几何十字脊柱 Brand Mark + `MedDev Signal`。
   - 5 个主视图导航（带实时计数）：`Overview`、`510(k) Clearances`、`MAUDE Safety`、`Class I Watch`、`Clinical & PubMed`。
   - **`TRACKED FDA CODES`** 区：7 个核验 Class II 代码（`OLO`/`HAW`/`HRS`/`NKB`/`GWO`/`MAX`/`ODP`）及等宽计数胶囊，点击联动筛选。
   - 底部状态胶囊（`X/Y Sources Healthy`，无截断）+ 一键 **`Export Audit CSV`**（`UTF-8-SIG` BOM）。
2. **中间编辑简报与分析工作区（Fluid）**：
   - **Masthead**：`Weekly Regulatory Brief · {issue_label}` + 搜索框（`⌘K` 聚焦）+ **`Subscribe Free`** 主 CTA（`#0F5C6E`）。
   - **T 型双轨切换条（Lane Switcher）**：`All Lanes` | `Primary: 7 Ortho & Robotics` | `Secondary: Cross-MedTech & Class I`。
   - **无框线编辑式指标条（4 列）**：`Clearances (180d)` / `MAUDE Reports (90d)` / `Class I Recalls`（`#B42318` 红灯）/ `Total Archive`。
   - **Featured 510(k) Spotlight（3 张横向出版级卡片）**：点击联动右侧常驻阅读抽屉。
   - **3 列洞察图**：① `MAUDE Failure Modes (90d)`（按真实 `share_pct` 横向条形图，点击筛选）、② `Signals by Product Code`（7 柱竖向图，点击筛选）、③ **`Top Active Applicants`**（Top 5 申请人排行，点击筛选）。
   - **7 列高密度可排序信号表**：`Official ID`（可排序）、`Type`、`Code`、`Device / Signal`、`Applicant`（可排序）、`Date`（默认降序，可排序）、`Predicate / Mode`，配 `All / 510(k) / MAUDE / Class I` 快捷 Tab 与每页 25 行分页。
3. **右侧常驻阅读抽屉（`364px`，`#FFFFFF`）**：
   - 桌面 `>= 1220px` 默认打开并选中最新 510(k)；显示英文 `Source`（`openFDA 510(k)` 等）、法规号、Predicate/故障模式、摘要、**`Open Official FDA Record ↗`** 与 **`Request Custom Brief`**。
4. **Footer（合规免责 + 源健康度明细）**：
   - 可折叠 `Source Health & Run Telemetry` 8 列健康表（在桌面中心栏完整显示无裁切）+ 英文合规免责声明。

### 1.3 设计系统与响应式断点
| 维度 | 规范定义 |
| :--- | :--- |
| **色彩 Token** | 暖白画布 `#FAF9F6`；左窄栏 `#F4F5F7`；卡片与右抽屉纯白 `#FFFFFF`；细线边框 `#E6E8EC`；主文本 `#111827`；次级文本 `#4B5563` / `#6B7280`；主强调深青 `#0F5C6E`（淡雾 `#EAF4F6`）；Class I 红灯 `#B42318`（浅底 `#FEF3F2`）；MAUDE 琥珀 `#92400E`（浅底 `#FFFBEB`） |
| **字体系统** | 纯系统无衬线栈 + 等宽栈（零外部 Google Fonts CDN）；所有 ID、CFR、日期、计数强制 `font-variant-numeric: tabular-nums` |
| **间距与圆角** | 卡片圆角 `6px`、按钮/输入/徽章圆角 `4px`；轻柔阴影 `0 1px 2px rgba(17, 24, 39, 0.04)` |
| **暗黑模式** | MVP 锁定暖白浅色单主题（Concept B+C 混血版；Linear 暗色 Concept A 留存 Stitch 作为未来备选） |
| **响应式断点** | **桌面宽屏 `≥ 1220px`**：完整三栏常驻；**`961px–1219px`**：右抽屉转为平滑滑出遮罩层；**移动端 `≤ 960px`**：左栏折叠为菜单按钮抽屉，隐藏重复 Subscribe 按钮，2×2 指标条，零横向溢出（`390px` 实测 `scrollWidth === innerWidth`） |

---

## 2. 技术栈与系统架构

### 2.1 现有 `run.py` 增量扩展方案（纯 Python 3 标准库）
> 保持零外部 `pip` 依赖（仅使用 Python 3.11+ 标准库 `urllib`、`json`、`csv`、`xml.etree`、`pathlib`、`tempfile`、`shutil` 等），确保 GitHub Actions 冷启动 `< 5s` 且无第三方依赖漂移风险。

| 现有 `run.py` 函数 | 现状职责 | Stage 4 增量扩展方案 | 关联追溯 |
| :--- | :--- | :--- | :--- |
| `load_config()` | 读取 `sources.json` | 扩展加载 `product_codes`（7 码元数据）、`negative_keywords`、`maude_cluster_rules`、`cta_config` 与 `site_dir` | `DI-01`, `DI-10` |
| `tag_category()` | 简单正向关键词打标 | 升级为 **T 型路由 + 负向排除过滤器**（`route_and_filter_item`）：先检 7 码与骨科/导航白名单，再执行纯癌症/非器械负向词拦截，精准分配 `tab_lane` (`primary` / `secondary` / 丢弃) | `DI-02`, `INV-02` |
| `score_item()` | 基于源权重与关键词打分 | 叠加 Class I 召回最高优先级权重、7 码精准命中加权与 510(k)/MAUDE 信号分级 | `DI-06` |
| `collect_pubmed()` | 采集 PubMed 文献 | 保留 E-utilities 逻辑，强制提取 `PMID` 为 `official_id` 并强化负向科研噪音过滤 | `DI-01`, `DI-02`, `DI-03` |
| `collect_openfda()` | 通用单页 openFDA 拉取 | 升级支持 **7 码白名单查询、日期切片分页（突破 500 条）、429/5xx 指数退避重试、可选 `OPENFDA_API_KEY` 注入与单源耗时/错误捕获** | `DI-01`, `DI-04`, `DI-05`, `INV-05` |
| `map_510k()` | 基础 510(k) 映射 | 提取 `k_number`、`product_code`、`applicant`、`decision_date`、Predicate 线索（缺失降级 `"See FDA 510(k) Summary PDF"`）与 `accessdata.fda.gov` 直链 | `DI-03`, `DI-04`, `INV-01` |
| `map_recall()` | 基础 Recall 映射 | 提取 `res_event_number` / `recall_number`、`classification`（精准标红 `Class I`）、`reason_for_recall` 与官方直链，支持 Primary 7 码与 Secondary Class I 双路由 | `DI-03`, `DI-06`, `INV-01` |
| `map_event()` | 基础 MAUDE 映射 | 提取 `mdr_report_key`、匹配 `device.device_report_product_code`、清洗 `mdr_text` 并交由新增 `cluster_maude_events()` 规则归因聚类 | `DI-03`, `DI-05`, `INV-05` |
| `collect_clinicaltrials_v2()` | 采集 ClinicalTrials v2 | 强制绑定 `NCT` 编号为 `official_id`，应用负向排除词过滤非骨科/非器械肿瘤药临床试验 | `DI-02`, `DI-03` |
| `collect_rss()` | 采集 MedTech Dive / Ortho Spine News | 规范化条目 GUID/URL 哈希为非空 `official_id`，按 T 型规则分配至主栏或跨品类副栏 | `DI-02`, `DI-03` |
| `deduplicate_and_rank()` | 标题去重与排序 | 升级为 **严格 Schema 拦截（`INV-01`）+ 按 `official_id` 去重 + 主副双栏独立排序（Class I 置顶）** | `DI-03`, `DI-06`, `INV-01` |
| `write_digest_md()` | 输出中文 Markdown 简报 | 保留兼容或升级输出英文摘要，并新增 **`write_social_teardown_md()`** 产出每周 LinkedIn/Reddit/X 英文拆解素材 | `DI-10` |
| `write_index_html()` | 输出旧版中文单页 HTML | 重构输出 **英文极简临床情报风 T 型双栏公开站**（`site/index.html`），集成 5 维过滤、MAUDE 水平条形图、前端 `UTF-8-SIG` CSV 导出、双钩子 CTA 与 6 项埋点钩子 | `DI-07`, `DI-08`, `DI-10` |
| `main()` | 串联采集与写盘 | 接入 **`merge_history()`（幂等归档）**、**`write_audit_csv()`（替代旧 `write_feishu_csv`）**、**`RunHealthReport`** 与 **原子临时目录写盘保护（全源失败非零退出，绝不覆盖旧 `site/`）** | `DI-01`, `DI-08`, `DI-09`, `INV-03`, `INV-04`, `INV-05` |

### 2.2 纯静态产物目录结构（`site/`）
```text
site/
├── index.html                        # 英文 T 型双栏公开站（零构建依赖，免登录秒开）
└── data/
    ├── latest.json                   # 本期结构化快照（meta + kpis + maude_clusters + health + items）
    ├── history.json                  # 按 official_id 幂等增量合并的历史全量归档（只增不减）
    ├── ortho_fda_signals.csv         # 预生成全量 UTF-8-SIG（带 BOM）英文审计 CSV
    └── weekly_social_teardown.md     # 每周 LinkedIn / Reddit / X 英文社媒数据拆解 Markdown 素材
```

### 2.3 零成本自动化周更与托管架构（`$0/月`）
- **CI/CD 流水线**：`.github/workflows/weekly-meddev-intel.yml`
  - **触发条件**：每周定时 `cron: '0 6 * * 1'`（每周一 UTC 06:00）+ `workflow_dispatch` 手动触发。
  - **执行步骤**：
    1. `Checkout` 仓库（拉取现有 `site/data/history.json` 作为增量归档基线）。
    2. `Run Pipeline`：执行 `python3 run.py --output-dir site_staging`（写入暂存目录，不直接覆盖 `site/`；可选读取 `secrets.OPENFDA_API_KEY`）。
    3. `Verify Invariants`：运行 `INV-01~05` 产物校验脚本（断言 `official_id`/URL 100% 合法、历史记录数单调非减、CSV 首 3 字节为 `\xef\xbb\xbf`、无 `None`/`null` 泄漏、非全源失败）。
    4. `Atomic Promote & Deploy`：**仅当步骤 2 与步骤 3 全部返回退出码 `0` 时**，才将 `site_staging/` 原子替换至 `site/`，提交更新后的 `site/data/history.json` 并通过 `actions/deploy-pages`（或 Cloudflare Pages Git 联动）发布上线。
- **失败保护机制（`INV-05`）**：若采集全源失败或任一不变量校验失败，步骤 2/3 返回非零退出码，工作流立即终止，线上已有静态站与历史归档不受任何影响。

---

## 3. 数据模型与接口契约

### 3.1 核心数据模型

#### 1) `IntelRecord`（单条标准化情报记录）
| 字段名 | 类型 | 必填 / 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `official_id` | `string` | **必填**，非空，全局主键 | `K241234` / `MDR-12345678` / `Z-0123-2026` / `NCT06...` / `PMID:12345678` / `RSS:<sha1[:12]>`（违者拦截 `INV-01`） |
| `id_type` | `enum` | **必填** | `510k` \| `maude` \| `recall` \| `clinical_trial` \| `pubmed` \| `industry_rss` |
| `url` | `string` | **必填**，`^https?://` | 官方原文直链（违者拦截 `INV-01`） |
| `title` | `string` | **必填**，纯文本（去 HTML） | 英文标题 / 设备名称 |
| `source_id` | `string` | **必填** | 对应 `sources.json` 中的 7 个信源 ID |
| `tab_lane` | `enum` | **必填** | `primary`（80% 骨科/颅颌面/机器人主栏） \| `secondary`（20% 跨品类重磅 & Class I 红灯） |
| `product_codes` | `string[]` | 非空数组或 `[]` | 命中的 FDA Product Code（Primary 主栏优先标注 7 个核验码） |
| `applicant_or_sponsor` | `string` | 允许 `""` | 申请人 / 厂家 / 申办方 / 媒体名 |
| `event_date` | `string` | `YYYY-MM-DD` | 决策日期 / 报告日期 / 召回日期 / 发布日期 |
| `summary` | `string` | 允许 `""`（≤ 400 字符） | 清洗后的纯英文核心摘要 |
| `predicate_hint` | `string` | 510(k) 必填，其余 `""` | Predicate 线索；API 缺省时恒为 `"See FDA 510(k) Summary PDF"` |
| `recall_class` | `string` | Recall 必填，其余 `""` | `"Class I"` \| `"Class II"` \| `"Class III"` |
| `maude_cluster` | `string` | MAUDE 必填，其余 `""` | 6 大标准化故障模式 Key 之一 |
| `score` | `number` | `>= 0` | 排序权重分（Class I 召回自动置顶加权） |
| `first_seen_at` | `string` | ISO-8601 UTC | 首次写入 `history.json` 的时间戳（幂等合并时保留原值 `INV-03`） |
| `last_seen_at` | `string` | ISO-8601 UTC | 最近一次采集确认时间戳 |

#### 2) `ProductCodeMeta`（内置 7 个经 `accessdata.fda.gov` 核验的 Class II 编码）
| `code` | `official_name` | `cfr_number` | `device_class` | `domain_group` |
| :--- | :--- | :--- | :--- | :--- |
| **`GWO`** | Preformed Alterable Cranioplasty Plate | `21 CFR 882.5320` | `Class II` | Craniofacial / PEEK & Ti Implants |
| **`HRS`** | Bone Fixation Plate | `21 CFR 888.3030` | `Class II` | Orthopedic Trauma & Fixation |
| **`MAX`** | Intervertebral Fusion Device with Bone Graft, Lumbar | `21 CFR 888.3080` | `Class II` | Spine Interbody Fusion (Lumbar) |
| **`ODP`** | Intervertebral Fusion Device with Bone Graft, Cervical | `21 CFR 888.3080` | `Class II` | Spine Interbody Fusion (Cervical) |
| **`NKB`** | Thoracolumbosacral Pedicle Screw System | `21 CFR 888.3070` | `Class II` | Spine Pedicle Screw Systems |
| **`OLO`** | Orthopedic Stereotaxic Instrument | `21 CFR 882.4560` | `Class II` | Orthopedic Navigation & Robotics |
| **`HAW`** | Neurological Stereotaxic Instrument | `21 CFR 882.4560` | `Class II` | Cranial / Neuro Navigation & Robotics |

#### 3) `MaudeClusterSummary`（7 码 MAUDE 故障模式聚合模型）
| 字段名 | 类型 | 说明 |
| :--- | :--- | :--- |
| `window_days` | `integer` | 本期 MAUDE 聚合窗口（默认 `90` 天） |
| `total_deduped_reports` | `integer` | 按 `mdr_report_key` 去重后的总报告数 |
| `by_product_code` | `Record<string, int>` | 7 个 Product Code 各自的去重 MDR 计数 |
| `clusters` | `ClusterBucket[]` | 6 类故障模式桶：`{ cluster_key, label, count, share_pct, sample_mdr_keys[], sample_urls[] }` |

#### 4) `RunHealthReport`（源级健康度报告）
| 字段名 | 类型 | 说明 |
| :--- | :--- | :--- |
| `run_id` | `string` | 唯一运行 ID（如 `2026-12-21T06:00:00Z`） |
| `overall_status` | `enum` | `healthy`（7/7 成功） \| `degraded`（部分源失败但 ≥1 源成功） \| `failed`（全源失败，阻断发布） |
| `sources` | `SourceHealth[]` | 每源对象：`{ source_id, status, fetched_count, accepted_count, dropped_invalid_count, used_window_days, latency_ms, error_message }` |

### 3.2 openFDA API 查询契约与限流/降级策略

| 接口端点 | 查询参数契约（Query Pattern） | 分页 / 窗口策略 | 字段降级与官方直链拼接 |
| :--- | :--- | :--- | :--- |
| **510(k)** `GET https://api.fda.gov/device/510k.json` | `search=product_code:(GWO+HRS+MAX+ODP+NKB+OLO+HAW)+AND+decision_date:[YYYYMMDD+TO+YYYYMMDD]&limit=100` | 默认窗口 **180 天**（`fallbackDays=[365]`），按 `skip` 分页拉全 | 直链：`https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfpmn/pmn.cfm?ID={k_number}`；缺 Predicate 字段时恒降级为 `"See FDA 510(k) Summary PDF"` |
| **MAUDE** `GET https://api.fda.gov/device/event.json` | `search=device.device_report_product_code:(GWO+HRS+MAX+ODP+NKB+OLO+HAW)+AND+date_received:[YYYYMMDD+TO+YYYYMMDD]&limit=100` | 默认 90 天按 **15 天时间切片 + `skip` 分页**（突破网页单日 500 条限制并避开大偏移上限），按 `mdr_report_key` 去重 | 直链：`https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id={mdr_report_key}`；`mdr_text` 为空或 `<15` 字符归入 `Unspecified / Review Required` |
| **Recall** `GET https://api.fda.gov/device/recall.json` | **通道 A（主栏 7 码）**：`product_code:(GWO+HRS+MAX+ODP+NKB+OLO+HAW)+AND+event_date_initiated:[...]`；**通道 B（副栏红灯）**：`classification:"Class I"+AND+event_date_initiated:[...]` | 默认 60 天（`fallbackDays=[90]`），`limit=100` | 直链：`https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfres/res.cfm?id={res_event_number}`；无新增 Class I 时副栏输出空列表并触发明确空态文案 |

- **限流与容错协议**：
  - 优先读取可选环境变量 `OPENFDA_API_KEY`（有 Key 上限 240 req/min；无 Key 时强制请求间隔 `>= 1.6s`，严守 40 req/min 公共配额）。
  - 遇到 `HTTP 404`（openFDA 语义为 0 命中）不记错误，按 `fallbackDays` 自动扩窗重试；遇到 `HTTP 429` / `5xx` / 网络超时执行指数退避重试（最多 3 次：`2s -> 4s -> 8s`），仍失败则单源记 `status="error"` 并继续其余信源。

---

## 4. 实现拆分与风险控制

### 4.1 任务拆解顺序（严格对齐 `00-dev-plan.md` 与 OpenSpec）
1. **Stage 3 收尾（`T-05`）**：执行 `/openspec-propose` 冻结 `DI-01~10` 与本规格，用户签核 **Gate 3** 后解锁代码修改权限。
2. **数据底座与去噪（`T-06`, `T-07`）**：更新 `sources.json`（注入 7 码元数据、负向排除词表、MAUDE 聚类规则、CTA 配置）；升级 `run.py` 的 `tag_category`、`deduplicate_and_rank`、`RunHealthReport` 与原子写盘保护。
3. **T 型主副双栏引擎（`T-08`, `T-09`, `T-10`）**：扩展 `collect_openfda` 支持 7 码 180 天 510(k) + Predicate 降级、7 码 MAUDE 切片分页去重聚类、以及 Secondary Tab Class I 红灯置顶通道。
4. **幂等归档与审计导出（`T-11`）**：实现 `merge_history()`（`site/data/history.json`）与 `write_audit_csv()`（`site/data/ortho_fda_signals.csv`，`UTF-8-SIG` BOM）。
5. **英文纯静态公开站与增长闭环（`T-12`）**：重构 `write_index_html()` 输出 `site/index.html`（双视口、5 维过滤、MAUDE 条形图、前端 CSV 导出、双钩子 CTA、6 项埋点），并实现 `write_social_teardown_md()`。
6. **自动化周更流水线（`T-13`）**：编写 `.github/workflows/weekly-meddev-intel.yml` 与校验门禁脚本，实现失败阻断发布保护旧版。
7. **离线测试套件与验证（`T-14` → `T-15`）**：补齐离线 Fixture 单元测试、`INV-01~05` 属性/回归测试与 live 端到端抽检实证。

### 4.2 离线 Fixture 测试与 `INV-01~05` 属性/回归测试清单
> 所有单元测试在断网环境下通过本地 JSON/XML Fixture 驱动（`tests/fixtures/`），确保 CI 100% 可复现；历史误标样本纳入永久回归集只增不减。

| 测试项 / 不变量 | 断言内容与测试方法 | 失败判定 |
| :--- | :--- | :--- |
| **`INV-01` 官方溯源不变量** | 遍历 `latest.json`、`history.json` 与导出 CSV 全量行，断言 `all(r["official_id"].strip() and r["url"].startswith(("http://", "https://")) for r in records)`；注入 3 条缺 ID / 非法 URL 脏样本断言全部被拦截且 `dropped_invalid_count == 3` | 任意 1 条脏记录泄漏即阻断 |
| **`INV-02` 防退化去噪不变量** | 维护永久回归集 `tests/fixtures/denoising_regression.json`（含正样本：7 码 510(k)/MAUDE/Class I Recall；负样本：认知障碍光疗、乳腺癌 MOF、肾癌荧光探针、低危无关 Class III 召回），断言 Primary Tab 负样本误标数 `== 0`、Secondary Tab 低危误入数 `== 0` | 任意 1 条历史负样本复发即阻断 |
| **`INV-03` 幂等归档不变量** | 对同一批 Fixture 连续执行 2 次 `merge_history()`，断言 `len(history_after_run2) == len(history_after_run1)`、`len(set(r["official_id"])) == len(history)` 且既有记录 `first_seen_at` 不变；再合并一批新记录断言总数严格单调递增 | 出现重复主键或往期丢失即阻断 |
| **`INV-04` 导出编码与结构不变量** | 读取 `site/data/ortho_fda_signals.csv` 原始字节断言 `raw[:3] == b"\xef\xbb\xbf"`；通过 `csv.DictReader` 遍历所有行断言列数与表头完全一致，且任意单元格不含 `"None"` / `"null"` 字面量 | BOM 缺失、错列或字面量泄漏即阻断 |
| **`INV-05` 容错与旧版保护不变量** | Mock 单源超时/HTTP 500 断言健康度标记 `degraded` 且其余源正常产出；Mock 全源失败断言退出码 `!= 0` 且已有 `site/index.html` 与 `site/data/history.json` 的 SHA-256 哈希完全未变；Mock 缺 Predicate 与空 `mdr_text` 断言平滑降级为规定占位文案 | 旧版被覆盖或抛出未捕获异常即阻断 |

### 4.3 技术风险与降级方案
| 风险点 | 触发概率 | 降级与缓解措施 |
| :--- | :--- | :--- |
| **openFDA 匿名限流（HTTP 429）** | 中 | 内置 `>= 1.6s` 请求节流 + 3 次指数退避；支持在 GitHub Secrets 无缝注入免费申请的 `OPENFDA_API_KEY` 将配额提升至 240 req/min |
| **MAUDE 单窗口事件数超单页限制** | 高 | 按 15 天切片 + `skip` 分页采集并按 `mdr_report_key` 去重；若某切片仍超 API 偏移上限则自动二分拆分为 7 天切片 |
| **510(k) API 缺少 Predicate 详细字段** | 高 | 严格遵循 `INV-05`，明确降级展示 `"See FDA 510(k) Summary PDF"` 并提供 `accessdata.fda.gov` 直链，绝不编造 |
| **历史归档体积增长导致前端变慢** | 低（MVP 期） | `latest.json` 仅承载本期高频视图（秒开），`history.json` 按需懒加载供历史检索与全量 CSV 导出，5,000 条内前端内存过滤 `< 50ms` |

---

## Gate 3 / 4 自检清单
- [x] **Gate 3（设计规格）**：UI 规范、T 型双栏页面流转、7 码数据模型、openFDA 查询契约与 `INV-01~05` 机检策略均已冻结，无未决阻塞项（待用户最终签核 Gate 3 后解锁 Stage 4）
- [x] **Gate 4（开发实现）**：核心路径与 `INV-01~05` 离线单测全部编写并实跑通过（8/8 OK，`verify_invariants.py` → `INVARIANTS_OK`）；双视口浏览器截图与 live 7 源抽检纳入 Stage 5（`T-15`）
- [x] **Gate 4（文档同步）**：Stage 4 实现架构已拆分出独立纯标准库模块 `intel_core.py`、`site_renderer.py` 与门禁脚本 `scripts/verify_invariants.py`，已同步至 `00-dev-plan.md` 与 `WORKFLOW.md`

