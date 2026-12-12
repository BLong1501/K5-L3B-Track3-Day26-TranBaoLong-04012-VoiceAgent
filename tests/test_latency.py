"""Bài nâng cao C: thống kê latency từ transcript JSONL."""

from __future__ import annotations

import json

import pytest

from voice_agent.cli import main
from voice_agent.latency import (
    LATENCY_ROLE,
    latencies_from_records,
    percentile,
    stats_for_files,
    summarize,
)
from voice_agent.transcript import TranscriptLogger


def test_percentile_nearest_rank():
    values = [float(v) for v in range(1, 11)]
    assert percentile(values, 50) == 5.0
    assert percentile(values, 90) == 9.0
    assert percentile(values, 100) == 10.0
    assert percentile([2.5], 90) == 2.5


@pytest.mark.parametrize("pct", [0, -1, 101])
def test_percentile_rejects_bad_pct(pct):
    with pytest.raises(ValueError):
        percentile([1.0], pct)


def test_only_latency_rows_are_counted():
    records = [
        {"role": "user", "text": "xin chào"},
        {"role": LATENCY_ROLE, "latency_s": 1.2},
        {"role": "assistant", "text": "chào bạn"},
        {"role": LATENCY_ROLE, "latency_s": 0.8},
        {"role": LATENCY_ROLE, "latency_s": 5.0, "greeting": True},
    ]
    assert latencies_from_records(records) == [1.2, 0.8]


def test_summarize_and_empty():
    stats = summarize([1.0, 2.0, 3.0, 4.0])
    assert stats.count == 4
    assert stats.mean == pytest.approx(2.5)
    assert stats.p90 == 4.0 and stats.max == 4.0
    with pytest.raises(ValueError):
        summarize([])


def test_stats_from_transcript_logger_files(tmp_path):
    for session, values in {"a": [1.0, 2.0], "b": [3.0]}.items():
        log = TranscriptLogger(session, log_dir=tmp_path)
        log.write("user", "hỏi gì đó")
        for v in values:
            log.write(LATENCY_ROLE, "user_stop->bot_speech", latency_s=v)
    stats = stats_for_files(sorted(tmp_path.glob("*.jsonl")))
    assert stats.count == 3
    assert stats.mean == pytest.approx(2.0)


def test_cli_latency_command(tmp_path, capsys):
    path = tmp_path / "transcript-x.jsonl"
    rows = [{"role": LATENCY_ROLE, "latency_s": v} for v in (1.0, 2.0)]
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    assert main(["latency", str(tmp_path / "transcript-*.jsonl")]) == 0
    out = capsys.readouterr().out
    assert "Số lượt: 2" in out and "1.50s" in out


def test_cli_latency_without_data_fails(tmp_path, capsys):
    path = tmp_path / "transcript-y.jsonl"
    path.write_text(json.dumps({"role": "user", "text": "hi"}) + "\n", encoding="utf-8")
    assert main(["latency", str(path)]) == 1
