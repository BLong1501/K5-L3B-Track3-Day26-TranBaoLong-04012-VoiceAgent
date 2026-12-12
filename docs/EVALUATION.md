# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 100% (23/23)
```

(23 câu: 22 câu ban đầu + câu "phải hoàn thành bao nhiêu checkpoint" thêm sau lỗi #6 ở mục 4.)

Trước / sau khi chỉnh heading của `knowledge/faq.md` (cùng 22 câu eval, `KB_MIN_SCORE=0.2`):

| Phiên bản KB | Accuracy | Câu sai |
| --- | ---: | --- |
| Heading ban đầu | 73% (16/22) | "bài lab hôm nay yêu cầu làm cái gì", "làm nhóm được tối đa mấy người", "khởi động agent rồi vào trang nào để nói chuyện", "kiem tra key con dung duoc khong", "bot phản hồi chậm quá…", "lỡ đẩy key lên github…" |
| Thêm từ khoá văn nói vào heading ("yêu cầu", "mấy người", "khởi động", "còn dùng được", "bot phản hồi chậm", "đẩy … lên GitHub") | 100% (22/22) | — |

## 2. Kết quả bằng giọng nói

### Phiên 1 — hỏi tự do (`logs/transcript-3bd85479.jsonl`, 2026-12-12, cấu hình baseline)

Claude `claude-sonnet-4-6` (proxy) + Deepgram `nova-3` + Cartesia sonic-3 giọng "Ngoc",
`VAD_STOP_SECS=0.2`. Prompt **trước** khi thêm quy tắc "không dùng ngày giờ trong ngữ cảnh".
Cột "STT nghe được" và "Bot trả lời" lấy nguyên từ transcript; "/" = STT tách thành nhiều đoạn.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | Bây giờ là mấy giờ rồi | "Bây giờ" / "bây giờ rồi." | Hỏi lại vì chưa rõ ý | — | VAD 0.2 s cắt câu khi ngập ngừng |
| 2 | Bây giờ là mấy giờ rồi | "Bây giờ là mấy giờ rồi." | "15 giờ 45 phút, thứ Bảy 12/12/2026" | ✗ ngoài phạm vi, không từ chối | Không gọi tool; lấy giờ từ ngữ cảnh do proxy chèn (sai múi giờ) |
| 3 | Hình như bạn dùng sai múi giờ, tôi ở GMT+7 | "…sai lệch cùi đục không?" / "Tôi là" / "GMT cộng bảy." | "21 giờ 45 tối thứ Bảy" | ✗ ngoài phạm vi | STT nghe "múi giờ" thành "lệch cùi đục" |
| 4 | Giờ này tôi nên học bài không? | đúng | "Còn sức thì học được", gợi ý hỏi về lab | ✗ không từ chối | Câu xã giao, vẫn dùng giờ từ ngữ cảnh |
| 5 | Lab Day 26 trình bày nội dung gì? | "Lab đây hai sáu trình bày…" | Xây voice agent hỏi đáp tiếng Việt thời gian thực | ✓ | Tool 0.52; STT "Day" → "đây" nhưng vẫn đúng |
| 6 | Bạn có giải được toán học không? | đúng | "Xin lỗi, mình chưa có thông tin này…" | ✓ từ chối | Tool `found=false` |
| 7 | Đọc cho tôi nội dung code tôi cần làm? | "Bạn có thể" / "đọc cho tôi nội dung" / "của code" / "tôi cần làm không?" | Mục tiêu lab: STT, tool, cấu hình qua env | ✓ | Tool 0.205, sát ngưỡng `KB_MIN_SCORE` |
| 8 | Tôi cần đặt bao nhiêu câu hỏi? | đúng | Eval ≥ 15 câu, ≥ 3 ngoài phạm vi, ≥ 80% | ✓ | Tool 0.35 |
| 9 | Tôi đã hoàn thành bao nhiêu câu? | đúng | Không truy cập được file của bạn | ✓ không bịa | |
| 10 | Bạn có nhớ cuộc trò chuyện không? | đúng | Có, nhớ trong phiên | — | Câu về hội thoại, không cần tool |
| 11 | Câu hỏi đầu tiên tôi hỏi là gì? | "Thế câu hỏi đầu tiên…" / "Trong cuộc trò chuyện này là gì?" | "Bây giờ là mấy giờ rồi." | — | Đúng theo lịch sử |
| 12 | Tôi đã hỏi bao nhiêu câu? | đúng | "8 câu" | — | Ước lượng từ lịch sử |
| 13 | Bao nhiêu câu ngoài phạm vi? | "Bao nhiêu câu mà ngoại lệ?" | 2 câu (giờ, toán) | — | |
| 14 | Bạn nói tiếng Anh được không? | đúng | Được, nhưng cấu hình trả lời tiếng Việt | — | |
| 15 | (Thời gian) của bài lab này là bao nhiêu? | "Lab." / "Của bài lab này là bao nhiêu?" | Hỏi lại: điểm, thời gian hay yêu cầu? | ✓ hỏi lại | STT mất từ "thời gian" |
| 16 | Thời gian của bài lab này là bao nhiêu? | đúng | "Chưa tìm thấy thông tin về thời gian" | ✗ (tài liệu ghi 4 giờ) | Retrieval trượt, tool chỉ trả mục "Mục tiêu" — **đã sửa** heading |
| 17 | File MD có ghi hạn bài lab mà | "Thì như trong" / "file MD nó có ghi hạn bài lab mà." | 23h59 ngày làm lab, gia hạn tối đa 48 giờ | ✓ | Tool 0.45 |
| 18 | Bài lab làm nhóm hay cá nhân? | "Cái bài lắp này…" | Cá nhân hoặc nhóm 2–3 người, một repo, điền TEAM | ✓ | Tool 0.51; STT "lab" → "lắp" |
| 19 | Tôi đã điền tên vào báo cáo chưa? | đúng | Không truy cập được file | ✓ không bịa | |
| 20 | Tôi đã hỏi đủ câu hỏi chưa? | đúng | Eval cần ≥ 15 câu, lưu trong file eval | ✓ | |
| 21 | Tôi nên ăn bây giờ không? | "Tôi nên ăn vào" / "bây giờ không?" | "Đã 21 giờ 51…", chỉ hỗ trợ về lab | ~ từ chối nhưng vẫn nói giờ | Dùng giờ từ ngữ cảnh |
| 22 | Bài lab này có khó không? | "Tôi" / "muốn biết rằng là bài lab này có khó không?" | Tài liệu không nói độ khó; có 5 checkpoint, 4 giờ | ✓ không bịa | Tool 0.70 |

Kiểm tra lại sau khi sửa (text, cùng câu chữ STT, prompt + heading mới): #2, #21 và "giá vàng"
→ từ chối đúng; #16 → "thời lượng 4 giờ, chia thành 5 checkpoint"; deadline → đúng (5/5).

## 3. Tổng hợp

Phiên 1 (22 lượt người dùng, 23 lượt có đo latency):

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (câu về bài lab: #5, 7, 8, 16, 17, 18, 22) | 6 / 7 |
| Từ chối đúng (ngoài phạm vi: #2, 3, 4, 6, 21) | 1 / 5 (thêm #21 từ chối một phần) |
| Câu bịa thông tin | 0 thông tin bài lab bị bịa; 4 lượt (#2, 3, 4, 21) dùng giờ hệ thống từ ngữ cảnh proxy thay vì từ chối |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 0 làm sai câu trả lời; 4 lỗi nhận dạng (#3, 5, 15, 18), #15 phải hỏi lại |
| Latency trung bình (s) | 3.88 (p50 3.98, p90 5.73, chậm nhất 6.66; 23 lượt) |

## 4. Phân tích lỗi

1. **LLM bỏ qua tool (prompt / model).** Đo text-only qua proxy: `claude-haiku-4-5` và
   `claude-haiku-5-5` chỉ gọi `search_knowledge` 1/6 câu, tự trả lời "chưa có thông tin" cho câu
   có trong tài liệu (vd. "mấy giờ thì hết hạn nộp bài"). Đã sửa: thêm quy tắc "không bao giờ từ
   chối khi chưa gọi tool", persona nêu rõ phạm vi bài lab, và chọn `claude-sonnet-4-6` (6/6 gọi
   tool). Số liệu chi tiết: `ARCHITECTURE.md` mục 4b.
2. **Retrieval trượt với văn nói (retrieval).** Tìm kiếm từ khoá không hiểu đồng nghĩa: "bot phản
   hồi chậm" không khớp "độ trễ", "đẩy key lên github" không khớp "commit". Đã sửa bằng heading
   chứa từ người dùng hay nói (73% → 100%). Đề xuất lâu dài: retrieval bằng embedding (bài nâng
   cao A).
3. **Bot đọc giờ hệ thống thay vì từ chối (prompt).** Phiên 1, #2–4 và #21: proxy chèn ngày giờ
   vào ngữ cảnh, LLM trả lời "15 giờ 45" mà không gọi tool. Đã sửa: prompt cấm dùng thông tin
   ngoài kết quả tool, kể cả ngày giờ trong ngữ cảnh; kiểm tra lại text: "mấy giờ rồi", "nên ăn bây giờ", "giá vàng" đều bị từ chối (3/3).
4. **Retrieval trượt "thời gian của bài lab" (retrieval).** Phiên 1, #16: heading ghi "kéo dài
   bao lâu" nên query "thời gian" chỉ khớp mục "Mục tiêu" (0.55), bot nói không có thông tin
   dù tài liệu ghi 4 giờ. Đã sửa heading thành "…thời gian làm bài kéo dài bao lâu?" (giờ là top 1,
   0.58); eval vẫn 22/22.
5. **VAD cắt câu và STT nhận sai (STT / VAD).** 8/22 lượt bị tách thành nhiều đoạn khi người nói
   ngập ngừng (`VAD_STOP_SECS=0.2`), #1 bot trả lời câu cụt. Deepgram nghe "Day" → "đây", "lab" →
   "lắp", "múi giờ" → "lệch cùi đục". LLM vẫn hiểu đúng ý ở #5 và #18. Đề xuất: thử
   `VAD_STOP_SECS=0.6` và `STT_MODEL=nova-2` (test TTS→STT cho thấy nova-2 chép đúng "23 giờ 59"
   hơn nova-3). Đã thử ở tuning 4a: `nova-2` (phiên `27916d2f`) chép đúng nguyên văn các câu
   mà `nova-3` nghe sai ("Mày giơ hết hạn nộp bay", "Bọt phản hồi trầm quà" ở phiên `110b0996`),
   nên cấu hình chốt dùng `nova-2`.
6. **Retrieval trượt "bao nhiêu checkpoint" và bot khẳng định ngược tài liệu (retrieval +
   prompt).** Phiên tuning `c0abf6f9`: LLM viết query "checkpoint chấm điểm bài lab Day 26 Voice
   Agent", các từ chung "lab Day 26 voice agent" kéo mục "Mục tiêu" lên top 1, mục checkpoint chỉ
   được 0.13 (dưới `KB_MIN_SCORE`); bot nói "bài không chia checkpoint" trong khi tài liệu ghi 5.
   Cùng phiên: 1 lượt bot đọc chữ thừa "answer for user question" trước khi gọi tool, và câu "giá
   nhà ở Cầu Giấy" bị hỏi lại 2 lần thay vì từ chối. Đã sửa: heading thêm "bao nhiêu checkpoint
   phải hoàn thành", mô tả tham số `query` cấm thêm từ chung không có trong câu hỏi, prompt cấm nói
   trước khi gọi tool, cấm khẳng định điều tài liệu không nói, và yêu cầu từ chối câu rõ nghĩa
   ngoài phạm vi. Kiểm tra lại bằng giọng nói ở phiên `110b0996`: 6/6 câu về lab đúng (có câu
   checkpoint), 8/8 lượt gọi tool, câu giá nhà từ chối đúng.
7. **Tiếng ồn làm bot im (VAD).** Phiên `27916d2f`: VAD báo người dùng nói ngay sau mỗi lần LLM bắt
   đầu sinh, 4 câu trả lời bị huỷ, Pipecat bỏ lượt (`Empty user turn left unanswered`), bot im
   khoảng 60 s. Chưa sửa; hướng sửa là tăng ngưỡng Silero VAD hoặc dùng tai nghe khi demo.

## 5. Bài nâng cao C — đo latency tự động

- `src/voice_agent/bot.py` gắn `UserBotLatencyObserver` của Pipecat; mỗi lượt ghi
  `{"role": "latency", "latency_s": ...}` vào transcript và log phân rã (VAD / STT / LLM / TTS).
- `src/voice_agent/latency.py` + lệnh `voice-agent latency "logs/transcript-*.jsonl"` in số lượt,
  trung bình, p50, p90 và lượt chậm nhất. Test: `tests/test_latency.py`.
- Trước: phải bấm giờ tay hoặc đọc từng dòng `TTFB` trong terminal. Sau: một lệnh cho cả phiên:

```text
$ voice-agent latency logs/transcript-3bd85479.jsonl
Files: 1 | Số lượt: 23
Latency trung bình: 3.88s | p50: 3.98s | p90: 5.73s
Chậm nhất: 6.66s
```

- TTFB từng service trong phiên 1 (log Pipecat): Deepgram STT 0.50–0.96 s (một lần 2.04 s),
  Claude LLM 0.9–3.3 s mỗi lần gọi (lượt có tool gọi LLM 2 lần), Cartesia TTS 0.22–0.42 s.
  LLM chiếm phần lớn latency.
