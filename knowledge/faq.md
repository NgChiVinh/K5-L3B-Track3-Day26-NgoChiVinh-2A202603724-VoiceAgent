# Quy định làm bài và nộp bài lab Day 26 Voice Agent, chương trình AI20k

Nguồn: tài liệu chính thức của đề bài trong repo này, gồm README.md, RULES.md, RUBRIC.md,
SUBMISSION.md và CHECKPOINTS.md (VinUni-AI20k, khoá K5, Track 3, Day 26).
Mỗi mục chỉ chứa thông tin có trong các tài liệu đó; câu chữ được viết lại để đọc thành tiếng.

## Làm lab một mình cá nhân hay bắt buộc làm theo nhóm?
Bạn được chọn làm cá nhân hoặc làm nhóm từ 2 đến 3 người. Dù làm nhóm, mỗi thành viên vẫn phải tự nộp link repo lên LMS.

## Hạn chót nộp bài lab là khi nào?
Hạn chót là 23 giờ 59 phút ngày làm lab, theo giờ Việt Nam. Coach có thể gia hạn thêm tối đa 48 giờ.

## Nộp bài muộn, trễ hạn thì bị xử lý thế nào?
Bài nộp sau hạn chót, kể cả sau thời gian đã được gia hạn, sẽ được xử lý theo quy định của coach và của chương trình.

## Nộp link repo bài làm lên đâu và ai phải nộp?
Mỗi cá nhân tự nộp link repo GitHub lên LMS, kể cả khi làm nhóm. Các thành viên cùng nhóm nộp cùng một link. Ai không nộp trên LMS thì bị tính là chưa nộp bài.

## Đặt tên repo GitHub như thế nào cho đúng?
Fork repo đề bài rồi đổi tên. Bài cá nhân đặt theo mẫu K5, lớp L3A hoặc L3B, Track3, Day26, họ tên, mã số sinh viên, rồi VoiceAgent. Bài nhóm thay họ tên và mã số bằng tên nhóm. Họ tên viết không dấu, không khoảng trắng, các phần ngăn cách bằng dấu gạch ngang.

## Đặt sai tên repo có bị trừ điểm không?
Có. Đặt sai tên repo bị trừ 5 điểm.

## Video demo cần quay những gì?
Video dài từ 1 đến 2 phút, quay màn hình có tiếng, gồm đủ ba tình huống: một câu hỏi được trả lời đúng theo tài liệu, một câu ngoài phạm vi bị từ chối, và một lần người dùng ngắt lời bot.

## Nộp video demo ở đâu?
Tải video lên Google Drive, đặt quyền bất kỳ ai có đường liên kết đều xem được, rồi dán link vào file report README. Không commit file video hay file ghi âm vào repo. Không có link video hoặc link không mở được thì mục demo end to end bị 0 điểm.

## Có được dùng ChatGPT hay công cụ AI để làm bài không?
Được dùng công cụ AI như ChatGPT, Copilot hay Claude để viết code và tài liệu. Bạn phải khai báo đã dùng công cụ nào cho phần nào trong mục khai báo sử dụng AI của báo cáo, và phải giải thích được mọi phần mình nộp.

## Số liệu latency và transcript có được để AI tạo ra không?
Không. Số liệu latency, transcript và kết quả đánh giá phải đo thật. Số liệu hoặc transcript bịa đặt sẽ bị 0 điểm ở các mục dùng số liệu đó.

## Có được chép bài hay knowledge base của nhóm khác không?
Được trao đổi ý tưởng và cách gỡ lỗi với nhau. Không được chép knowledge base, bộ câu hỏi đánh giá, số liệu, tài liệu hay video của người khác hoặc nhóm khác. Bài mẫu trong thư mục examples chỉ để tham khảo, không được nộp lại.

## Lỡ commit API key lên GitHub thì phải làm sao?
Thu hồi key đó ngay trên trang của nhà cung cấp, vì chỉ xoá commit là chưa đủ. Commit API key hoặc file env sẽ bị 0 điểm mục chất lượng repo.

## Những file nào không được commit vào repo?
Không commit file env, API key, file ghi âm và video. API key chỉ để trong file env. Transcript chỉ đưa trích đoạn vào tài liệu đánh giá và phải xoá thông tin cá nhân trước.

## Bài lab được chấm điểm theo tiêu chí nào?
Thang điểm 100 gồm: chạy được end to end và demo đủ ba tình huống 25 điểm, grounding trả lời đúng tài liệu 25 điểm, tuning có số liệu 20 điểm, tài liệu kiến trúc và đánh giá 15 điểm, chất lượng repo 15 điểm.

## Điểm cộng bonus được tính thế nào?
Làm ít nhất một bài nâng cao, có code, test mới và số liệu trước sau, thì được cộng tối đa 10 điểm. Bonus dùng để bù điểm bị mất, tổng điểm cuối cùng không quá 100.

## Buổi lab kéo dài mấy tiếng và gồm những checkpoint nào?
Lab kéo dài 4 giờ với 5 checkpoint: chạy baseline 30 phút, chọn domain và viết knowledge base 60 phút, viết bộ đánh giá 40 phút, tuning 60 phút, đánh giá bằng giọng nói và nộp bài 50 phút.

## Knowledge base hay tài liệu kiến thức cần tối thiểu bao nhiêu mục?
Knowledge base phải có ít nhất 15 mục, lấy từ tài liệu thật của một domain như quy chế học vụ, FAQ sản phẩm hay hướng dẫn thủ tục. Bạn cũng đổi tên, persona và câu chào của agent cho hợp domain.

## Bộ câu hỏi đánh giá eval cần bao nhiêu câu?
Cần ít nhất 15 câu, trong đó ít nhất 3 câu ngoài phạm vi tài liệu. Câu hỏi nên diễn đạt khác heading, ví dụ dùng từ đồng nghĩa, viết không dấu hoặc văn nói. Độ chính xác retrieval phải đạt từ 80 phần trăm trở lên.

## Phần tuning cần thử bao nhiêu cấu hình?
Thử ít nhất 3 cấu hình, ví dụ đổi VAD, model, giọng đọc hay số token tối đa. Mỗi cấu hình hỏi cùng ít nhất 5 câu, đo latency và chất lượng, rồi ghi bảng kết quả và kết luận vào mục 4 của tài liệu kiến trúc.

## Trước khi nộp cần chạy lệnh kiểm tra gì?
Chạy ruff check, pytest và voice agent submission check. Lệnh submission check kiểm tra tài liệu không còn chỗ chưa điền, knowledge base đủ 15 mục, eval đủ 15 câu với 3 câu ngoài phạm vi, retrieval đạt 80 phần trăm, có link video Google Drive và file env không bị commit.

## Làm nhóm thì cần điền thêm gì?
Bài nhóm chỉ dùng một repo của trưởng nhóm và phải điền đủ file TEAM. Mỗi thành viên ghi rõ phần việc mình đã làm, commit hoặc file chính và điều học được.

## Cần chuẩn bị gì để cài đặt và chạy lab?
Cần Python phiên bản 3.11 đến 3.14, trình duyệt Chrome hoặc Edge có micro, và một OpenAI API key. Cài xong thì chạy voice agent run rồi mở trang localhost cổng 7860 để nói chuyện với bot.

## Bot hay cắt ngang khi mình đang ngập ngừng thì chỉnh gì?
Tăng dần biến VAD stop secs từ mặc định 0.2 giây, thử khoảng 0.6 đến 1 giây. Giá trị lớn hơn giúp bot chờ lâu hơn trước khi coi là bạn đã nói xong, đổi lại phản hồi chậm hơn.
