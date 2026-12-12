# Báo cáo nộp bài

## Người nộp

- Họ tên và MSSV (hoặc tên nhóm): Trần Bảo Long — 04012
- Lớp (L3A / L3B): L3B
- Domain đã chọn: Trợ giảng hỏi đáp về bài lab Day 26 Voice Agent (yêu cầu, cài đặt, tuning,
  chấm điểm, nộp bài)

## Video demo

Dài 1–2 phút, có đủ: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot.
Đặt quyền *Bất kỳ ai có đường liên kết đều xem được*.

Link video: <dán link Google Drive vào đây>

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| Claude Code (Claude Opus 5.5) | Viết `knowledge/faq.md` từ tài liệu của repo, `eval/questions.json`; hỗ trợ proxy Anthropic (`ANTHROPIC_BASE_URL`); siết system prompt; bài nâng cao C (`latency.py`, observer trong `bot.py`, lệnh `voice-agent latency`, test); soạn khung `ARCHITECTURE.md`, `docs/EVALUATION.md` |
| Claude Code | Chạy script đo latency LLM text-only (`ARCHITECTURE.md` mục 4b) — số liệu là output thật của script, không do AI tự đặt ra |

Số liệu đo bằng giọng nói (mục 4a, EVALUATION mục 2–3) và video demo do tôi tự thực hiện.
