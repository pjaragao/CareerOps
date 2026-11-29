"""The memory gate of the worker reads the container's cgroup: anonymous memory and swap against the RAM limit."""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def _cgroup(tmp_path, anon, swap, limit="1000"):
    (tmp_path / "memory.max").write_text(limit)
    (tmp_path / "memory.current").write_text(str(anon + 500))
    (tmp_path / "memory.swap.current").write_text(str(swap))
    (tmp_path / "memory.stat").write_text(f"anon {anon}\nfile 500\n")


def _memory(monkeypatch, tmp_path):
    monkeypatch.setenv("CGROUP_DIR", str(tmp_path))
    from worker import memory
    return importlib.reload(memory)


def test_page_cache_does_not_count(monkeypatch, tmp_path):
    _cgroup(tmp_path, anon=500, swap=0)
    m = _memory(monkeypatch, tmp_path)
    assert m.usage() == 0.5 and m.level() == "ok"


def test_swap_counts_toward_soft_and_hard(monkeypatch, tmp_path):
    _cgroup(tmp_path, anon=600, swap=200)
    m = _memory(monkeypatch, tmp_path)
    assert m.level() == "soft"
    _cgroup(tmp_path, anon=700, swap=250)
    assert m.level() == "hard"


def test_no_limit_never_blocks(monkeypatch, tmp_path):
    _cgroup(tmp_path, anon=10**12, swap=0, limit="max")
    assert _memory(monkeypatch, tmp_path).level() == "ok"
