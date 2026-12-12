# Trợ giảng lab Day 26 — Voice Agent hỏi đáp

Nguồn: README.md, CHECKPOINTS.md, SUBMISSION.md, RUBRIC.md, RULES.md và docs/02-tuning.md của
repo lab Day 26 (Track 3, Multimodal 2). Agent chỉ trả lời về quy định, cách làm và cách nộp
bài lab này. Mỗi mục bắt đầu bằng "## Câu hỏi".

## Mục tiêu và yêu cầu của bài lab Day 26 voice agent là gì?
Lab yêu cầu xây một voice agent hỏi đáp bằng tiếng Việt chạy thời gian thực trên trình duyệt. Agent nghe người dùng nói, trả lời bằng giọng nói, chỉ dựa trên knowledge base qua tool search knowledge, từ chối lịch sự câu hỏi ngoài tài liệu, và tinh chỉnh được bằng file env mà không cần sửa code.

## Lab làm cá nhân hay làm nhóm mấy người, thời gian làm bài kéo dài bao lâu?
Lab làm cá nhân hoặc nhóm từ 2 đến 3 người, thời lượng 4 giờ, chia thành 5 checkpoint. Làm nhóm thì chỉ dùng một repo của trưởng nhóm và phải điền đủ file TEAM.

## Deadline nộp bài lab là khi nào?
Hạn nộp là 23 giờ 59 ngày làm lab, theo giờ Việt Nam. Coach có thể gia hạn tối đa 48 giờ. Bài nộp muộn xử lý theo quy định của coach và chương trình.

## Nộp bài lab ở đâu và nộp những gì?
Mỗi cá nhân tự nộp link repo lên LMS, kể cả khi làm nhóm. Cần có repo với CI xanh và một video demo dài 1 đến 2 phút, link video dán vào file report README.

## Đặt tên repo nộp bài như thế nào?
Fork repo đề bài rồi đổi tên. Bài cá nhân đặt là K5, lớp L3A hoặc L3B, Track3, Day26, họ tên không dấu, mã số sinh viên, rồi VoiceAgent, các phần nối bằng dấu gạch ngang. Bài nhóm thay họ tên và mã số bằng tên nhóm. Đặt sai tên bị trừ 5 điểm.

## Video demo cần quay những gì?
Video quay màn hình có tiếng, dài 1 đến 2 phút, có đủ ba tình huống: một câu trả lời đúng theo tài liệu, một câu ngoài phạm vi bị từ chối, và một lần ngắt lời bot. Tải lên Google Drive, để quyền ai có đường liên kết đều xem được.

## Cài đặt môi trường cho lab như thế nào?
Cần Python từ 3.11 đến 3.14, trình duyệt Chrome hoặc Edge có micro và một API key. Tạo môi trường ảo venv, cài bằng lệnh pip install chế độ editable kèm nhóm dev, rồi copy file env example thành file env và điền key thật.

## Khởi động voice agent và mở trang nào để nói chuyện thử?
Gõ lệnh voice agent run, sau đó mở trình duyệt vào địa chỉ localhost cổng 7860 đường dẫn client, bấm Connect, cho phép micro rồi nói thử. Transcript mỗi phiên được ghi vào thư mục logs.

## Kiểm tra API key còn dùng được và cấu hình bằng lệnh nào?
Dùng lệnh voice agent check để kiểm tra file env và knowledge base. Thêm cờ online để gọi thử API xác nhận key hợp lệ, lệnh này không tốn token.

## Bài lab có bao nhiêu checkpoint phải hoàn thành, các checkpoint CP1 đến CP5 gồm những gì?
CP1 cài đặt và chạy baseline trong 30 phút. CP2 chọn domain và viết knowledge base trong 60 phút. CP3 viết bộ đánh giá trong 40 phút. CP4 tuning trong 60 phút. CP5 đánh giá bằng giọng nói và nộp bài trong 50 phút.

## Knowledge base faq cần viết thế nào?
Thay file knowledge faq bằng tài liệu thật của một domain, tối thiểu 15 mục. Mỗi mục bắt đầu bằng hai dấu thăng và câu hỏi, bên dưới là câu trả lời. Nên viết heading chứa từ khoá người dùng hay nói vì tìm kiếm so khớp heading nặng hơn phần trả lời.

## Bộ câu hỏi đánh giá eval cần bao nhiêu câu?
File eval questions cần ít nhất 15 câu, trong đó ít nhất 3 câu ngoài phạm vi có expect bằng null. Câu hỏi nên diễn đạt khác heading như dùng từ đồng nghĩa, không dấu hoặc văn nói. Lệnh voice agent eval phải đạt từ 80 phần trăm trở lên.

