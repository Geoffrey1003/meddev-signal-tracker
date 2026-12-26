# Project 21 · MedDev Intel（医械行业情报独立旗舰管线）

全品类医疗器械情报一体化项目，合并原 `Project_03_Orthopedic_Innovation`、`Project_06_Orthopedic_Monetization`、`Project_10_Ortho_Tracker` 的核心能力（旧目录原样保留作为历史归档，不删除），实现**零外部依赖、一键采集 → 自动打分分级 → 飞书 CSV → 速递 Markdown → 独立可视化 HTML 看板 → 自动回写主 Dashboard**。

## 目录结构

```text
output/Project_21_MedDev_Intel/
├── README.md                    # 项目说明与运行指南
├── sources.json                 # 7 个免费公开信源 + 品类规则 + 评分规则配置
├── run.py                       # 一键全自动管线脚本（纯 Python 3 标准库，零依赖）
└── outputs/                     # 运行后自动生成（可反复覆盖刷新）
    ├── latest.json              # 标准化全量情报 JSON（含评分/分级/信源健康度）
    ├── meddev_feishu_latest.csv # UTF-8-SIG 飞书多维表格直接导入版
    ├── digest_latest.md         # 本期情报速递 Markdown（Top 信号 + 品类雷达 + 质量预警）
    └── index.html               # 独立可视化看板（双击浏览器打开，无需构建/后端）
```

## 快速运行

在工作区根目录 `/Users/geoffreyliu/Obsidian/claude-obsidian` 下执行：

```bash
# 1. 离线演练 / 验收模式（不发网络请求，使用历史样本+内置样例生成全部 4 份产出，不改写主看板）
python3 output/Project_21_MedDev_Intel/run.py --dry-run

# 2. 真实 7 源全自动采集 + 生成产出 + 回写主 Dashboard 与 evolution.json
python3 output/Project_21_MedDev_Intel/run.py

# 3. 自定义时间窗口（例如最近 30 天）且跳过主看板回写
python3 output/Project_21_MedDev_Intel/run.py --days 30 --no-sync
```

## 7 大免费公开信源（`sources.json`）

| 信源 ID | 名称 | 类型 | 默认窗口 / 自动回退 | 情报定位 |
|---|---|---|---|---|
| `pubmed` | PubMed 骨科/增材文献 | NCBI E-utilities | 14 天 | 颅颌面/PEEK/3D打印/手术机器人前沿论文 |
| `openfda_510k` | openFDA 510(k) 获批 | openFDA API | 14 天（回退 30/45 天） | 全品类 FDA 510(k) 清关与新品追踪 |
| `openfda_recall` | openFDA Recall 召回预警 | openFDA API | 30 天（回退 45/60 天） | 全球医械召回风险雷达 |
| `openfda_event` | openFDA MAUDE 不良事件 | openFDA API | 30 天（回退 45/60 天） | 售后不良事件质量信号 |
| `clinicaltrials_v2` | ClinicalTrials.gov API v2 | CT.gov API v2 | 30 天 | 提前 6–18 个月发现海外竞品临床立项 |
| `medtechdive` | MedTech Dive RSS | RSS | 14 天 | 全球医械投融资、监管、巨头并购资讯 |
| `orthospinenews` | Ortho Spine News RSS | RSS | 14 天 | 骨科与脊柱细分行业垂直资讯 |

## 历史归档对照

- `output/Project_03_Orthopedic_Innovation/`：早期骨科创新周报（历史归档）
- `output/Project_06_Orthopedic_Monetization/`：商业化规划、第 1–2 期速递、小报童上架手册与 14 天证伪实验包（历史归档）
- `output/Project_10_Ortho_Tracker/`：早期 Next.js + SQLite SaaS MVP（历史归档，交互看板能力已由本项目的零依赖 `outputs/index.html` 承接）
