# Proposal: v2-ortho-fda-public-hub

## Summary
将 `Project_21_MedDev_Intel` 从 v1 泛中文采集脚本增量升级为 **英文海外主战 · Innolitics 钩子模式 · T 型双栏纯静态公开站（`$0/月` 托管 + GitHub Actions 自动周更）**。

## Authoritative References
- [PRD](../../../docs/product/03-prd.md)
- [Design & Tech Spec](../../../docs/product/04-design-and-tech-spec.md)
- [Design Traceability Matrix (DTM)](../../../docs/product/02b-design-traceability-matrix.md)
- [Development Plan](../../../docs/product/00-dev-plan.md)

## In-Scope (`UN-01` ~ `UN-10` / `INV-01` ~ `INV-05`)
- **Primary Tab (80%)**：7 个经 `accessdata.fda.gov` 核验的 Class II FDA Product Code：`GWO` (882.5320)、`HRS` (888.3030)、`MAX` (888.3080)、`ODP` (888.3080)、`NKB` (888.3070)、`OLO` (882.4560)、`HAW` (882.4560)。
- **Secondary Tab (20%)**：跨品类重磅 FDA 获批与 Class I 高危召回红灯。
- **Core Capabilities**：`sources.json` v2 规则与负向排除词、严格 `INV-01` 官方 ID/URL 门禁、MAUDE 15 天切片分页去重与 6 类故障模式聚类、510(k) 180 天拉取与 Predicate 缺省降级、幂等增量历史归档（`site/data/history.json`）、`UTF-8-SIG` 审计 CSV（`site/data/ortho_fda_signals.csv`）、英文极简临床风静态站（`site/index.html`）、每周社媒拆解素材（`site/data/weekly_social_teardown.md`）、GitHub Actions 原子替换与旧版保护、离线单测与 `scripts/verify_invariants.py`。
- **Invariants (`INV-01` ~ `INV-05`)**：全部 MUST 在本地与 CI 验证通过，违者阻断上线。

## Non-Goals (Out of Scope)
- 中文 AI 翻译流水线、飞书多维表格专属适配、小报童/知识星球/支付中台、NMPA/集采爬虫、强制登录/账号体系、动态后端数据库、移动端 App。

## Preservation Boundary
- 原有 `outputs/` 历史样本与 `docs/01_market_demand_research.md` 保持只读不覆盖；v2 默认输出至 `site/`（可通过 `--output-dir` 覆盖）。