## Tuning CP4 cần làm gì?
Thử ít nhất 3 cấu hình như VAD, model, giọng đọc hoặc max tokens, mỗi cấu hình hỏi cùng ít nhất 5 câu. Mỗi lần chỉ đổi một tham số, đo latency và chất lượng thật rồi ghi vào mục 4 của file ARCHITECTURE kèm kết luận chọn cấu hình nào.

## Đo độ trễ latency của voice agent như thế nào?
Latency là thời gian từ lúc người dùng ngừng nói đến lúc nghe tiếng đầu tiên của bot. Có thể bấm giờ hoặc đọc dòng TTFB của STT, LLM và TTS trong log terminal. Latency gồm thời gian chờ VAD, STT, LLM ra token đầu cùng tool call, TTS ra âm thanh đầu và mạng.

## Làm sao để giảm độ trễ khi bot phản hồi chậm?
Hai núm vặn hiệu quả nhất là VAD stop secs và LLM model. Giảm stop secs, chọn model nhỏ nhanh, giới hạn max tokens, giảm KB top k hoặc dùng STT streaming như Deepgram. Đổi lại stop secs quá nhỏ dễ cắt lời khi người dùng ngập ngừng.

## VAD stop secs nên đặt bao nhiêu?
VAD stop secs là thời gian im lặng để coi là người dùng đã nói xong, mặc định 0.2 giây theo khuyến nghị của Pipecat. Nhỏ thì phản hồi nhanh nhưng dễ cắt lời, lớn thì chậm nhưng tự nhiên hơn. Nên thử 0.2, 0.6 và 1.0 giây.

## Ngắt lời barge-in bật tắt thế nào?
Biến ALLOW INTERRUPTIONS bằng true cho phép người dùng nói chen ngang, bot dừng ngay để nghe. Nên dùng tai nghe vì bot có thể nghe tiếng loa của chính nó và tự ngắt. Đặt false thì mic bị bỏ qua khi bot đang nói, ổn định hơn ở nơi ồn.

## Bot trả lời chưa có thông tin dù câu có trong tài liệu thì sửa sao?
Chạy lệnh voice agent ask kèm câu hỏi để xem điểm của từng mục. Có thể hạ KB min score hoặc thêm từ khoá người dùng hay nói vào heading của mục đó.

## Gặp lỗi 401 hoặc 429 thì xử lý thế nào?
Lỗi 401 nghĩa là key sai hoặc bị từ chối, lỗi 429 là hết quota hoặc bị giới hạn. Kiểm tra lại key trong file env, không để giá trị mẫu, và kiểm tra key còn credit.

## Mở trang client nhưng không nghe thấy gì thì làm sao?
Hãy cho phép trình duyệt dùng micro và truy cập bằng localhost thay vì địa chỉ IP, vì WebRTC cần secure context. Nếu cài onnxruntime bị lỗi thì dùng Python từ 3.11 đến 3.13.

## Tiêu chí chấm điểm lab gồm những phần nào?
Thang 100 điểm: chạy end to end và demo đủ ba tình huống 25 điểm, grounding 25 điểm, tuning có số liệu 20 điểm, tài liệu ARCHITECTURE và EVALUATION 15 điểm, chất lượng repo với test CI xanh và không lộ secret 15 điểm.

## Điểm cộng bonus và bài nâng cao tính thế nào?
Làm ít nhất một bài trong thư mục docs advanced, có code, test mới và số liệu trước sau thì được cộng tối đa 10 điểm. Bonus dùng để bù điểm bị mất, tổng điểm cuối cùng không vượt quá 100.

## Lỡ commit hoặc đẩy API key, file env lên GitHub thì sao?
Commit API key hoặc file env bị 0 điểm mục chất lượng repo. Phải thu hồi key đó ngay ở trang của nhà cung cấp, chỉ xoá commit thôi là chưa đủ. Cũng không commit file ghi âm hay video.

## Có được dùng AI như ChatGPT hay Claude để làm lab không?
Được dùng công cụ AI để viết code và tài liệu nhưng phải khai báo công cụ nào, dùng cho phần nào trong file report README, và phải giải thích được mọi phần mình nộp. Số liệu latency, transcript và kết quả đánh giá phải đo thật, không được để AI tạo ra.

## Lệnh submission check kiểm tra những gì?
Lệnh voice agent submission check kiểm tra file ARCHITECTURE và EVALUATION không còn chữ TODO, knowledge base có ít nhất 15 mục, eval có ít nhất 15 câu và 3 câu ngoài phạm vi, retrieval đạt 80 phần trăm, report có link video Google Drive và file env không bị commit.
