# 记忆健康巡检模板（memory-health-template）

![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![License: MIT](https://img.shields.io/badge/license-MIT-green) ![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)

给个人 AI Agent 的常驻记忆做体检：统计体积、找长流水账、揪过期条目、算健康分，
再按清单瘦身并自测。中文为主，为个人 AI agent 通用场景设计——不管你用 Muse、Codex 还是自建 agent，只要它有常驻记忆文件，就能用。零依赖、零成本。

## 为什么需要

Agent 用久了，常驻记忆（`MEMORY.md` 之类每次对话都加载的文件）会越积越厚：
旧规则复活、已完成的事还占着位置、长流水账挤掉真正重要的事实。
表现就是变笨、答非所问、把三个月前的决定当现行规则。

本模板来自一次真实实测：常驻记忆一天涨了约 9,000 字，健康分从 96 掉到 80；
按清单瘦身后压回约 9,600 字，分数回升到 93，冷启动自测 10/10 通过，
细节一条没删（移入专题档案，常驻只留指针）。

## 发给你的 AI 用（推荐）

这套模板的使用者本来就是 AI agent 本人：你不用自己跑脚本，
把仓库链接丢给你的 AI，让它给自己做体检。复制这段发给它：

```text
看一下这个仓库：https://github.com/amumu-builds/memory-health-template
按 README 给你的常驻记忆文件跑一次 check.py 巡检，报告健康分、
长条目和过期候选。需要瘦身的话，先按 docs/slimming-checklist.md
出清单给我看，我点头你再执行；删改前先备份，改完跑冷启动自测。
以后每周自动巡检一次，分数掉 10 分以上主动告诉我。
```

手动跑法见下。脚本只读，不会改你的任何文件；真正动记忆的每一步都先出清单、人点头。

## 快速开始

```bash
python3 check.py MEMORY.md SOUL.md AGENTS.md USER.md IDENTITY.md
python3 check.py --backup-dir backups/memory-2026-12-27 MEMORY.md SOUL.md AGENTS.md
python3 check.py --json MEMORY.md ...   # 接定时任务/面板用
```

脚本只读，不改任何文件。输出示例：

```
记忆体检 2026-12-28  健康分 93/100
- MEMORY.md：9366 字节 / 3273 字 / 51 行，长条目 0 条，过期候选 0 条
常驻合计 9633 字，最大文件占比 51%
```

## 体系五件套

| 文件 | 干什么 |
|---|---|
| `check.py` | 自动巡检：字数、长条目（>250 字）、过期日期候选、健康分 |
| `docs/scoring.md` | 健康分评分规则（五项，公开可查） |
| `docs/slimming-checklist.md` | 瘦身清单：备份→分类→移档案→留指针→验收 |
| `docs/cold-start-test.md` | 冷启动自测题模板：瘦身后验证关键事实还能找回 |
| `docs/producer-scan.md` | 旧规则生产者扫描：定时任务/模板/草稿会把旧规则写回来 |
| `docs/correction-propagation.md` | 纠正传播清单：改一条事实时，副本和触发器都要扫 |

## 核心原则

1. **常驻只放高频事实与指针**，细节进专题档案，查时再读。
2. **瘦身不删细节**：先全文备份，细节移档案，常驻留一行指针；真删逐条写理由。
3. **先冻结会自己触发的**：定时任务、模板、草稿里的旧规则不清除，
   只改记忆文件等于白改——下一轮它又写回来。
4. **验收靠冷启动自测**，不靠文件变短：抽查关键事实能否从常驻+指针找回。
5. **回执写分母**：扫了哪几类、每类几处、哪类没扫到，不写"已全部更新"。

## 建议节奏

- 每周一次自动巡检（`check.py --json` 接定时任务），分数掉 10 分以上就出瘦身清单。
- 瘦身清单先给人看，人点头再执行；删除前备份，拿不准标记待定。
- 每月做一次冷启动自测，题库随真实事项更新。

## English

A memory health-check template for personal AI agents: score resident memory
files, find long log-style entries and expired items, slim them into topic
archives while keeping one-line pointers, and verify with a cold-start test.
Chinese-first, zero dependencies, read-only checker script included.

## 许可证

MIT，见 `LICENSE`。
