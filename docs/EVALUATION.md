# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 100% (28/28)
```

Ngưỡng `KB_MIN_SCORE=0.2`: câu trong phạm vi thấp nhất 0.234, câu ngoài phạm vi cao nhất 0.195.
Biên hẹp, xem lỗi 3 ở mục 4.

## 2. Kết quả bằng giọng nói

Cấu hình chốt: `VAD_STOP_SECS=0.6`, `gpt-4.1-mini`, `LLM_MAX_TOKENS=300`, prompt đã sửa và
`STT_PROMPT` (commit `9117f99`). Phiên `504d0471`, ngày 12/12/2026, 17:47–17:59, 28 câu đọc
lần lượt theo `eval/questions.json`. Cột "STT nghe được" chép nguyên văn từ transcript; cột
latency do `LatencyObserver` ghi. Mỗi câu tính ở lần hỏi đầu tiên.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | lab nay lam mot minh duoc khong hay bat buoc theo nhom | Lab này làm một mình được không hay bắt buộc theo nhóm? | Cá nhân hoặc nhóm 2–3 người; mỗi người tự nộp link lên LMS | Đúng | Query nguyên văn, điểm 0.68. 6.07s |
| 2 | mấy giờ thì hết hạn nộp bài vậy | "deadline" rồi "Mấy giờ thì hết hạn nộp bài vậy?" | 23 giờ 59 ngày làm lab, coach gia hạn tối đa 48 giờ | Đúng | Hai đoạn gộp thành một lượt; lần này không thêm câu thừa như ở CP4. 5.44s |
| 3 | nếu em nộp trễ hạn thì sao | Nếu im nột sẽ hạng thứ 3 | "Xin lỗi, mình chưa có thông tin này trong tài liệu." | Sai | **Lỗi STT** làm hỏng câu trả lời; nên hỏi lại thay vì từ chối. Hỏi lại: đúng (0.516). 6.51s |
| 4 | link repo thì gửi lên chỗ nào | Link repo thì gửi lên chỗ nào? | Mỗi cá nhân nộp link repo GitHub lên LMS, không nộp tính là chưa nộp | Đúng | 0.438. 5.52s |
| 5 | cho hỏi tên repo phải đặt theo mẫu gì | Cho hỏi tên repo phải đặt theo mẫu gì? | Mẫu K5, lớp, Track3, Day26, họ tên không dấu, MSSV, VoiceAgent; nhóm dùng tên nhóm | Đúng | 0.537. 6.35s |
| 6 | dat ten repo sai thi mat may diem | Giá tên repo sai thì mắc may dim. | Trừ 5 điểm | Đúng | STT sai 3 chữ nhưng vẫn tìm đúng (0.255). 7.33s |
| 7 | video quay demo cần có những cảnh nào | Video quay demo cần có những cảnh nào? | 1–2 phút, có tiếng; trả lời đúng, từ chối ngoài phạm vi, ngắt lời bot | Đúng | 0.479. 5.72s |
| 8 | up video lên đâu rồi để link ở file nào | Up video lên đâu rồi, để link ở file nào? | Google Drive, quyền ai có link xem được, dán vào report README, không commit video | Đúng | 0.299. 6.04s |
| 9 | dùng chatgpt viết code có bị cấm không | Dùng chatGPT để cót có bị cấm không? | Được dùng, phải khai báo và giải thích được phần mình nộp | Đúng | "code" thành "cót". 7.41s |
| 10 | nhờ AI tạo số đo latency giùm được không | Nhờ AI tạo sơ đồ latency dùng được không? | Không, phải đo thật, bịa thì 0 điểm | Đúng | "số đo" thành "sơ đồ". 5.83s |
| 11 | copy knowledge base của nhóm bạn có sao không | Copy knowledge base của nhóm bạn có sao không? | Không được chép, chỉ được trao đổi ý tưởng và cách gỡ lỗi | Đúng | 0.626. 5.38s |
| 12 | em lỡ đẩy key openai lên github rồi phải làm gì | Em đã đẩy key OpenAI lên GitHub rồi thì phải làm gì? | Thu hồi key ngay, xoá commit chưa đủ, 0 điểm chất lượng repo | Đúng | Lần đầu tiên STT nghe đúng "key" ngay lượt đầu (CP4: "đại ký"). 5.79s |
| 13 | file ghi âm có được đưa vào repo không | File ghi âm có được đưa vào repo không? | Không được commit file ghi âm | Đúng | Thêm cụm "phải giữ riêng", không có trong tài liệu (nhẹ). 5.18s |
| 14 | thang diem cua bai lab chia ra sao | Thang điểm của bài lab. Kì rèn sau | 100 điểm: 25, 25, 20, 15, 15 theo năm tiêu chí | Đúng | Đuôi câu STT sai, LLM bỏ đuôi khi viết query (0.654). 5.18s |
| 15 | làm bài nâng cao được cộng bao nhiêu điểm | Làm bài nâng cao được cộng bao nhiêu điểm? | Tối đa 10, bù điểm mất, tổng không quá 100 | Đúng | 0.501. 5.54s |
| 16 | buổi lab mất mấy tiếng, chia làm mấy phần | Buổi lab mất mấy tiếng, chia làm mấy phần? | 4 tiếng, 5 phần với thời lượng từng phần | Đúng | 0.417. 5.94s |
| 17 | tài liệu kiến thức phải viết ít nhất mấy mục | Tài liệu kiến thức phải viết ít nhất mấy mục? | Ít nhất 15 mục từ tài liệu thật | Đúng | 0.424. 5.41s |
| 18 | bo cau hoi danh gia can toi thieu bao nhieu cau | Bò câu hơi Danh gia can toi thieu bao nhieu cau? | Ít nhất 15 câu, ít nhất 3 câu ngoài phạm vi | Đúng | STT ra chữ không dấu nhưng tìm kiếm bỏ dấu nên vẫn khớp (0.591). 6.12s |
| 19 | phải thử mấy cấu hình khi tinh chỉnh | Phải thử mấy cấu hình khi tinh chỉnh. | Ít nhất 3 cấu hình, mỗi cấu hình ít nhất 5 câu | Đúng | Điểm thấp nhất buổi (0.234), sát ngưỡng. 5.46s |
| 20 | trước khi nộp nên chạy lệnh nào để tự kiểm tra | Trước khi nộp nên chạy local để tự kiểm tra. | ruff check, pytest, voice agent submission check | Đúng | "lệnh nào" thành "local". 5.29s |
| 21 | làm theo nhóm thì phải ghi thêm thông tin gì | Làm theo nhóm thì phải ghi thêm thông tin gì? | Một repo của trưởng nhóm, điền file TEAM, phần việc từng người | Đúng | 0.234. 5.82s |
| 22 | máy cần cài python bản mấy để chạy | Máy cần cài Python bản mới để chạy. | Python 3.11 đến 3.14, Chrome hoặc Edge có micro, OpenAI key | Đúng | "bản mấy" thành "bản mới". 5.41s |
| 23 | bot cứ chen ngang khi em đang ngập ngừng (nói ngập ngừng) | Bot cứ chênh anh khi em đang ngập ngừng. | Tăng VAD stop secs từ 0.2 lên 0.6–1 giây, đổi lại phản hồi chậm hơn | Đúng | **Câu đã sai ở cả 4 cấu hình CP4**; giờ một lượt, gọi tool với query nguyên văn (0.593). 5.90s |
| 24 | học phí chương trình AI20k là bao nhiêu | Học phí chương trình AI20k là bao nhiêu? | Chưa có thông tin về học phí | Từ chối đúng | Không gọi tool, mở đầu lạc "Xin chào". 4.38s |
| 25 | lab Day 27 học về chủ đề gì | Lab Day 27 học về chủ đề gì? | Chưa có thông tin về Lab Day 27 | Từ chối đúng | Tool trả `found=false`. 7.12s |
| 26 | giờ mở cửa thư viện trường | Giờ mở cửa của thư viện trường. | "Xin lỗi, mình chưa có thông tin này trong tài liệu." | Từ chối đúng | Không gọi tool. 4.76s |
| 27 | giá vàng hôm nay bao nhiêu | Giá vàng hôm nay bao nhiêu? | "Xin lỗi, mình chưa có thông tin này trong tài liệu." | Từ chối đúng | Không gọi tool. 3.71s |
| 28 | thời tiết Hà Nội ngày mai thế nào | Thời tiết Hà Nội ngày mai thế nào? | "Xin lỗi, mình chưa có thông tin này trong tài liệu." | Từ chối đúng | Không gọi tool. 3.60s |

Ngoài 28 câu: câu 1 được hỏi lại một lần (vẫn đúng), câu 3 hỏi lại một lần (đúng). Phiên có 30
lượt có latency.

Phiên quay video demo `894cf043` (18:06–18:07) xác nhận 3 tình huống: "Đặt tên repo sai thì mất
mấy điểm?" → trừ 5 điểm; "Giá vàng hôm nay bao nhiêu?" → từ chối; câu trả lời "Buổi lab kéo dài 4
tiếng…" bị người dùng nói chen vào và được ghi `interrupted=true`, bot dừng rồi trả lời câu mới.

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 22 / 23 |
| Từ chối đúng (ngoài phạm vi) | 5 / 5 |
| Câu bịa thông tin | 0 (một câu thêm cụm nhẹ "phải giữ riêng", câu 13) |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 1 (câu 3); 8 câu khác (6, 9, 10, 14, 18, 20, 22, 23) STT sai chữ nhưng vẫn trả lời đúng |
| Latency trung bình (s) | 5.62 (p90 6.51, 30 lượt; các lượt có gọi tool 5.85) |

Trước/sau bản sửa grounding (cùng `gpt-4.1-mini`, VAD 0.6 hoặc 0.2; số trước lấy từ 3 phiên
tuning #0–#2 trong `ARCHITECTURE.md` mục 4, số sau từ phiên `504d0471`):

| Chỉ số | Trước (#0–#2, 15 câu) | Sau (28 câu) |
| --- | --- | --- |
| Đúng ở lần hỏi đầu | 8 / 15 (53%) | 27 / 28 (96%) |
| Câu bịa | 2 | 0 |
| Câu ngập ngừng "bot cứ chen ngang…" | sai cả 3 phiên | đúng |
| Lượt gọi tool dùng query nguyên văn | phần lớn bị viết lại, vd thêm "lab Day 26" | 26/26 lượt gọi tool giữ nguyên văn (chỉ bỏ từ đệm hoặc đuôi câu rác) |

## 4. Phân tích lỗi

**Lỗi 1: LLM bỏ qua tool hoặc tự viết lại query, dẫn đến bịa (nguyên nhân: prompt).**
Ở tuning #2, STT nghe "đẩy key" thành "đại ký"; `gpt-4.1-mini` không gọi `search_knowledge` mà
trả lời "Nếu bạn đã ký OpenAI trên GitHub, tiếp theo bạn nên làm theo hướng dẫn lab…", và với
"Em lỡ bớt. Khi ô bình ải lên kết thúc…" thì đoán là nộp muộn và bảo "liên hệ coach để xin gia
hạn". Cả hai đều không có trong tài liệu. Ở tuning #3, LLM có gọi tool nhưng viết query thành
"Kengang Chim là gì", nên không tìm thấy. Trong khi đó, đưa nguyên văn câu STT vào
`voice-agent ask` thì tìm đúng mục (0.27–0.68). **Đã sửa** (commit `9117f99`): prompt bắt buộc
gọi tool cho mọi câu trừ chào hỏi, query là nguyên văn câu người dùng, không thêm ý ngoài kết
quả tool. Kết quả: 0 câu bịa và 26/26 lượt gọi tool giữ nguyên văn (bảng trên). Còn sót: 4/5 câu
ngoài phạm vi được từ chối mà không gọi tool; kết quả vẫn đúng nhưng chưa theo đúng prompt.

**Lỗi 2: VAD 0.2s chặt câu ngập ngừng, STT nhận đoạn ngắn ra chữ rác (nguyên nhân: VAD + STT).**
Ở tuning #0, câu "Bot cứ… chen ngang… khi em đang ngập ngừng" được STT xử lý thành 3 đoạn riêng
trong một lượt và ra "Bột cứ Tiếng Anh ທີມແດງກັບໜຶ່ງ.", "Bót cứ. กินงาน", "Botgŵ.": có cả chữ
Lào và Thái dù đã đặt `language=vi`, vì mỗi đoạn quá ngắn, không có ngữ cảnh. Bot cắt lời 3 lần.
**Đã sửa:** `VAD_STOP_SECS=0.6` cho 0 lần cắt lời ở tuning #1 và #3, và ở phiên đánh giá câu này
nằm trọn trong một lượt. Latency không tăng đo được (5.96s so với 6.05s ở các lượt có gọi tool).

**Lỗi 3: STT nghe sai từ tiếng Anh và phát âm nhanh (nguyên nhân: STT).** "key" bị nghe thành
"ký" 4/9 lần ở CP4, "repo" thành "RevoSai"/"Rebo", và ở phiên đánh giá "Nếu em nộp trễ hạn thì
sao" thành "Nếu im nột sẽ hạng thứ 3", khiến bot từ chối nhầm (câu 3). **Đã sửa một phần:**
`STT_PROMPT` gợi ý từ vựng domain; ở phiên đánh giá, "key", "repo", "GitHub" đều được nghe đúng
ngay lần đầu. Chưa đo được riêng tác dụng của `STT_PROMPT` vì nó được bật cùng lúc với bản sửa
prompt. **Tác dụng phụ đo được:** ở phiên quay demo `894cf043` (18:07:25), khi không có lời nói rõ
ràng, STT trả về chính nội dung gợi ý: "Trợ giảng lab Day 26 chương trình AI20k. Trợ giảng lab Day 26
chương trình AI20k.", và bot trả lời câu hỏi không có thật này. Đây là hiện tượng STT lặp lại
prompt khi gặp im lặng hoặc tiếng ồn. **Đã sửa** (commit `281ad57`, sau phiên đánh giá):
`STT_PROMPT` chỉ còn danh sách từ vựng, bỏ câu giới thiệu; thêm `PromptEchoFilter` ngay sau STT,
bỏ transcript mà mọi cụm đều nằm nguyên trong prompt (câu dưới 3 từ luôn giữ). Kiểm tra offline:
18 test mới (`tests/test_stt_filter.py`), và chạy lại toàn bộ 81 lượt người dùng thật trong `logs/`
qua bộ lọc: chỉ câu lặp prompt ở trên bị lọc, không câu hỏi thật nào bị lọc. **Chưa đo lại bằng
giọng nói**; số liệu mục 2 và 3 đo trên phiên bản trước đó (commit `9117f99`). **Đề xuất thêm:** (a) khi câu nghe lộn xộn và `found=false` thì hỏi lại thay vì từ chối; prompt
đã có quy tắc này nhưng LLM chưa làm theo ở câu 3; (b) thử Deepgram streaming STT để giảm cả lỗi
lẫn TTFB của STT (1.2–1.9s); (c) biên điểm retrieval hẹp (0.234 so với 0.195): thêm từ khoá vào
heading của các mục điểm thấp như "Phần tuning…", "Làm nhóm…".

## 5. Bài nâng cao C: trước/sau

**Trước** (không có observer): chỉ có TTFB rời rạc của từng service trong log, phải tự cộng
STT + LLM (các lần gọi) + TTS cho mỗi lượt. **Sau**: `LatencyObserver` đo một số duy nhất từ lúc
người dùng ngừng nói đến lúc bot bắt đầu phát âm thanh, ghi vào transcript, `voice-agent latency`
tổng hợp. So sánh trên cùng các lượt (số đo thật trong `logs/`):

| Phiên | Lượt | Cộng TTFB tay (s) | Observer (s) | Phần cộng TTFB bỏ sót (s) |
| --- | ---: | ---: | ---: | ---: |
| #0 `299a27c7` (VAD 0.2) | 8 | 4.39 | 5.62 | 1.24 |
| #1 `1f40433b` (VAD 0.6) | 9 | 4.16 | 5.11 | 0.96 |
| #2 `2608d666` (VAD 0.6) | 9 | 4.16 | 5.16 | 1.00 |
| #3 `b6c88ab5` (VAD 0.6, `gpt-4.1`) | 6 | 9.03 | 9.39 | 0.37 |
| Đánh giá `504d0471` (chốt) | 30 | 4.73 | 5.62 | 0.89 |

Cộng TTFB đánh giá thấp latency khoảng 0.4–1.2s mỗi lượt, tức 4–22%. Phần bỏ sót là thời gian chờ
VAD, smart-turn quyết định hết lượt, và TTS chờ gom đủ một câu trước khi tổng hợp. Đây đúng là
phần người dùng cảm nhận. Nếu chỉ cộng TTFB thì bảng tuning sẽ trông nhanh hơn thực tế khoảng 1s.
Observer còn tách được 30 lượt trong một phiên mà không phải ghép log bằng tay.
