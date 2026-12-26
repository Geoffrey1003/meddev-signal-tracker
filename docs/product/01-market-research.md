# 01 - 市场需求与痛点挖掘（Market Research）

> **阶段 1 产物** · 对齐 `product-lifecycle` Playbook 模板 | 状态：**Gate 1 ✅ 已通过（外部公开证据就绪；真人付费访谈转入 Stage 2/6 闭环）**  
> 完整调研底稿与工具执行台账见：[../01_market_demand_research.md](../01_market_demand_research.md)（本文件为 Gate 1 标准摘要视图，零新增编造）。  
> 实跑现状对照：[../../outputs/digest_latest.md](../../outputs/digest_latest.md)（2026-12-19 live 实跑 87 条：S 9 / A 36 / B 42）。

## 1. 背景与探索方向
- **产品形态**：待 Gate 2 二选一锁定（增强版零依赖静态套件 `HTML + CSV/飞书表` vs. 轻量在线 Web MVP）
- **目标赛道与关键词**：医疗器械行业情报 / 监管与竞品监测（FDA 510(k)、Predicate、MAUDE 不良事件、Recall、骨科/颅颌面、3D 打印、手术机器人）
- **触发背景 / 趋势信号**：
  - 项目已完成 v1 底座（7 个免费公开信源 + 零依赖 `run.py`），但存在“维生素型搬运 vs. 止痛药型刚需”的定位待收敛问题。
  - `app-pain-api` 实测证实美区 App Store 无高体量 B2B FDA 510(k)/MAUDE 专用移动 App（主力工作流在桌面浏览器 + Excel/CSV）。
  - 本机工具台账边界：`trendradar` MCP 缺 `WEB_SEARCH_API_KEY`、`last30days-skill` 受限于沙箱读取 `~/.config/last30days/.env`、`app-pain-api` 中国区（`country=cn`）新分析需付费套餐；以上限制已在 [WORKFLOW.md](./WORKFLOW.md) 登记。

## 2. 一手用户痛点证据（至少 3 条）
| 编号 | 目标人群与触发场景 | 原始痛点描述（附来源：App Store/Reddit/知乎等） | 现有替代方案及缺陷 | 痛点频率 / 付费意愿 |
|---|---|---|---|---|
| P1 | 海外 RA / 研发 / 注册顾问（立项与 510(k) 申报前） | 逐个打开 FDA Summary PDF（老文件常为扫描件需 OCR）追踪“竞品的竞品”Predicate 谱系极慢，换同义词结果全变，审评易被发 AI（Additional Information）质疑不够等同。社群甚至有人用 Apify 自建抓取器提取 true predicate vs reference devices 输出 CSV/JSON（来源：`r/MedicalDevices`、`r/RegulatoryAffairs`、知乎）。 | FDA 官网手动检索 + Excel 手工记录；极耗时、易漏看。 | 按项目高频 / **高付费潜力**（愿买省工时与防发补工具） |
| P2 | 海外 RA / QA / 研发（月度/季度 PMS 与 ISO 14971 风险管理） | FDA MAUDE 网页端单日报告导出上限约 500 条；搜宽泛 Product Code 会拉出数万行噪音，英文非结构化描述混杂医院/患者文本，难快速区分设计缺陷、制造不良或误操作（来源：`r/MedicalDevices`、知乎）。 | 直接下载 FDA 季度大文件，自写 Python/Excel 脚本硬洗；维护麻烦、非技术 RA 门槛高。 | 月度/季度刚需 / **高付费潜力** |
| P3 | 国内小微医械企、初创、独立顾问及个人研究者（采购/续费季） | 商业数据库价格高且模块化“套娃收费”：国内知乎吐槽“查个数据太贵了，用不起，年年续费肉疼”、“买了这个库，那个库还要单独加钱”；海外 `r/biotech` 称 Clarivate/Citeline/Evaluate 为 *"over-expensive"*（入门定制常超 `$50k+/yr`），`r/MedicalDevices` 称 Greenlight Guru 随人数涨价很痛。 | 国内用 NMPA+阳光采购+企查查免费拼装，或买静态 PDF 报告（易过时且被吐槽水分多）；海外用 Google Alerts + 免费源。 | 持续痛点 / **存在轻付费中间带机会** |
| P4 | 全体医学/医械检索与资讯用户（日常查数与阅读） | `app-pain-api` 真实差评实证：**Prime: PubMed Journals & Tools**（Android US，100 条/21 条负评）30% 抱怨检索过滤弱于官网（*"Not possible to filter search like online Pubmed"* / *"Too few field for search"*）、22% 抱怨无关内容轰炸（*"A flood of journal references that I did not subscribe to"*）、18% 反感强制登录（*"You HAVE to have an account!"*）、7% 数据丢失（*"Lost all my information!"*）；**PubMed Hub**（iOS US，16 条/13 条负评）46% 抱怨崩溃卡顿、13% 登录失败。 | 宁可回归免登录官网 + 一张精维护的 Excel（Reddit 原话：*"One tracker beats five"*）。 | 每日/每周 / **强体验红线**（免登录、精准去噪、可导出） |

