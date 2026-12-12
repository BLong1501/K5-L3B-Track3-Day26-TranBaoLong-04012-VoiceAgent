# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

```text
Mic ─► WebRTC (localhost:7860/client) ─► Silero VAD ─► STT (Deepgram nova-2, streaming)
                                                          │
                                                          ▼
                    search_knowledge ◄──► LLM (Claude claude-sonnet-4-6, qua proxy ANTHROPIC_BASE_URL)
                    (knowledge/faq.md)                    │
                                                          ▼
Loa ◄── WebRTC ◄──────────── TTS (Cartesia sonic-3, giọng tiếng Việt "Ngoc")
                                                          │
                     logs/transcript-<session>.jsonl ◄────┘  (user / assistant / latency)
                     UserBotLatencyObserver ──────────────┘  (bài nâng cao C)
```

- **Domain:** trợ giảng hỏi đáp về chính bài lab Day 26 Voice Agent (yêu cầu, cài đặt, chạy,
  checkpoint, tuning, chấm điểm, nộp bài, xử lý sự cố). Nguồn sự thật là các file hướng dẫn thật
  của repo: `README.md`, `CHECKPOINTS.md`, `SUBMISSION.md`, `RUBRIC.md`, `RULES.md`,
  `docs/02-tuning.md`.
- **Người dùng mục tiêu:** học viên K5 Track 3 đang làm lab, hỏi nhanh bằng giọng nói thay vì
  lục tài liệu.
- **Phạm vi:** chỉ trả lời câu hỏi có trong `knowledge/faq.md` (25 mục). Mọi câu khác (giá vàng,
  thời tiết, kiến thức chung…) bị từ chối lịch sự và gợi ý hỏi về bài lab.

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | Deepgram `nova-2` (streaming websocket; baseline dùng `nova-3`, đổi sau tuning 4a) | `AGENT_LANGUAGE=vi` | Proxy LLM không có model âm thanh; Deepgram có credit miễn phí, TTFB đo được 0.50–0.96 s |
| LLM | Anthropic `claude-sonnet-4-6` qua proxy (`ANTHROPIC_BASE_URL`) | `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=300` | Gọi tool `search_knowledge` ổn định nhất trong các model đo được (mục 4b); Haiku nhanh hơn nhưng hay bỏ qua tool → bịa/từ chối sai |
| TTS | Cartesia (model mặc định sonic-3) | `TTS_VOICE=097283b8-…` (giọng "Ngoc", language `vi`), `TTS_SPEED=1.0` | Có giọng tiếng Việt, streaming, TTFB đo được 0.22–0.42 s |
| VAD / turn-taking | Silero VAD + smart-turn của Pipecat | `VAD_STOP_SECS=0.2`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | Giá trị khuyến nghị của Pipecat; bật barge-in cho demo ngắt lời |
| Knowledge base | 25 mục, viết từ tài liệu thật của repo lab | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Retrieval offline 23/23 = 100% trên `eval/questions.json`, 4/4 câu ngoài phạm vi bị chặn ở mức tool |

## 3. Grounding và an toàn

- **System prompt** (`src/voice_agent/prompts.py`) bắt buộc: trả lời tiếng Việt, tối đa 3 câu
  ngắn, không markdown/emoji (vì sẽ được đọc thành tiếng); với **mọi** câu hỏi thông tin phải gọi
  `search_knowledge` trước và chỉ dùng kết quả tool; **không bao giờ từ chối khi chưa gọi tool**.
  Quy tắc cuối được thêm sau khi đo thấy Claude Haiku tự từ chối/tự trả lời mà không gọi tool
  (mục 4b). Prompt còn cấm dùng thông tin ngoài kết quả tool, **kể cả ngày giờ trong ngữ cảnh**:
  phiên voice 1 cho thấy proxy chèn ngày giờ hệ thống và bot đã đọc giờ cho người dùng
  (`docs/EVALUATION.md` mục 4).
- **AGENT_PERSONA** nêu rõ phạm vi ("trợ giảng của bài lab Day 26…") để LLM hiểu câu hỏi như
  "deadline", "video demo" là về bài lab chứ không phải câu hỏi chung chung.
- **Khi nào gọi tool:** mọi câu hỏi trừ chào hỏi / cảm ơn / tạm biệt.
- **`found=false`:** tool trả về `results: []` nên LLM không có dữ liệu để bịa; prompt bắt nói
  "Xin lỗi, mình chưa có thông tin này trong tài liệu." rồi gợi ý chủ đề khác.
- **Ngưỡng `KB_MIN_SCORE=0.2`:** câu ngoài phạm vi (giá vàng, thời tiết, bóng đá, nấu phở) có
  điểm 0.00 nên bị chặn ngay ở tầng retrieval, không phụ thuộc vào LLM.
- **Log:** transcript chỉ ghi text lượt user/assistant và số latency; không ghi audio, không
  ghi API key (`summary()` che key dạng `sk-x…abcd`). `.env` nằm trong `.gitignore`.

## 4. Thí nghiệm tuning

