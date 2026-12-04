#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""push-repo SSOT 強制同步：將 oskill SSOT 分發到 runtime/嵌入副本，並驗證無漂移。

用法：
    python3 scripts/sync_ssot.py            # 強制同步 + 驗證
    python3 scripts/sync_ssot.py --check    # 僅檢查漂移，不寫入（exit 1 表示有漂移）

SSOT：本腳本所在的 push-repo skill 目錄（即 oskill/skills/push-repo）。
目標：已知 runtime/嵌入副本（存在父目錄即納入；不存在則略過並回報）。
"""

from __future__ import annotations

import argparse
import filecmp
import os
import shutil
import sys
from pathlib import Path

SKILL_NAME = "push-repo"
SSOT = Path(__file__).resolve().parents[1]

TARGETS = [
    Path.home() / ".agents/skills" / SKILL_NAME,
    Path.home() / ".opencode/skills" / SKILL_NAME,
    Path.home() / ".claude/skills" / SKILL_NAME,
    Path.home() / "systemd-unit-skills" / SKILL_NAME,
]


def rel_files(root: Path) -> set[str]:
    out = set()
    for dirpath, dirs, files in os.walk(root):
        rel = Path(dirpath).relative_to(root)
        dirs[:] = [d for d in dirs if d != ".git"]
        if rel.parts and rel.parts[0] == ".git":
            continue
        for f in files:
            out.add(str((rel / f).as_posix()))
    return out


def mirror(src: Path, dst: Path) -> None:
    # remove files/dirs in dst not in src (except .git)
    if dst.exists():
        for dirpath, dirs, files in os.walk(dst, topdown=False):
            rel = Path(dirpath).relative_to(dst)
            if rel.parts and rel.parts[0] == ".git":
                continue
            dirs[:] = [d for d in dirs if not (rel == Path(".") and d == ".git")]
            for f in files:
                rp = (rel / f).as_posix()
                if rp.startswith(".git/") or rp == ".git":
                    continue
                sp = src / rel / f
                if not sp.exists():
                    (dst / rel / f).unlink()
            for d in dirs:
                if rel == Path(".") and d == ".git":
                    continue
                dp = dst / rel / d
                if dp.is_dir() and not (src / rel / d).exists():
                    shutil.rmtree(dp)
    # copy src -> dst
    for dirpath, dirs, files in os.walk(src):
        rel = Path(dirpath).relative_to(src)
        dirs[:] = [d for d in dirs if d != ".git"]
        td = dst / rel
        td.mkdir(parents=True, exist_ok=True)
        for f in files:
            shutil.copy2(Path(dirpath) / f, td / f)


def diff_report(src: Path, dst: Path) -> list[str]:
    if not dst.exists():
        return [f"MISSING target: {dst}"]
    src_files = rel_files(src)
    dst_files = rel_files(dst)
    problems = []
    for p in sorted(src_files - dst_files):
        problems.append(f"missing: {p}")
    for p in sorted(dst_files - src_files):
        problems.append(f"extra: {p}")
    for p in sorted(src_files & dst_files):
        if not filecmp.cmp(src / p, dst / p, shallow=False):
            problems.append(f"differs: {p}")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="僅檢查漂移，不寫入")
    args = ap.parse_args()

    if not SSOT.is_dir():
        print(f"FAIL SSOT 不存在: {SSOT}")
        return 2

    print(f"SSOT: {SSOT}")
    failures = 0
    for target in TARGETS:
        parent = target.parent
        if not parent.exists():
            print(f"SKIP {target} (父目錄不存在)")
            continue
        problems = diff_report(SSOT, target)
        if not problems:
            print(f"OK   {target} (無漂移)")
            continue
        if args.check:
            print(f"DRIFT {target}")
            for p in problems[:50]:
                print(f"  - {p}")
            if len(problems) > 50:
                print(f"  ... {len(problems)-50} more")
            failures += 1
            continue
        mirror(SSOT, target)
        after = diff_report(SSOT, target)
        if after:
            print(f"FAIL {target} (同步後仍有漂移)")
            for p in after[:50]:
                print(f"  - {p}")
            failures += 1
        else:
            print(f"SYNC {target} (已強制同步，無漂移)")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
