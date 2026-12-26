# 05 - 发布检查清单（Release Checklist）

> **阶段 5 产物** · 项目：`Project_21_MedDev_Intel`（`Ortho & Robotics FDA Signal Tracker`）  
> **实证日期**：2026-12-26 | **数据快照**：`2026 W52 (2026-12-25)`（`mode=live`，`7/7` 源健康，共 **1,756 条**有效情报）

## 1. 发布信息
- **版本号 / Tag**：`v2.0.0-rc2`（**Concept B+C 混血版 UI 已锁定**，可本地预览与对外演示）
- **目标环境与平台**：Web 纯静态公开站（桌面 `≥1220px` 三栏常驻 + 移动端 `390px` 抽屉适配），`$0/月` 托管（GitHub Pages / Cloudflare Pages）
- **产物规格**：`site/index.html` ≈ `1.51 MB`（零外部 CDN/字体/JS 依赖，零 `OEO`）
- **发布策略**：本地 live 雏形 + B+C UI 验收已通过 → 待初始化 Git 仓库、配置双钩子 CTA URL 并推送至 GitHub Pages
- **当前预览地址**：`http://127.0.0.1:8765/`（或直接双击打开 `site/index.html`）

## 2. 质量与测试门禁（均附实证）
- [x] **单元测试与构建检查全绿**：`python3 -m unittest discover -s tests -v` → **`Ran 8 tests in 0.272s — OK`**
- [x] **5 条系统硬不变量全过**：`python3 scripts/verify_invariants.py --site-dir site` → **`INVARIANTS_OK`**（1,756 latest / 1,756 history 全量 `official_id`+`http(s) url` 合法；0 条负样本泄漏；CSV 首 3 字节 `\xef\xbb\xbf` 且 1,756 行零 `None`/`null`；零 `OEO` 残留）
- [x] **真实 7 源 live 采集全通**（`2m37s`）：
  - `pubmed`: `fetched=35`, `accepted=20`（14d）
  - `openfda_510k`: `fetched=89`, `accepted=89`（180d，全部 7 个核验码均命中）
  - `openfda_event`: `fetched=1567`, `accepted=1567`（90d 切片去重：`OLO`:474, `HAW`:247, `HRS`:236, `NKB`:235, `GWO`:217, `MAX`:153, `ODP`:5）
  - `openfda_recall`: `fetched=64`, `accepted=64`（60d，含 57 条 Class I）
  - `clinicaltrials_v2`: `fetched=25`, `accepted=13`（30d）
  - `medtechdive`: `fetched=10`, `accepted=3`（14d）
  - `orthospinenews`: `fetched=10`, `accepted=0`（14d，见已知 P2 调优项）
- [x] **浏览器 E2E 桌面（`1280x800`）与窄视口（`390x844`）回归通过**：
  - 0 控制台报错、0 失败请求、零横向溢出（桌面 `1280px` / 手机 `390px`）
  - KPI 4 卡显示准确：`89` / `1567` / `57` / `1756`；手机端 2x2 规整排列
  - 交互验证通过：`OLO` Chip（1,696 → 493）、MAUDE 故障条形图联动（493 → 95）、乱码搜索空态 + `Reset Filters`（0 → 1,696）、Class I 红灯副栏（60 条）
  - 缺陷修复并复验：修复页脚 `RunHealthReport` 表格字段名不匹配（`run.py` 与 `site_renderer.py` 双向对齐后，浏览器复核 7 行全部准确渲染）
- [x] **Concept B+C 混血版 UI 升级与桌面（`1440×900`）/ 移动（`390×844`）复验通过（2026-12-26）**：
  - 0 控制台报错、0 失败请求、移动端 `390 <= 390` 零横向溢出、移动端仅保留顶部 1 个 `Subscribe` 按钮
  - T 型双轨切换联动（`All 1,756` / `Primary 1,696` / `Secondary 60`）、`Top Active Applicants` 点击筛选（`271` 条）、7 列排序（`Applicant ▴` 重排）、右抽屉纯英文 `Source`（`openFDA 510(k)`）、`Source Health` 8 列在中心栏完整显示无裁切
- [x] **代码审查修复项**：修复 `.github/workflows/weekly-meddev-intel.yml` 缺失 `contents: write` 与 `site/data/history.json` 自动回写提交步骤
- [ ] **GitHub 远端首次实跑验证**：项目目录尚未 `git init` / 关联远端 GitHub 仓库（本机未装 `gh` CLI），需用户在 GitHub 建仓推送后开启 Pages 并手动触发 `workflow_dispatch`

## 3. 安全、隐私与生产配置
- [x] 零硬编码密钥、零用户登录墙、零数据库、零自建支付回调
- [x] `site_renderer.py` 对内嵌 JSON 执行 `</` -> `<\/` 转义，动态文本经 `escapeHtml()`，外链仅放行 `http(s)://`
- [x] 英文合规免责声明已置于页脚（Non-FDA official disclaimer, informational only）
- [ ] **待用户配置**：在 `sources.json` `cta_config` 填入真实 `newsletter_url`（Substack/Beehiiv）与 `inquiry_url`（LinkedIn/Tally/Email）；可选在 GitHub Secrets 配置免费 `OPENFDA_API_KEY` 提升限流配额

## 4. 监控、埋点与回滚预案
- [x] 6 项无 Cookie 轻量埋点钩子已就绪（`tab_switch`、`filter_apply`、`official_link_click`、`csv_export`、`newsletter_cta_click`、`custom_inquiry_cta_click`）
- [x] 源级健康度报告与全源失败阻断保护已验证（`INV-05` 原子写盘，失败绝不覆盖线上旧版）
- [x] **回滚步骤**：GitHub Actions 仅在 `run.py` 与 `verify_invariants.py` 双 0 退出码时才替换 `site/` 并提交；若需人工回滚，在仓库执行 `git revert HEAD && git push` 或在 GitHub Pages 重新部署上一个成功 run

## Gate 5 签核
- **当前结论**：`[x] GO（本地 live 雏形就绪，可直接演示与发样板）` / `[ ] Public Launch GO（待 GitHub 建仓部署 + 填入 CTA 真实链接）`
- **已知 P2 调优项（不阻断雏形发布）**：
  1. `orthospinenews` 本期 `fetched=10 / accepted=0`：可在 v2.1 微调 RSS 路由规则；
  2. `primary` 非 FDA 文献中有 2 条软组织机器人试验（`Inguinal Hernia Repair`、`Fetoscopic Repair`）命中宽泛 `"robot"` 关键词：可收紧为骨科/脊柱/颅颌面限定词；
  3. MAUDE `unspecified_review` 占 `55.0%`（862 条），主要因厂家模板化套话（如 `Medtronic submits this report...`）或短摘要：可在 v2.1 补充临床故障词并截取有效事件句；
  4. 上游 FDA MAUDE 原文自带少量 `¿` 编码替代字符（如 `StealthStation¿ S8`、`doesn¿t`），可在清洗阶段做常见符号规范化。
