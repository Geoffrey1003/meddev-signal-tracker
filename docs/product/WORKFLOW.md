# Project 21 · MedDev Intel — 产品开发全生命周期 6 阶段工作流

> 规范来源：对齐官方最新 **PLAYBOOK**（2026-12-19 21:27 版，含「AI 协作 5 条提效指令」）、本机工具包 `/Users/geoffreyliu/.gemini/antigravity/scratch/product-lifecycle-toolkit` 与全局技能 `product-lifecycle`。  
> 规范框架：已在项目根目录初始化 **`OpenSpec`**（`openspec/config.yaml`，`schema: spec-driven`，`language: zh-CN`），适合已有 v1 底座的存量项目持续迭代。  
> 跨阶段总览：**开发总计划** [00-dev-plan.md](./00-dev-plan.md)（M0–M5 与 `T-01~22`）｜**双向追溯矩阵（DTM）** [02b-design-traceability-matrix.md](./02b-design-traceability-matrix.md)（`MR→UN→DI→DO→DV→VAL`）。  
> 更新日期：2026-12-19 | 适用项目：`output/Project_21_MedDev_Intel/`

---

## 一、现状定位与执行铁律

`Project_21_MedDev_Intel` 已有可运行的 v1 底座（`run.py` + `sources.json` + 4 份产出），属于**存量增量迭代项目**：
1. **先判阶段再动手**：每轮先核对 `docs/product/01-*.md` ~ `06-*.md` 状态与 Gate；**未通过 Gate 不跳步写代码**。
2. **保留底稿与单一真源**：原 `docs/01_market_demand_research.md` 保留为完整调研底稿，`docs/product/01-market-research.md` 为对齐模板的 Gate 1 标准摘要视图。
3. **不乱动未授权代码**：过 Gate 3 之前，不修改 `run.py`、`sources.json` 与 `outputs/`。
4. **证据优先**：严禁编造访谈记录、问卷分、转化率或定价报价；所有判断标明 `direct_evidence` / `inferred` / `candidate`。
5. **AI 协作 5 条提效指令**（贯穿全阶段）：**往大了提 → 缺词先学 → 动手先复述 → 一次一问 → 交活要实证**（详见第六节）。

---

## 二、6 阶段产物与门禁总览（Playbook 标准）

