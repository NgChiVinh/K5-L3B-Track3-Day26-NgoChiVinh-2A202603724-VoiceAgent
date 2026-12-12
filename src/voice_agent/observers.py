"""Observer Pipecat đo latency mỗi lượt (bài nâng cao C). Logic nằm ở ``latency.py``.

Mốc "người dùng ngừng nói" = lúc ``VADUserStoppedSpeakingFrame`` được phát trừ đi
``stop_secs`` (VAD chỉ báo dừng sau khi đã im lặng đủ ``stop_secs``). Vì vậy latency đo được
gồm cả thời gian chờ VAD + smart-turn + STT + LLM + TTS, đúng định nghĩa trong ARCHITECTURE.md.
Mốc "bot bắt đầu nói" = ``BotStartedSpeakingFrame`` (transport bắt đầu gửi âm thanh).
"""

from __future__ import annotations

from collections.abc import Callable

from pipecat.frames.frames import BotStartedSpeakingFrame, VADUserStoppedSpeakingFrame
from pipecat.observers.base_observer import BaseObserver, FramePushed

from .latency import LatencyTracker

NS_PER_SECOND = 1_000_000_000


class LatencyObserver(BaseObserver):
    def __init__(self, on_latency: Callable[[float], None], **kwargs):
        super().__init__(**kwargs)
        self._on_latency = on_latency
        self._tracker = LatencyTracker()

    async def on_push_frame(self, data: FramePushed) -> None:
        # Một frame được đẩy lại qua từng processor; chỉ lần đẩy đầu mang thời điểm phát thật.
        if not data.first_push:
            return
        t = data.timestamp / NS_PER_SECOND
        frame = data.frame
        if isinstance(frame, VADUserStoppedSpeakingFrame):
            self._tracker.user_stopped(t - (frame.stop_secs or 0.0))
        elif isinstance(frame, BotStartedSpeakingFrame):
            latency = self._tracker.bot_started(t)
            if latency is not None:
                self._on_latency(latency)
