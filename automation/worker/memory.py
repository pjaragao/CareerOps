"""How full this container's memory is, read from its cgroup (2026-11-29: Chrome here filled the WSL's swap and froze the
whole server). Only anonymous memory and swap count: page cache is given back by the kernel on its own.

soft: no new company-site action (the biggest consumer: one isolated context per agent).
hard: no new action at all, and the company-site browser closes when nothing runs in it.
"""
import os
from pathlib import Path

CGROUP = Path(os.environ.get("CGROUP_DIR", "/sys/fs/cgroup"))
SOFT = float(os.environ.get("MEMORY_SOFT_RATIO", "0.75"))
HARD = float(os.environ.get("MEMORY_HARD_RATIO", "0.90"))


def _read_int(name: str):
    try:
        raw = (CGROUP / name).read_text().strip()
    except OSError:
        return None
    return None if raw == "max" else int(raw)


def _anon() -> int:
    try:
        for line in (CGROUP / "memory.stat").read_text().splitlines():
            key, _, value = line.partition(" ")
            if key == "anon":
                return int(value)
    except (OSError, ValueError):
        pass
    return _read_int("memory.current") or 0


def usage() -> float:
    """Anonymous memory plus swap, as a fraction of the container's RAM limit; 0.0 when there is no limit to measure."""
    limit = _read_int("memory.max")
    if not limit:
        return 0.0
    return (_anon() + (_read_int("memory.swap.current") or 0)) / limit


def level() -> str:
    """'ok', 'soft' or 'hard'."""
    u = usage()
    if u >= HARD:
        return "hard"
    if u >= SOFT:
        return "soft"
    return "ok"
