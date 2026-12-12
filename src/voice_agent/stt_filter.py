"""Lọc transcript mà STT tự sinh ra từ ``STT_PROMPT`` khi gặp im lặng hoặc tiếng ồn.

STT kiểu Whisper/GPT-4o có thể trả về chính đoạn prompt gợi ý khi đoạn âm thanh không có lời nói
rõ ràng. Đo được ở phiên ``894cf043``: STT ghi "Trợ giảng lab Day 26 chương trình AI20k." hai lần
dù người dùng không nói, và bot trả lời câu hỏi không có thật đó.
"""

from __future__ import annotations

import re

from loguru import logger
from pipecat.frames.frames import Frame, TranscriptionFrame
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

from .knowledge import normalize

# Câu ngắn hơn ngưỡng này luôn được giữ: người dùng có thể nói đúng một từ trong prompt
# (vd "deadline", "API key").
MIN_ECHO_WORDS = 3


def is_prompt_echo(text: str, prompt: str) -> bool:
    """True nếu mọi cụm (tách theo dấu câu) của ``text`` đều nằm nguyên trong ``prompt``."""
    norm_prompt = f" {normalize(prompt)} "
    if not norm_prompt.strip() or len(normalize(text).split()) < MIN_ECHO_WORDS:
        return False
    chunks = [normalize(c) for c in re.split(r"[.,;:!?\n]+", text)]
    chunks = [c for c in chunks if c]
    return bool(chunks) and all(f" {c} " in norm_prompt for c in chunks)


class PromptEchoFilter(FrameProcessor):
    """Đặt ngay sau STT: bỏ ``TranscriptionFrame`` chỉ là đoạn lặp lại prompt."""

    def __init__(self, prompt: str, **kwargs):
        super().__init__(**kwargs)
        self._prompt = prompt

    async def process_frame(self, frame: Frame, direction: FrameDirection) -> None:
        await super().process_frame(frame, direction)
        if isinstance(frame, TranscriptionFrame) and is_prompt_echo(frame.text, self._prompt):
            logger.info("Bỏ qua transcript lặp lại STT_PROMPT: {!r}", frame.text)
            return
        await self.push_frame(frame, direction)
