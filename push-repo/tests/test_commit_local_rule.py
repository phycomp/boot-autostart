"""rev-skill commit-local RED→GREEN：驗證本機 commit 時機與 tree 衛生規則存在於 SKILL.md。

規則來源：2026-11-30 session 推導的「決策規則」與「讓 tree 不髒的三個習慣」，
由使用者明確授權寫入 push-repo 的 commit-local 規則。

修改前 SKILL.md 尚無 commit-local 章節 → 下列測試應全部失敗（RED）。
"""

from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "SKILL.md"


def _text() -> str:
    return SKILL.read_text(encoding="utf-8")


def test_commit_local_section_exists():
    """必須有獨立的 commit-local 章節標題。"""
    assert "commit-local" in _text()


def test_decision_verified_topic_complete_commit_now():
    """決策規則：已驗證、主題完整 → 立刻 commit。"""
    t = _text()
    assert "已驗證" in t and "主題完整" in t
    assert "立刻 commit" in t


def test_decision_wip_no_commit_use_temp():
    """決策規則：未完成／WIP／別人半成品不 commit，用 ~/temp 備份。"""
    t = _text()
    assert "不要 commit" in t
    assert "~/temp" in t


def test_decision_cross_round_same_topic():
    """決策規則：跨輪但同一主題可累積到完成再一次 commit。"""
    assert "跨輪" in _text() and "同一主題" in _text()


def test_decision_mixed_topics_stage_by_path():
    """決策規則：不同主題混在 tree 用明確路徑分批 stage，不用 git add -A。"""
    t = _text()
    assert "不同主題" in t
    assert "git add -p" in t or "git add path" in t


def test_three_habits_untracked():
    """習慣一：及時處理 untracked。"""
    assert "及時處理 untracked" in _text()


def test_three_habits_daily_cleanup():
    """習慣二：每天收工前清一次 tree。"""
    assert "每天收工前清一次 tree" in _text()


def test_three_habits_conventional_message():
    """習慣三：commit 訊息沿用約定式。"""
    t = _text()
    assert "commit 訊息沿用約定式" in t
    assert "fix(scope)" in t


def test_no_ssot_overlap_with_git_commit_and_push():
    """明確與 git-commit-and-push 分工，避免兩份規則各自維護。"""
    assert "git-commit-and-push" in _text()