## 3. 主要竞品差距分析（至少 3 个）
| 竞品名称 | 定位与定价（公开/二手综合） | 核心优势 | 高频差评 / 明显短板 | 可切入机会 |
|---|---|---|---|---|
| **众成数科 / 药智医械 / 摩熵医药（国内）** | 国内全产业链/招投标/注册 B 端库；二手综合估算约 `¥1万–4万+/年`（非官方报价单） | 众成医械垂直招投标/集采全；药智库多；摩熵 UI 现代 | 对个人和小团队太贵；药智被吐槽“套娃模块化收费”；众成检索界面偏传统 | 面向小团队/个人做骨科/细分赛道的**轻量高信噪比中文解读+可检索库**（或聚焦海外标杆追踪） |
| **动脉网 / 医械研究院（国内）** | 行业智库与深度研究报告；单份数千–数万元 | 品牌影响力大、宏观与投融资覆盖广 | 静态 PDF 出版即过时；公开数据拼凑、底层工程与临床穿透不足，“付费踩雷”感强 | 做**动态更新、可溯源到官方 ID（K-number/NCT/PMID）、可导出表格**的轻量情报 |
| **Clarivate Cortellis（海外）** | 全球 100+ 国法规/临床/定价企业级大库；定制年费常超 `$50k+/年`（二手综合） | 数据极全、多国合规与历史先例深厚 | 极贵，被小团队视为 *"over-expensive"*；界面偏传统、需大量手动点击 | 切 `$49–$199/月` 自助式、按 Product Code 聚焦的微 SaaS |
| **Basil Systems（海外）** | AI 挖掘 FDA 510(k)/De Novo/PMA 与不良事件；自定义企业年费 | 原始监管文档文本挖掘与安全信号强 | 面向中大型 B 端、无透明小额自助订阅价；G2/Capterra 公开评价少 | **免登录样板 + 透明低门槛自助订阅**（优先服务独立顾问与初创） |
| **Rimsys / RegDesk（海外）** | 轻量 RIM 与全球注册管理（G2 高频）；自定义企业年费 | 替代手工 Excel、UI 友好、RegDesk 支持响应快 | 部分审批工作流/决策树定制不够灵活；仍属企业级采购 | 聚焦更上游的**极简竞品情报 & 风险去噪导出**，不碰重型 eQMS/RIM |

## 4. 首选细分市场与切入假设
- **种子用户画像（Beachhead Segment，待 Gate 2 二选一锁定）**：
  - **候选 A（海外止痛微 SaaS）**：中小医械公司 RA/QA 负责人，或管理多客户的独立 FDA 注册顾问。
  - **候选 B（国内垂类轻付费）**：国内骨科、颅颌面、3D 打印或手术机器人企业的产品经理、研发主管或 BD 经理。
- **核心价值假设**：用户不为“资讯搬运（维生素）”买单，但愿意为**“省工时 + 去噪结构化 + 官方可溯源 + 一键导出 CSV/飞书表（止痛药）”**买单。
- **v1 实跑暴露的供需缺口（来自 `digest_latest.md`）**：
  1. 7 源全为海外英文源，无 NMPA/集采数据，直接卖国内 RA 刚需度打折；
  2. `openfda_510k` 本期 14 天窗口仅采到 **1 条**，且 `openfda_event`（30 条）未做故障聚类归因；
  3. 分类存在硬误标与纯科研噪音（Top 10 中 #5 *Light Therapy for Mild Cognitive Impairment* 误标为 `[骨科/颅颌面]`，#7/#9 为纯癌症基础科研论文）；
  4. 无中文翻译与“对竞品/注册/立项意味着什么”的一句话洞察。
- **待验证关键问题**（移交 Stage 2 `grilling` 质询）：我们当前**真实够得着**的种子人群是 A 还是 B？付费意愿能否跑通真实转化？

## Gate 1 自检清单
- [x] 已收集至少 3 条可追溯的一手痛点证据（共 4 组，含 Reddit/知乎及 `app-pain-api` 真实差评占比与原话）
- [x] 已完成至少 3 个主要竞品的短板对比（覆盖国内外 5 组主流替代方案与定价区间）
- [x] 已明确首选细分人群与切入场景（给出候选 A / B 两个明确切口及 v1 实跑缺口，待 Gate 2 锁定唯一主线）
