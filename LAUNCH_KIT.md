# Launch Kit — Ortho & Robotics FDA Signal Tracker (`T-16`)

所有本地代码、测试、静态站点（**Concept B+C 混血版 `v2.0.0-rc2`**）、GitHub Actions 周更工作流与 Issue 询盘表单模板均已就绪。  
只需完成下面 **3 步（约 5 分钟，全部 `\$0/月`）** 即可正式公开上线并开始 14 天验证实验。

---

## 第 1 步：创建公开 GitHub 仓库并开启 Pages（约 2 分钟）

1. 打开 https://github.com/new
   - Repository name：`meddev-signal-tracker`（或任意英文名）
   - Visibility：**Public**（GitHub Pages 免费托管）
   - **不要** 勾选 Add a README / .gitignore / License
   - 点击 **Create repository**
2. 在本机终端执行（把 `<YOUR_GITHUB_USER>` 换成你的 GitHub 用户名）：
   ```bash
   cd /Users/geoffreyliu/Obsidian/claude-obsidian/output/Project_21_MedDev_Intel
   git remote add origin https://github.com/<YOUR_GITHUB_USER>/meddev-signal-tracker.git
   git push -u origin main
   ```
3. 打开仓库 **Settings → Pages**：
   - Build and deployment → Source 选择 **GitHub Actions**
4. 打开仓库 **Actions → Weekly MedDev Intel Pipeline → Run workflow**：
   - 跑通后你的公开站点地址即：`https://<YOUR_GITHUB_USER>.github.io/meddev-signal-tracker/`
   - （可选）在 **Settings → Secrets and variables → Actions** 添加免费的 `OPENFDA_API_KEY`（https://open.fda.gov/apis/authentication/ ）提升限流配额。

> **定制询盘 `inquiry_url` 零成本现成方案（不用注册任何额外 SaaS）：**  
> 本仓库已内置 `.github/ISSUE_TEMPLATE/custom-code-request.yml`，上线后你的真实定制询盘链接直接就是：
> ```text
> https://github.com/<YOUR_GITHUB_USER>/meddev-signal-tracker/issues/new?template=custom-code-request.yml
> ```

---

## 第 2 步：注册免费邮件订阅 `newsletter_url`（约 2 分钟，`\$0/月`）

推荐 **Substack**（https://substack.com/ ）或 **Beehiiv**（https://www.beehiiv.com/ ）免费版，直接复制以下英文文案：

- **Publication Name**：`Ortho & Robotics FDA Signal`
- **Subdomain**：`meddevsignal`（或 `orthofdasignal`）
- **One-liner / Tagline**：
  > Weekly zero-fluff digest of FDA 510(k) clearances, MAUDE failure modes & Class I recalls across 7 verified ortho, spine & surgical robotics codes.
- **About**：
  > Built for RA/QA engineers, clinical teams, and MedTech operators. Every entry links directly to official FDA, ClinicalTrials.gov, and PubMed records — zero login wall, CSV export ready. Not legal or regulatory advice.

注册完成后，把主页订阅链接（如 `https://meddevsignal.substack.com/`）发回给我，或直接填进 `sources.json` 的 `cta_config.newsletter_url` 并重新渲染：

```bash
python3 - <<'PY'
import json, site_renderer
from pathlib import Path
cfg = json.loads(Path("sources.json").read_text(encoding="utf-8"))
cfg["cta_config"]["newsletter_url"] = "https://YOUR_SUBSTACK_OR_BEEHIIV_URL"
cfg["cta_config"]["inquiry_url"] = "https://github.com/<YOUR_GITHUB_USER>/meddev-signal-tracker/issues/new?template=custom-code-request.yml"
Path("sources.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

latest = json.loads(Path("site/data/latest.json").read_text(encoding="utf-8"))
latest["cta_config"] = cfg["cta_config"]
Path("site/data/latest.json").write_text(json.dumps(latest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
Path("site/index.html").write_text(site_renderer.render_html(latest), encoding="utf-8")
print("Updated CTA URLs and re-rendered site/index.html")
PY
git add sources.json site/data/latest.json site/index.html && git commit -m "chore: wire public newsletter & inquiry CTAs" && git push
```

> 若想用独立表单替代 GitHub Issue 收询盘，也可在 https://tally.so/ 免费创建 1 分钟表单（字段直接抄 `.github/ISSUE_TEMPLATE/custom-code-request.yml` 即可）。

---

## 第 3 步：发布首周社媒验证帖（14 天目标：`≥30` 订阅/收藏 + `≥3` 私信询盘）

直接使用已生成的真实数据拆解稿：`site/data/weekly_social_teardown.md`（内含真实 `K253420` SeaSpine、`K254130` C.A. Medical、`K253011` Medtronic、`K262061` Stryker、`Z-0122-2027` Ventec Class I）。  
首发渠道建议：
1. **LinkedIn**：配 1 张 `site/index.html` 的 `1440×900` 暖白高清截图 + `weekly_social_teardown.md` 拆解正文，评论区置顶公开站链接。
2. **Reddit**（`r/MedicalDevices`、`r/RegulatoryAffairs`）：发纯数据洞察帖（别发硬广），末尾自然放公开站链接与 "Happy to add another product code if useful"。
3. **X / Twitter**：发 3–4 条精简 thread（KPI 图 + Top 3 510(k) + MAUDE 20.4% 导航软件漂移数据 + 公开站链接）。

记得在 `docs/product/06-launch-experiments.md` 回收每周真实点击/订阅/私信数字。
