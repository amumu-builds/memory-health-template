#!/usr/bin/env python3
"""记忆健康巡检：统计常驻文件体积、长条目与过期日期，给出透明评分。

只读检查，不修改任何文件。用法：
    python3 check.py MEMORY.md SOUL.md AGENTS.md USER.md IDENTITY.md
    python3 check.py --backup-dir backups/memory-2026-12-27 MEMORY.md ...
    python3 check.py --json MEMORY.md ...   # 机器可读输出，方便定时任务接
"""
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

DATE_RE = re.compile(r"\b(20\d{2})-(\d{2})-(\d{2})\b")
# 出现这些词且日期已过，大概率是真过期；没有则只是历史记录，不误报
DEADLINE_HINTS = ("截止", "到期", "过期", "之前", "前完成", "deadline", "expires")


def count_chars(text: str) -> int:
    """字数口径：去掉空白后的字符数（中英文统一，便于跨文件比较）。"""
    return len(re.sub(r"\s+", "", text))


def inspect_file(path: Path, long_threshold: int, today: date) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    long_entries = []
    expired = []
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        n = count_chars(stripped)
        if n > long_threshold:
            long_entries.append({"line": i, "chars": n, "preview": stripped[:60]})
        for m in DATE_RE.finditer(line):
            try:
                d = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            except ValueError:
                continue
            # 截止词须与日期相邻（前后 10 字内），避免"历史日期+规则里的之前"误报
            window = line[max(0, m.start() - 10):m.end() + 10]
            if d < today and any(h in window for h in DEADLINE_HINTS):
                expired.append({"line": i, "date": d.isoformat(), "preview": stripped[:60]})
    return {
        "path": str(path),
        "bytes": len(text.encode("utf-8")),
        "chars": count_chars(text),
        "lines": len(lines),
        "long_entries": long_entries,
        "expired_candidates": expired,
    }


def score(files: list, backup_ok: bool) -> dict:
    """五项评分，满分 100。规则公开可查，见 docs/scoring.md。"""
    total = sum(f["chars"] for f in files)
    # 体积负担 35：<=9000 字满分，18000 字约 26 分，>=30000 字 0 分（线性）
    if total <= 9000:
        volume = 35.0
    elif total >= 30000:
        volume = 0.0
    else:
        volume = 35.0 * (30000 - total) / 21000
    # 单文件集中度 15：最大文件占比 <=50% 满分，>=90% 0 分
    share = (max(f["chars"] for f in files) / total) if total else 0
    if share <= 0.5:
        concentration = 15.0
    elif share >= 0.9:
        concentration = 0.0
    else:
        concentration = 15.0 * (0.9 - share) / 0.4
    # 分层 20：长条目越少越好，每条扣 1 分，扣完为止
    long_count = sum(len(f["long_entries"]) for f in files)
    layering = max(0.0, 20.0 - long_count)
    # 可回滚 15：有可用备份满分，没有 0 分
    rollback = 15.0 if backup_ok else 0.0
    # 新鲜度 15：每个过期候选扣 3 分
    expired_count = sum(len(f["expired_candidates"]) for f in files)
    freshness = max(0.0, 15.0 - 3 * expired_count)
    parts = {
        "volume_burden": round(volume, 1),
        "concentration": round(concentration, 1),
        "layering": round(layering, 1),
        "rollback": round(rollback, 1),
        "freshness": round(freshness, 1),
    }
    return {"total_chars": total, "max_file_share": round(share, 3),
            "parts": parts, "score": round(sum(parts.values()))}


def main() -> int:
    ap = argparse.ArgumentParser(description="记忆健康巡检（只读）")
    ap.add_argument("files", nargs="+", help="常驻记忆文件路径")
    ap.add_argument("--long-threshold", type=int, default=250,
                    help="长条目阈值（字），默认 250")
    ap.add_argument("--backup-dir", help="备份目录，存在且非空视为可回滚")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args()

    today = date.today()
    files, missing = [], []
    for name in args.files:
        p = Path(name).expanduser()
        if p.is_file():
            files.append(inspect_file(p, args.long_threshold, today))
        else:
            missing.append(name)
    if not files:
        print("没有可检查的文件", file=sys.stderr)
        return 2
    backup_ok = bool(args.backup_dir and Path(args.backup_dir).expanduser().is_dir()
                     and any(Path(args.backup_dir).expanduser().iterdir()))
    result = {"date": today.isoformat(), "files": files, "missing": missing,
              "backup_ok": backup_ok, **score(files, backup_ok)}

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    print(f"记忆体检 {result['date']}  健康分 {result['score']}/100")
    for f in files:
        print(f"- {f['path']}：{f['bytes']} 字节 / {f['chars']} 字 / {f['lines']} 行"
              f"，长条目 {len(f['long_entries'])} 条，过期候选 {len(f['expired_candidates'])} 条")
    print(f"常驻合计 {result['total_chars']} 字，最大文件占比 {result['max_file_share']:.0%}")
    print("分项：" + "，".join(f"{k} {v}" for k, v in result["parts"].items()))
    for f in files:
        for e in f["long_entries"]:
            print(f"  长条目 {f['path']}:{e['line']}（{e['chars']} 字）{e['preview']}…")
        for e in f["expired_candidates"]:
            print(f"  过期候选 {f['path']}:{e['line']}（{e['date']}）{e['preview']}…")
    if missing:
        print("缺失文件：" + "，".join(missing))
    if not backup_ok:
        print("提醒：未检测到可用备份（--backup-dir），可回滚项为 0 分。瘦身前先备份。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