| 阶段 | 状态 | 标准产物 | 优先调用能力 / 工具 | 门禁（Gate） |
| :--- | :--- | :--- | :--- | :--- |
| **阶段 1：市场需求与痛点挖掘** | ✅ **Gate 1 通过**<br>（外部证据就绪；真人访谈转入 Stage 2/6） | [01-market-research.md](./01-market-research.md)<br>底稿：[../01_market_demand_research.md](../01_market_demand_research.md) | `app-pain-api`、`trendradar`、`pm-market-research`、`Product-Manager-Skills`、`product-demand-research` | ≥3 条一手痛点证据 + ≥3 个竞品短板对比 + 首选切入假设 |
| **阶段 2：问题定义与需求过滤** | ✅ Gate 2 通过 | [02-jtbd-and-scope.md](./02-jtbd-and-scope.md)<br>[02b-design-traceability-matrix.md](./02b-design-traceability-matrix.md)<br>[00-dev-plan.md](./00-dev-plan.md) | `jtbd-*`、`dbs`、`grilling`、`pm-product-discovery`、`BMAD-METHOD` | 一句话 JTBD + 反方质询与 Top 3 高风险假设 + MVP In-Scope 与 Non-Goals 签字 + DTM `UN` 基线就绪 |
| **阶段 3：产品设计与规格输入** | ✅ **Gate 3 通过**<br>（PRD/技术规格/OpenSpec 就绪） | [03-prd.md](./03-prd.md)<br>[04-design-and-tech-spec.md](./04-design-and-tech-spec.md)<br>同步冻结 [02b-design-traceability-matrix.md](./02b-design-traceability-matrix.md) `DI` | `mobbin_mobbin`、`design-md`、`site-md`、`pm-execution`、`OpenSpec`（`/openspec-explore` → `/openspec-propose`） | Given/When/Then 验收标准与异常/空状态 + 架构/数据模型/API 无阻塞项 + 埋点清单 |
| **阶段 4：原型与开发实现** | ✅ **Gate 4 通过**<br>（离线 8/8 单测与 `INV-01~05` 全绿） | v2 代码（`sources.json`/`intel_core.py`/`site_renderer.py`/`run.py`）+ `scripts/verify_invariants.py` + `.github/workflows/weekly-meddev-intel.yml` + `tests/` | `stitch`、`stitch-loop`、`gemini-frontend-design`、`shadcn-ui`、`start-feature`、`tdd`、`OpenSpec`（`/openspec-apply-change`） | Happy Path 与关键异常端到端跑通 + 单测/构建/Lint 全绿 + 与 PRD 一致 |
| **阶段 5：测试、审查与上线** | 🟡 **雏形 GO**<br>（live 1,756 条 + 双视口 QA 通过，待 GitHub 上线） | [05-release-checklist.md](./05-release-checklist.md) + 关闭 DTM `DV` 验证项 | `webapp-testing`、`release-check`、`bmad-code-review`、`OpenSpec`（`/openspec-verify-change` → `/openspec-archive-change`） | E2E 回归无 P0/P1 + 代码审查与安全/配置核对 + 监控/埋点/回滚方案就绪 |
| **阶段 6：市场验证与增长运营** | 🟡 模板就绪（可复用 `Project_06` 访谈脚本） | [06-launch-experiments.md](./06-launch-experiments.md) + 回填 DTM `VAL` 与 `MR` | `pm-go-to-market`、`pm-marketing-growth`、`content-repurposing`、`creator-profile-teardown`、`twitter-algorithm-optimizer` | 北极星与漏斗基线 + ≥2 个带假设与成功阈值的实验 + 新痛点回写至阶段 1 |

### 各阶段更新 DTM（`02b-design-traceability-matrix.md`）与开发计划规则
- **阶段 1 → 阶段 2**：把一手痛点与实跑缺口编码为 `MR-xx`，派生无方案绑定的 `UN-xx`，并在 [00-dev-plan.md](./00-dev-plan.md) 中把每个任务绑定对应追溯 ID。
- **阶段 3（过 Gate 3 前）**：将 `UN-xx` 细化并冻结为可量化测试的 `DI-xx`（与 `03-prd.md` / `04-design-and-tech-spec.md` 一一对应），完成正向/反向追溯审计，确保无镀金需求。
- **阶段 4（开发与单测）**：每完成一项实现，将实际代码/配置文件路径回填至 `DO-xx`，并将对应离线单测/契约测试回填至 `DV-xx`，同步推进 `00-dev-plan.md` 任务状态。
- **阶段 5（测试与上线）**：所有 P0 级 `DV-xx` 必须全绿且人工抽检达标，方可签核 Gate 5；若发现设计输入变更，必须先回改 `DI-xx` 再补验。
- **阶段 6（市场验证）**：以真实用户访谈与付费/候补实验结果回填 `VAL-xx`（严禁以 `DV` 替代 `VAL`），并将新发现的痛点回写为新的 `MR-xx` 进入下一轮迭代。

---

## 三、快车道（小改动 / Bug 修复）

单点 Bug 或微调（例如修一条关键词误标、调整某个 CSS 样式）**不走全 6 阶段**，走 `OpenSpec` 快车道：
1. `/openspec-propose`：写清改动边界与验收标准；
2. `/openspec-apply-change`：先复现再做最小修复并跑对应测试；
3. `/openspec-verify-change`：验收通过后，更新 [05-release-checklist.md](./05-release-checklist.md) 的变更记录。

---

## 四、GemLatch 省 Token 协作规范

