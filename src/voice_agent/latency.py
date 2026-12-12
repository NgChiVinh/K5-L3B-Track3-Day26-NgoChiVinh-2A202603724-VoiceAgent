"""Đo latency mỗi lượt hỏi đáp (bài nâng cao C). Thuần Python, không import Pipecat.

Latency của một lượt = lúc bot bắt đầu phát âm thanh − lúc người dùng ngừng nói.
Observer Pipecat (``observers.py``) đẩy hai mốc thời gian vào ``LatencyTracker``; kết quả
được ghi vào transcript JSONL dưới dạng dòng ``{"role": "latency", "latency_s": ...}``.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path

LATENCY_ROLE = "latency"


class LatencyTracker:
    """Ghép mốc "người dùng ngừng nói" với mốc "bot bắt đầu nói" ngay sau đó."""

    def __init__(self) -> None:
        self._user_stopped_at: float | None = None

    def user_stopped(self, t: float) -> None:
        # Ngập ngừng giữa câu làm VAD dừng nhiều lần: lần dừng cuối mới là hết lượt.
        self._user_stopped_at = t

    def bot_started(self, t: float) -> float | None:
        """Latency (giây) của lượt vừa xong; ``None`` nếu không có lượt người dùng nào đang chờ
        (lời chào, hoặc lượt này đã được tính)."""
        if self._user_stopped_at is None:
            return None
        latency = t - self._user_stopped_at
        self._user_stopped_at = None
        return latency


@dataclass(frozen=True)
class LatencyStats:
    count: int
    mean: float
    p90: float


def summarize(values: list[float]) -> LatencyStats:
    if not values:
        raise ValueError("Không có giá trị latency nào")
    ordered = sorted(values)
    p90 = ordered[math.ceil(0.9 * len(ordered)) - 1]  # nearest-rank
    return LatencyStats(count=len(values), mean=sum(values) / len(values), p90=p90)


def load_latencies(paths: list[Path]) -> list[float]:
    values: list[float] = []
    for path in paths:
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("role") == LATENCY_ROLE and "latency_s" in row:
                values.append(float(row["latency_s"]))
    return values
