# 05 - 发布检查清单（Release Checklist）

> **阶段 5 产物** · 项目：`Project_21_MedDev_Intel`（`Ortho & Robotics FDA Signal Tracker`）  
> **实证日期**：2026-12-26 | **数据快照**：`2026 W52 (2026-12-25)`（`mode=live`，`7/7` 源健康，共 **1,756 条**有效情报）

## 1. 发布信息
- **版本号 / Tag**：`v2.0.0`（**Concept B+C 混血版 UI 已锁定并正式公开上线**）
- **目标环境与平台**：GitHub Pages 公开纯静态站（`\$0/月` 托管）
- **公开仓库**：https://github.com/Geoffrey1003/meddev-signal-tracker
- **公开站点**：https://geoffrey1003.github.io/meddev-signal-tracker/ （根目录 `index.html` 跳转至 `./site/`；直连 https://geoffrey1003.github.io/meddev-signal-tracker/site/ ）
- **订阅 CTA (`newsletter_url`)**：https://meddevsignal.substack.com
- **定制询盘 CTA (`inquiry_url`)**：https://github.com/Geoffrey1003/meddev-signal-tracker/issues/new?template=custom-code-request.yml
- **产物规格**：`site/index.html` ≈ `1.51 MB`（零外部 CDN/字体/JS 依赖，零 `OEO`）
- **发布策略**：已推送 `main` 并上线 Pages，进入 14 天市场验证实验（`2026-12-26 → 2027-01-09`）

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
- [x] **GitHub 公开仓与 Pages 上线**：`https://github.com/Geoffrey1003/meddev-signal-tracker` 已推送（SSH 免凭证），`https://geoffrey1003.github.io/meddev-signal-tracker/site/` 实测 `HTTP/2 200`，根目录 `index.html` 已添加跳转到 `./site/`；注：若保持 branch-deploy 模式，可留意 `.github/workflows/weekly-meddev-intel.yml` 末尾 `deploy-pages` 步骤（或将 Settings → Pages → Source 切到 GitHub Actions）

## 3. 安全、隐私与生产配置
- [x] 零硬编码密钥、零用户登录墙、零数据库、零自建支付回调
- [x] `site_renderer.py` 对内嵌 JSON 执行 `</` -> `<\/` 转义，动态文本经 `escapeHtml()`，外链仅放行 `http(s)://`
- [x] 英文合规免责声明已置于页脚（Non-FDA official disclaimer, informational only）
- [x] **真实 CTA 已回填**：`sources.json` `cta_config` 与 `site/data/latest.json` 已写入 `newsletter_url=https://meddevsignal.substack.com`（`HTTP/2 200`）与 `inquiry_url=https://github.com/Geoffrey1003/meddev-signal-tracker/issues/new?template=custom-code-request.yml`（`HTTP/2 302`），并重渲染 `site/index.html`；可选在 GitHub Secrets 配置免费 `OPENFDA_API_KEY` 提升限流配额

## 4. 监控、埋点与回滚预案
- [x] 6 项无 Cookie 轻量埋点钩子已就绪（`tab_switch`、`filter_apply`、`official_link_click`、`csv_export`、`newsletter_cta_click`、`custom_inquiry_cta_click`）
- [x] 源级健康度报告与全源失败阻断保护已验证（`INV-05` 原子写盘，失败绝不覆盖线上旧版）
- [x] **回滚步骤**：GitHub Actions 仅在 `run.py` 与 `verify_invariants.py` 双 0 退出码时才替换 `site/` 并提交；若需人工回滚，在仓库执行 `git revert HEAD && git push` 或在 GitHub Pages 重新部署上一个成功 run

## Gate 5 签核
- **当前结论**：`[x] Public Launch GO（v2.0.0 已上线 GitHub Pages + Substack + Issue Form，进入 14 天验证期 2026-12-26 → 2027-01-09）`
- **已知 P2 调优项（全部已于 `2026-12-26` v2.1 完成）**：
  1. [x] `orthospinenews` RSS 路由：补充 `orthopedics` / `orthopaedics` / `joint replacement` / `robotic-assisted` / `robot-assisted`，live 实测 **`0/10 → 4/10`** 命中；
  2. [x] 软组织机器人试验过滤：`negative_keywords` 增补软组织术语并守卫 Class I 召回永不被过滤，精准剔除 `NCT07959783`（腹股沟疝）与 `NCT08005595`（胎儿镜），全部 57 条 Class I 完好；
  3. [x] MAUDE `unspecified_review` 压降：扩充真实故障词（`separation` / `disassociat` / `unthread` / `loose` / `overcut` / `malposition` 等），`unspecified_review` 从 **`862 (55.0%) → 799 (51.0%)`**（`loosening_migration` `60→103`、`software_navigation` `320→331`、`mechanical_material` `272→283`）；剩余多为官方无 `mdr_text` 的 `"Event: Malfunction | Manufacturer: ..."` 或 21 CFR 803 套话，保持诚实归类；
  4. [x] 上游 FDA `¿`/`\ufffd` 乱码清洗：新增 `intel_core.sanitize_encoding_text()` 入库清洗，`latest.json` 中异常字符从 **`343 → 0`**（如 `doesn¿t` → `doesn't`、`ELEVATE¿` → `ELEVATE`）。