Đo latency = từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot. Từ bản này agent tự ghi
latency mỗi lượt vào transcript (bài nâng cao C), đọc bằng
`voice-agent latency "logs/transcript-*.jsonl"`. Mỗi cấu hình hỏi cùng ≥ 5 câu.

### 4a. End-to-end bằng giọng nói

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline: `claude-sonnet-4-6`, Deepgram `nova-3`, Cartesia, `VAD_STOP_SECS=0.2` (phiên `3bd85479`, 23 lượt) | 3.88 (p90 5.73) | 8 câu bị tách đoạn, 1 lần bot trả lời câu cụt | 6/7 câu về lab; 1/5 từ chối đúng | LLM chiếm phần lớn latency (TTFB 0.9–3.3 s/lần gọi, lượt có tool gọi 2 lần); STT ~0.6 s, TTS ~0.25 s. Từ chối kém do bot đọc giờ từ ngữ cảnh proxy → đã sửa prompt |
| 1 | `VAD_STOP_SECS=0.6` (phiên `c0abf6f9`, 10 lượt) | 5.70 (p50 4.86, p90 7.25); 4.54 nếu bỏ 1 lượt LLM TTFB 12.7 s | 3/12 câu bị tách đoạn | 2/3 câu có trong tài liệu (sai câu checkpoint); 3/5 câu không có trong tài liệu từ chối đúng | Câu hỏi khác phiên 0 nên chỉ so tương đối. Tỉ lệ tách đoạn giảm (25% so với 36%) nhưng mỗi lượt chờ thêm khoảng 0.4 s; người nói ngập ngừng vẫn bị cắt ("Giá nhà trung bình ở…"). Lỗi phát hiện: retrieval trượt câu "bao nhiêu checkpoint" và bot khẳng định ngược tài liệu; 1 lượt bot đọc chữ thừa trước khi gọi tool; câu giá nhà bị hỏi lại thay vì từ chối. Đã sửa heading KB, mô tả tham số tool và quy tắc 3, 6 của prompt |
| 2 | `LLM_MAX_TOKENS=150` + prompt đã sửa sau phiên 1 (phiên `110b0996`, 9 lượt) | 5.30 (p50 5.16, p90 6.58) | 4/13 câu bị tách đoạn | 6/6 câu về lab đúng (gồm câu checkpoint đã sửa); 1/1 câu ngoài tài liệu từ chối đúng | Cả 8 lượt hỏi đều gọi tool, không còn chữ thừa, câu giá nhà được từ chối đúng nên các sửa đổi sau phiên 1 có tác dụng. Câu trả lời dài nhất khoảng 250 ký tự, không bị cắt ở 150 token, nên giới hạn này gần như không đổi latency: thời gian chủ yếu nằm ở TTFB của LLM qua proxy, không phải độ dài câu |
| 3 | `STT_MODEL=nova-2` + prompt đã sửa (phiên `27916d2f`, 5 lượt) | 5.12 (p50 5.02, p90 7.17) | 1 câu bị tách đoạn; 1 đoạn khoảng 60 s bot không trả lời (xem failure policy) | 5/5 câu về lab đúng | STT TTFB 0.50–0.60 s so với 0.82–0.91 s của `nova-3` ở phiên 2, và chữ nhận dạng sạch hơn rõ: "Clip demo phải có những tình huống nào?" đúng nguyên văn, trong khi `nova-3` cho "Mày giơ hết hạn nộp bay", "Bọt phản hồi trầm quà". Khớp với phép thử TTS → STT ở mục 6 |

### 4b. Chọn model LLM (đo thật, text-only)

Đo ngày 2026-12-12 qua proxy Anthropic, dùng đúng system prompt + tool `search_knowledge` của
agent, 6 câu (4 trong phạm vi, 2 ngoài phạm vi). TTFT = thời gian đến chữ đầu tiên của câu trả
lời, đã gồm vòng gọi tool. Không gồm STT/TTS/VAD.

| Model | TTFT TB (s) | Tổng TB (s) | Gọi tool | Nhận xét |
| --- | ---: | ---: | ---: | --- |
| `claude-haiku-4-5` (prompt gốc) | 1.27 | 2.25 | 1/6 | Nhanh nhưng tự trả lời "chưa có thông tin" cho câu có trong tài liệu |
| `claude-haiku-5-5` (prompt gốc) | 1.44 | 2.26 | 1/6 | Như trên |
| `claude-sonnet-4-6` (prompt gốc) | 3.26 | 4.24 | 5/6 | Đúng tài liệu 4/4 câu trong phạm vi |
| `claude-sonnet-5-5` (prompt gốc) | 7.06 | 10.29 | 6/6 | Đúng nhưng quá chậm cho voice |
| `claude-haiku-4-5` (prompt + persona mới) | 2.39 | 3.06 | 3/6 | Vẫn bỏ tool ở câu "bot chậm", "chen ngang" |
| `claude-haiku-5-5` (prompt + persona mới) | 1.79 | 2.61 | 2/6 | Vẫn bỏ tool, hỏi lại thay vì tra cứu |
| `claude-sonnet-4-6` (prompt + persona mới) | 3.44 | 4.36 | 6/6 | Đúng tài liệu 4/4, từ chối đúng 2/2 → **chọn** |