- **适合委派 Gemini Web 的任务**：只读代码侦察、撰写长版 PRD/技术规格、多文件实现与单测编写。
- **推荐直接调用二进制（规避 macOS bash 3.2 下 `dispatch-delegate.sh` 空数组 `ACCEPTANCE[@]` 报错）**：
  ```bash
  /Users/geoffreyliu/Downloads/gemlatch-v0.5.2-macos-aarch64/gemlatch delegate \
    --task-file "$task_file" --new-chat --mention 'gemlatch' \
    --template build --web-model 'Neon' --workspace "$PWD" --format json
  ```
- **保留在本地 Antigravity 的任务**：执行 `openspec` / `specify`、跑本地测试与构建、检查 `changed_files` 及逐条核对 Gate。

---

## 五、本机调研工具实测避坑备忘（2026-12-19 验证）

| 工具 | 实测状态与边界 | 处理方式 |
| :--- | :--- | :--- |
| **`last30days-skill`** | 在受限沙箱读取 `~/.config/last30days/.env` 报 `PermissionError` | 需直连 Reddit/X 近 30 天社区数据时，在非受限环境执行；否则明确标注未采集 |
| **`trendradar` MCP** | `live_web_search` 报 `API_KEY_MISSING`（未配置搜索引擎密钥） | 补配 `WEB_SEARCH_API_KEY` 前，使用宿主机 `search_web` 补位 |
| **`app-pain-api` MCP** | 美区（`country=us`）免费可用；中国区（`country=cn`）新分析需 Starter（`$9/mo`） | 国内竞品差评优先用 `search_web`；美区可直接跑差评聚类 |
| **`mobbin_mobbin` / `stitch`** | 尚未在 `Project_21` 调用 | 留到 **阶段 3** 过 Gate 2 后再调用，避免方向未定时做界面空转 |

---

## 六、AI 协作 5 条提效指令与本项目阶段绑定

> 对齐新版 `PLAYBOOK.md` 第六节。**一句话口诀：往大了提 → 缺词先学 → 动手先复述 → 一次一问 → 交活要实证。**

| 提效指令 | 在 `Project_21_MedDev_Intel` 中的硬性执行规则 | 绑定阶段 / 触发时机 |
| :--- | :--- | :--- |
| **1. 动手先复述** | 每次开启新阶段或派发 GemLatch 任务前，先用 3–5 句复述真实目标、本次改动边界与 Non-Goals，经用户确认对齐后再动文件，防跑偏省 Token。 | **全阶段 & GemLatch 派发前** |
| **2. 一次一问** | 绝不一次抛出一长串问题清单；配合 `grilling` 每轮只问 1 个最关键决策并附推荐答案，直到隐性前提全部挖出（Gate 2 已通过 `/grill-me` 8 轮闭环）。 | **阶段 1 / 2（Gate 2 `grilling`）** |
| **3. 缺词先学 10 个词** | 进入陌生子领域（如 B2B 看板视觉规范、FDA 510(k)/MAUDE 法规术语、微 SaaS 定价与增长漏斗）前，先输出 10 个内行术语 + 一句话解释供用户挑选校准后再下需求。 | **阶段 1 / 3 / 6 跨界触发** |
| **4. 要求得往大了提** | 打破“给 `run.py` 临时打补丁”思维：将每一次修过的分类误标/边界 Bug 固化为永久属性/回归测试，并围绕 DTM 中的 5 条系统硬不变量（`INV-01`~`INV-05`）做架构级设计。 | **阶段 3 / 4 架构与测试设计** |
| **5. 交活要实证** | 过 Gate 禁止口头勾选：**Stage 1** 附原始出处与工具返回；**Stage 4 / 5（`DV`）** 附实际命令输出、测试日志、桌面+窄视口截图路径与人工抽检样本；**Stage 6（`VAL`）** 附真实访谈原话/留资或付费记录（严禁拿 `DV` 冒充 `VAL`）。 | **阶段 1 / 4 / 5 / 6（过 Gate 前必检）** |
