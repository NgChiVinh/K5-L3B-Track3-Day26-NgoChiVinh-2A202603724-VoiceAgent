"""Bài nâng cao C: đo latency tự động mỗi lượt và lệnh ``voice-agent latency``."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from pipecat.frames.frames import BotStartedSpeakingFrame, VADUserStoppedSpeakingFrame

from voice_agent.cli import main, run_env
from voice_agent.latency import LatencyTracker, load_latencies, summarize
from voice_agent.observers import LatencyObserver
from voice_agent.transcript import TranscriptLogger

# ---- LatencyTracker ----


def test_tracker_measures_user_stop_to_bot_start():
    t = LatencyTracker()
    t.user_stopped(10.0)
    assert t.bot_started(11.25) == pytest.approx(1.25)


def test_tracker_ignores_bot_start_without_user_stop():
    """Lời chào lúc mới kết nối không phải là một lượt trả lời."""
    assert LatencyTracker().bot_started(5.0) is None


def test_tracker_counts_each_turn_once():
    t = LatencyTracker()
    t.user_stopped(1.0)
    assert t.bot_started(2.0) == pytest.approx(1.0)
    assert t.bot_started(2.5) is None


def test_tracker_uses_last_user_stop():
    """Người dùng ngập ngừng (VAD dừng 2 lần trong một lượt): tính từ lần dừng cuối."""
    t = LatencyTracker()
    t.user_stopped(1.0)
    t.user_stopped(3.0)
    assert t.bot_started(4.0) == pytest.approx(1.0)


# ---- summarize / load_latencies ----


def test_summarize_mean_and_p90():
    s = summarize([float(i) for i in range(1, 11)])
    assert (s.count, s.mean, s.p90) == (10, 5.5, 9.0)


def test_summarize_single_value():
    s = summarize([1.2])
    assert (s.count, s.mean, s.p90) == (1, 1.2, 1.2)


def test_summarize_empty_raises():
    with pytest.raises(ValueError):
        summarize([])


def _transcript(tmp_path, session: str, latencies: list[float]) -> TranscriptLogger:
    log = TranscriptLogger(session, log_dir=tmp_path)
    log.write("user", "xin chào")
    for x in latencies:
        log.write("latency", f"{x:.3f}s", latency_s=x)
    log.write("assistant", "chào bạn")
    return log


def test_load_latencies_reads_only_latency_rows(tmp_path):
    log = _transcript(tmp_path, "a", [0.8])
    assert load_latencies([log.path]) == [0.8]


# ---- CLI ----


def test_latency_cli_expands_glob(tmp_path, capsys):
    """PowerShell không tự mở rộng dấu *, lệnh phải tự làm."""
    _transcript(tmp_path, "a", [1.0])
    _transcript(tmp_path, "b", [2.0])
    assert main(["latency", str(tmp_path / "transcript-*.jsonl")]) == 0
    out = capsys.readouterr().out
    assert "Lượt: 2" in out and "TB: 1.50s" in out and "p90: 2.00s" in out


def test_latency_cli_no_data(tmp_path, capsys):
    log = _transcript(tmp_path, "a", [])
    assert main(["latency", str(log.path)]) == 1
    assert "Chưa có dòng latency" in capsys.readouterr().out


def test_latency_cli_missing_file(tmp_path, capsys):
    assert main(["latency", str(tmp_path / "khong-co.jsonl")]) == 1
    assert "Không tìm thấy" in capsys.readouterr().out


def test_run_env_forces_utf8_output():
    """Ghi log `voice-agent run` ra file trên Windows (cp1252) không được làm crash bot."""
    assert run_env({})["PYTHONIOENCODING"] == "utf-8"
    assert run_env({"PYTHONIOENCODING": "utf-16"})["PYTHONIOENCODING"] == "utf-16"


# ---- LatencyObserver ----


def _pushed(frame, seconds: float, first_push: bool = True):
    return SimpleNamespace(frame=frame, timestamp=int(seconds * 1e9), first_push=first_push)


async def test_observer_measures_from_estimated_speech_end():
    got: list[float] = []
    obs = LatencyObserver(on_latency=got.append)
    # VAD báo dừng ở giây 10.6 sau 0.6s im lặng → người dùng ngừng nói ở giây 10.0
    await obs.on_push_frame(_pushed(VADUserStoppedSpeakingFrame(stop_secs=0.6), 10.6))
    await obs.on_push_frame(_pushed(BotStartedSpeakingFrame(), 11.5))
    assert got == [pytest.approx(1.5)]


async def test_observer_ignores_repeated_pushes():
    """Cùng một frame đi qua nhiều processor, và BotStarted được phát cả hai chiều."""
    got: list[float] = []
    obs = LatencyObserver(on_latency=got.append)
    vad = VADUserStoppedSpeakingFrame(stop_secs=0.2)
    await obs.on_push_frame(_pushed(vad, 1.2))
    await obs.on_push_frame(_pushed(vad, 1.9, first_push=False))
    await obs.on_push_frame(_pushed(BotStartedSpeakingFrame(), 2.0))
    await obs.on_push_frame(_pushed(BotStartedSpeakingFrame(), 2.0))
    assert got == [pytest.approx(1.0)]


async def test_observer_skips_greeting():
    got: list[float] = []
    obs = LatencyObserver(on_latency=got.append)
    await obs.on_push_frame(_pushed(BotStartedSpeakingFrame(), 0.5))
    assert got == []