Kết luận cấu hình chốt và trade-off: chọn `claude-sonnet-4-6` vì grounding là tiêu chí quan trọng
nhất (Haiku nhanh hơn khoảng 1.5 s nhưng bỏ qua tool ở 3–4/6 câu, tức là trả lời sai tài liệu).
Đổi lại LLM chiếm phần lớn độ trễ, nên các thí nghiệm ở 4a ưu tiên giảm độ trễ ở chỗ khác
(`LLM_MAX_TOKENS`, giữ `VAD_STOP_SECS` nhỏ).

Chốt sau 4a: `claude-sonnet-4-6` + Deepgram `nova-2` + `VAD_STOP_SECS=0.2` + `LLM_MAX_TOKENS=150`. `nova-2` vừa nhanh hơn khoảng 0.3 s ở STT vừa nghe tiếng Việt đúng hơn, mà độ đúng của câu hỏi quyết định grounding. `VAD_STOP_SECS=0.6` giảm số câu bị tách nhưng cộng thêm khoảng 0.4 s mỗi lượt và vẫn cắt người nói ngập ngừng, nên giữ 0.2 (smart-turn đã xử lý phần lớn việc ghép câu). `LLM_MAX_TOKENS=150` không làm nhanh hơn vì câu trả lời đã ngắn, nhưng giữ để chặn câu trả lời dài bất thường. Latency end-to-end vẫn khoảng 5 s, cao hơn baseline 3.88 s chủ yếu vì TTFB của proxy LLM dao động (0.5–12.7 s) và mỗi câu hỏi có hai lần gọi LLM (gọi tool rồi trả lời); đây là trade-off nhận để có grounding 100% câu về lab ở phiên 2 và 3.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý hỏi về bài lab | Có — retrieval 4/4 câu ngoài phạm vi `found=false`; bench LLM 2/2 từ chối đúng |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn (quy tắc 6 của prompt) | Có — phiên 1: "bây giờ rồi" và "Của bài lab này là bao nhiêu?" (STT mất từ) → bot hỏi lại |
| Người dùng ngắt lời | `ALLOW_INTERRUPTIONS=true`: bot dừng phát, nghe câu mới; transcript ghi `interrupted=true` | Có — phiên `110b0996`: bot đang đọc "Giảm giá trị VAD stop secs và…" thì người dùng nói "Thôi, điểm cộng tối đa bao nhiêu?"; bot dừng ngay, transcript ghi `interrupted=true`, sau đó trả lời đúng câu mới (10 điểm) |
| Provider lỗi 401/429/timeout | `voice-agent check --online` phát hiện trước khi chạy; lúc chạy Pipecat log lỗi, bot im lặng | Có — phiên `14d75237`: key LLM sai → proxy trả 401, Pipecat log `can no longer do its job`, bot chỉ nói câu chào. Proxy LLM thứ hai bị rate limit/timeout > 30 s → bot im lặng. `check --online` bắt được 401 trước khi chạy, nhưng không bắt được timeout (chỉ gọi `/models`) |
| Tiếng ồn hoặc tiếng nói nhỏ làm VAD bắt nhầm | Bot bỏ qua tiếng ồn, vẫn trả lời câu hỏi | Có, chưa đạt — phiên `27916d2f`: sau câu "làm nhóm tối đa mấy người", VAD báo người dùng bắt đầu nói 0.7–0.8 s sau mỗi lần LLM bắt đầu sinh, nên 4 câu trả lời bị huỷ trước khi phát; Pipecat log `Empty user turn left unanswered (too many in a row)` và bot im khoảng 60 s cho tới khi người dùng hỏi lại. Hướng sửa (chưa làm): tăng `start_secs`/`confidence` của Silero VAD trong `bot.py` hoặc dùng tai nghe |
| Người dùng im lặng lâu | Bot chờ, không tự nói (chưa làm bài nâng cao D) | Có — phiên `c0abf6f9`: im lặng khoảng 35 s sau câu giá vàng, bot không nói gì, kết nối vẫn giữ, câu tiếp theo ("ok") vẫn được trả lời bình thường |

## 6. Reproducibility

- Windows 11, Python 3.13.3, `pipecat-ai` 1.18.0, `anthropic` SDK 1.17.0.
- LLM `claude-sonnet-4-6` qua proxy tương thích Anthropic (đặt `ANTHROPIC_BASE_URL` trong
  `.env`); STT Deepgram `nova-2`, `LLM_MAX_TOKENS=150`; TTS Cartesia (sonic-3, voice `097283b8-f785-42e2-bbf0-83738e0be65a`).
- Lệnh: `python -m pip install -e ".[dev]"` → `voice-agent check --online` → `voice-agent run`
  → mở <http://localhost:7860/client>. Sau phiên: `voice-agent latency "logs/transcript-*.jsonl"`.
- Bench LLM ở 4b chạy từ máy cá nhân tới proxy; số tuyệt đối phụ thuộc mạng
  và tải của proxy.
