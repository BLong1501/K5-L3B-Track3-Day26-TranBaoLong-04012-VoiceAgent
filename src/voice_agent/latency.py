"""Thống kê latency từ transcript JSONL (bài nâng cao C).

Trong lúc chạy, ``bot.py`` gắn ``UserBotLatencyObserver`` của Pipecat: mỗi lượt, thời gian từ
lúc người dùng ngừng nói (VAD) đến khi bot bắt đầu nói được ghi thành một dòng
``{"role": "latency", "latency_s": ...}`` trong ``logs/transcript-*.jsonl``.

Module này thuần Python (không import Pipecat) để test offline.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from .transcript import read_transcript

LATENCY_ROLE = "latency"


@dataclass(frozen=True)
class LatencyStats:
    count: int
    mean: float
    p50: float
    p90: float
    max: float


def percentile(values: list[float], pct: float) -> float:
    """Percentile kiểu nearest-rank (p90 của 10 giá trị là giá trị lớn thứ 9)."""
    if not values:
        raise ValueError("Không có giá trị để tính percentile")
    if not 0 < pct <= 100:
        raise ValueError("pct phải trong (0, 100]")
    ordered = sorted(values)
    rank = math.ceil(pct / 100 * len(ordered))
    return ordered[rank - 1]


def latencies_from_records(records: Iterable[dict]) -> list[float]:
    """Lấy các giá trị latency (giây) của lượt hỏi đáp, bỏ qua lời chào."""
    return [
        float(r["latency_s"])
        for r in records
        if r.get("role") == LATENCY_ROLE and "latency_s" in r and not r.get("greeting")
    ]


def summarize(values: list[float]) -> LatencyStats:
    if not values:
        raise ValueError("Transcript không có dòng latency nào")
    return LatencyStats(
        count=len(values),
        mean=sum(values) / len(values),
        p50=percentile(values, 50),
        p90=percentile(values, 90),
        max=max(values),
    )


def stats_for_files(paths: Iterable[Path]) -> LatencyStats:
    values: list[float] = []
    for path in paths:
        values.extend(latencies_from_records(read_transcript(Path(path))))
    return summarize(values)
