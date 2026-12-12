"""Lọc transcript chỉ là đoạn STT lặp lại STT_PROMPT khi gặp im lặng / tiếng ồn."""

from __future__ import annotations

import pytest
from pipecat.frames.frames import TranscriptionFrame
from pipecat.tests.utils import run_test

from voice_agent.stt_filter import PromptEchoFilter, is_prompt_echo

OLD_PROMPT = (
    "Trợ giảng lab Day 26 chương trình AI20k. Từ hay gặp: bot, repo, GitHub, API key, OpenAI, "
    "commit, file env, deadline, coach, LMS, VAD, Google Drive, eval, knowledge base, tuning."
)
NEW_PROMPT = (
    "bot, repo, GitHub, API key, OpenAI, commit, file env, deadline, coach, LMS, VAD, "
    "Google Drive, eval, knowledge base, tuning, AI20k, Day 26"
)
# Nguyên văn transcript phiên quay demo 894cf043 lúc 18:07:25 (người dùng không nói câu này).
DEMO_ECHO = "Trợ giảng lab Day 26 chương trình AI20k. Trợ giảng lab Day 26 chương trình AI20k."

# Câu thật STT ghi được trong các phiên đo (logs/), phải luôn đi qua bộ lọc.
REAL_QUESTIONS = [
    "Em đã đẩy key OpenAI lên GitHub rồi thì phải làm gì?",
    "Đặt tên repo sai thì mất mấy điểm?",
    "Bot cứ chênh anh khi em đang ngập ngừng.",
    "Up video lên đâu rồi, để link ở file nào?",
    "Bò câu hơi Danh gia can toi thieu bao nhieu cau?",
    "deadline",
    "API key",
]


def test_demo_session_echo_is_detected():
    assert is_prompt_echo(DEMO_ECHO, OLD_PROMPT)


def test_word_list_echo_is_detected():
    assert is_prompt_echo("bot, repo, GitHub, API key, OpenAI.", NEW_PROMPT)


@pytest.mark.parametrize("text", REAL_QUESTIONS)
@pytest.mark.parametrize("prompt", [OLD_PROMPT, NEW_PROMPT])
def test_real_questions_are_kept(text, prompt):
    assert not is_prompt_echo(text, prompt)


def test_no_prompt_never_filters():
    assert not is_prompt_echo(DEMO_ECHO, "")


async def test_filter_drops_echo_and_keeps_questions():
    frames = [
        TranscriptionFrame(text=DEMO_ECHO, user_id="u", timestamp="t"),
        TranscriptionFrame(text=REAL_QUESTIONS[0], user_id="u", timestamp="t"),
    ]
    down, _ = await run_test(
        PromptEchoFilter(OLD_PROMPT),
        frames_to_send=frames,
        expected_down_frames=[TranscriptionFrame],
    )
    assert down[0].text == REAL_QUESTIONS[0]
