# Báo cáo nộp bài

## Người nộp

- Họ tên và MSSV (hoặc tên nhóm): Trần Bảo Long — 04012
- Lớp (L3A / L3B): L3B
- Hình thức: cá nhân
- Domain đã chọn: Trợ giảng hỏi đáp về bài lab Day 26 Voice Agent (yêu cầu, cài đặt, tuning,
  chấm điểm, nộp bài)
- Repo: https://github.com/BLong1501/K5-L3B-Track3-Day26-TranBaoLong-04012-VoiceAgent

## Video demo

Dài 1–2 phút, có đủ: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot.
Đặt quyền *Bất kỳ ai có đường liên kết đều xem được*.

Link video: https://drive.google.com/file/d/18z2VteFgigTiZuY25xRK66McALNqAYWV/view

## Tóm tắt kết quả

| Hạng mục | Kết quả | Chi tiết |
| --- | --- | --- |
| Pipeline | WebRTC → Silero VAD + smart-turn → Deepgram `nova-2` → Claude `claude-sonnet-4-6` (tool `search_knowledge`) → Cartesia sonic-3 | [`ARCHITECTURE.md`](../ARCHITECTURE.md) mục 1–2 |
| Knowledge base | 25 mục, viết từ tài liệu thật của repo lab | [`knowledge/faq.md`](../knowledge/faq.md) |
| Retrieval offline | 100% (23/23), gồm 4 câu ngoài phạm vi | [`docs/EVALUATION.md`](../docs/EVALUATION.md) mục 1 |
| Grounding bằng giọng nói | Phiên 2 và 3 sau khi sửa prompt: 11/11 câu về lab đúng, câu ngoài phạm vi từ chối đúng | `docs/EVALUATION.md` mục 2–4, `ARCHITECTURE.md` mục 4a |
| Tuning | 4 cấu hình đo bằng giọng nói (baseline, `VAD_STOP_SECS=0.6`, `LLM_MAX_TOKENS=150`, `STT_MODEL=nova-2`) + so sánh 4 model LLM text-only | `ARCHITECTURE.md` mục 4 |
| Latency end-to-end | Khoảng 5 s trung bình (p90 khoảng 7 s); LLM qua proxy chiếm phần lớn | `voice-agent latency "logs/transcript-*.jsonl"` |
| Failure policy | Đã kiểm tra: ngoài phạm vi, STT nghe sai, ngắt lời, provider lỗi 401/timeout, im lặng lâu, tiếng ồn | `ARCHITECTURE.md` mục 5 |
| Bài nâng cao | C — đo latency tự động mỗi lượt (`UserBotLatencyObserver`, lệnh `voice-agent latency`, test) | `docs/EVALUATION.md` mục 5 |
| Chất lượng repo | `ruff check .` sạch, `pytest -q` 69 test pass, không commit `.env` hay file ghi âm | `.github/workflows/quality.yml` |

Cấu hình chốt: `claude-sonnet-4-6` + Deepgram `nova-2` + `VAD_STOP_SECS=0.2` + `LLM_MAX_TOKENS=150`.
Chọn Sonnet thay vì Haiku vì Haiku bỏ qua tool ở 3–4/6 câu (trả lời sai tài liệu); chọn `nova-2` vì
nhận dạng tiếng Việt đúng hơn và nhanh hơn khoảng 0.3 s so với `nova-3`.

Hạn chế còn lại: latency vẫn khoảng 5 s do mỗi câu hỏi gọi LLM hai lần qua proxy; tiếng ồn có thể
làm VAD huỷ liên tiếp câu trả lời (`docs/EVALUATION.md` lỗi #7, chưa sửa); retrieval dùng từ khoá
nên phụ thuộc cách đặt heading.

## Cách chạy lại

```bash
pip install -e ".[dev]"
cp .env.example .env            # điền ANTHROPIC_API_KEY, ANTHROPIC_BASE_URL, DEEPGRAM_API_KEY, CARTESIA_API_KEY
voice-agent check --online
voice-agent run                 # mở http://localhost:7860/client
voice-agent eval
voice-agent latency "logs/transcript-*.jsonl"
voice-agent submission-check
```

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| Claude Code (Claude Opus 5.5) | Viết `knowledge/faq.md` từ tài liệu của repo, `eval/questions.json`; hỗ trợ proxy Anthropic (`ANTHROPIC_BASE_URL`); siết system prompt và mô tả tool; bài nâng cao C (`latency.py`, observer trong `bot.py`, lệnh `voice-agent latency`, test); soạn `ARCHITECTURE.md`, `docs/EVALUATION.md` và báo cáo này từ log/transcript thật |
| Claude Code | Chạy script đo latency LLM text-only (`ARCHITECTURE.md` mục 4b) và đọc transcript, log để tổng hợp số liệu — số liệu là output thật của script và của các phiên nói, không do AI tự đặt ra |

Các phiên nói chuyện bằng giọng nói (mục 4a, EVALUATION mục 2–3) và video demo do tôi tự thực hiện.
