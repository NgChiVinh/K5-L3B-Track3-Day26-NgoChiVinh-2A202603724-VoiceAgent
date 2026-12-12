# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

Mô tả luồng từ âm thanh người dùng đến âm thanh trả lời, gồm transport, VAD, STT, LLM, tool,
TTS và nơi ghi transcript. Sửa sơ đồ nếu bạn thay đổi pipeline.

```text
Mic ─► WebRTC ─► VAD ─► STT ─► PromptEchoFilter ─► LLM ◄──► search_knowledge
                                                    │
Loa ◄── WebRTC ◄──────────────────────────── TTS ◄──┘
```

**Domain:** quy định làm bài và nộp bài của lab Day 26 Voice Agent, chương trình AI20k.
Nguồn là chính các tài liệu đề bài trong repo (`README.md`, `RULES.md`, `RUBRIC.md`,
`SUBMISSION.md`, `CHECKPOINTS.md`), viết lại thành 23 mục hỏi đáp trong `knowledge/faq.md`.

**Người dùng mục tiêu:** học viên AI20k đang làm lab, cần hỏi nhanh bằng giọng nói trong lúc
tay còn bận code, ví dụ "mấy giờ hết hạn nộp", "đặt tên repo sao", "lỡ đẩy key lên GitHub thì sao".

**Phạm vi:** hình thức làm bài, deadline, nộp muộn, nơi nộp, đặt tên repo, video demo, quy định
dùng AI, sao chép, bảo mật API key, thang điểm, bonus, checkpoint, yêu cầu knowledge base, eval,
tuning, lệnh kiểm tra, làm nhóm, cài đặt, chỉnh VAD khi bị cắt lời. Ngoài phạm vi (phải từ chối):
học phí, nội dung các buổi học khác, thông tin chung về trường, mọi câu không liên quan.

Transcript ghi tại `logs/transcript-<session>.jsonl`, gồm các lượt người dùng, lượt bot và một
dòng latency cho mỗi lượt (mục 7).

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | OpenAI `gpt-4o-transcribe` | `language=vi`, `STT_PROMPT` gợi ý từ vựng domain | Chỉ cần một key OpenAI; nhận dạng tiếng Việt tốt với câu đủ dài. Điểm yếu đo được: đoạn ngắn ra chữ rác, từ tiếng Anh xen kẽ bị nghe sai ("key"→"ký", "repo"→"RevoSai"), nên thêm `STT_PROMPT`. TTFB 0.86–2.48s |
| LLM | OpenAI `gpt-4.1-mini` | `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=300` | TTFB 1.21–1.49s TB mỗi lần gọi, so với 3.76s của `gpt-4.1` (mục 4). Temperature thấp để bám tài liệu. Max tokens không ảnh hưởng vì câu trả lời ≤ 60 token |
| TTS | OpenAI `gpt-realtime-2.1-mini` | `TTS_VOICE=marin`, `TTS_SPEED=1.0`, `TTS_INSTRUCTIONS` đọc tiếng Việt giọng ấm | TTFB 0.07–0.93s, phần nhỏ nhất trong latency nên không cần tuning; streaming theo từng câu |
| VAD / turn-taking | Silero VAD + smart-turn của Pipecat | `VAD_STOP_SECS=0.6`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | 0.2 làm câu ngập ngừng bị chặt và cắt lời 3 lần; 0.6 còn 0 lần mà latency không tăng đo được (mục 4). Giữ barge-in để người dùng ngắt được bot (cần tai nghe) |
| Knowledge base | 23 mục, từ tài liệu đề bài AI20k trong repo | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Quét ngưỡng trên 28 câu eval: câu đúng thấp nhất 0.234, câu ngoài phạm vi cao nhất 0.195 ("học phí chương trình AI20k"). Trong các mức 0.10 đến 0.45 (bước 0.05), chỉ 0.2 đúng cả 23/23 câu trong phạm vi và 5/5 câu ngoài phạm vi. Biên rất hẹp: xem `docs/EVALUATION.md` |

## 3. Grounding và an toàn

Grounding được ép ở ba lớp, theo đúng code trong repo:

1. **System prompt** (`src/voice_agent/prompts.py`): với mọi câu hỏi kiến thức, LLM *phải* gọi
   `search_knowledge` trước khi trả lời và chỉ dùng thông tin tool trả về; cấm bịa. Câu chào,
   cảm ơn, tạm biệt thì không cần gọi tool. Câu mơ hồ hoặc nghe không rõ thì hỏi lại một câu ngắn.
   Vì câu trả lời được đọc thành tiếng: không markdown, emoji, bảng, gạch đầu dòng; tối đa 3 câu.
2. **Tool** (`src/voice_agent/tools.py`): `search_knowledge(query)` chỉ trả các mục có điểm
   ≥ `KB_MIN_SCORE`, tối đa `KB_TOP_K` mục. Không có mục nào đạt ngưỡng thì trả
   `found=false` và `results=[]`, tức là LLM không có dữ liệu nào để "sáng tác" từ đó.
3. **Xử lý `found=false`**: prompt bắt LLM nói đúng câu "Xin lỗi, mình chưa có thông tin này
   trong tài liệu." rồi gợi ý hỏi chủ đề khác. `LLM_TEMPERATURE` thấp giúp câu trả lời bám tài liệu.

Log: `logs/transcript-<session>.jsonl` chỉ ghi văn bản (lượt người dùng, lượt bot, có bị
ngắt lời không, latency mỗi lượt). Không ghi âm thanh, không ghi API key; thư mục `logs/` bị
`.gitignore` nên không lên repo. Trích đoạn transcript đưa vào `docs/EVALUATION.md` đã bỏ thông
tin cá nhân.

## 4. Thí nghiệm tuning

Đo latency = từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot (bấm giờ hoặc đọc TTFB
trong log). Mỗi cấu hình hỏi cùng ≥ 5 câu.

Cách đo: mỗi cấu hình là một phiên mới, hỏi cùng 5 câu theo cùng thứ tự (hết hạn nộp; đặt sai
tên repo; lỡ đẩy key lên GitHub; một câu cố ý nói ngập ngừng "bot cứ… chen ngang… khi em đang
ngập ngừng"; học phí AI20k, câu ngoài phạm vi). Latency đo tự động bằng `LatencyObserver`
(mục 7) rồi tổng hợp bằng `voice-agent latency logs/transcript-<session>.jsonl`; TTFB từng
service đọc từ `logs/pipecat-<session>.log`. "Đúng / tổng" tính ở lần hỏi đầu tiên của mỗi câu.
"Bị cắt lời" là số lần bot trả lời khi người nói chưa nói hết câu.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline: `VAD_STOP_SECS=0.2`, `gpt-4.1-mini`, `LLM_MAX_TOKENS=300` (phiên `299a27c7`) | 5.62 (p90 7.09; lượt có gọi tool 6.05) | 3 | 3/5 | Câu ngập ngừng bị chặt thành 2–3 đoạn, STT nhận dạng từng đoạn ngắn ra chữ rác, có cả chữ Lào/Thái. STT nghe "đẩy key" thành "đại ký", bot từ chối nhầm |
| 1 | `VAD_STOP_SECS=0.6` (phiên `1f40433b`) | 5.11 (p90 6.44; lượt có gọi tool 5.96) | 0 | 3/5 | Câu ngập ngừng được nhận trọn trong một lượt. +0.4s chờ VAD chìm trong dao động mạng/LLM. Câu ngập ngừng vẫn sai vì LLM không gọi tool với câu dạng kể |
| 2 | #1 + `LLM_MAX_TOKENS=150` (phiên `2608d666`) | 5.16 (p90 9.96; lượt có gọi tool 7.54) | 1 | 2/5 | Câu trả lời dài nhất chỉ 60 token nên giới hạn 150 không có tác dụng; khác biệt là dao động. 2 câu **bịa**, đều do LLM không gọi tool khi STT nghe sai |
| 3 | #1 + `LLM_MODEL=gpt-4.1` (phiên `b6c88ab5`) | 9.39 (p90 10.77; lượt có gọi tool 10.08) | 0 | 4/5 | Chính xác nhất, không bịa, gọi tool cả với câu khó hiểu. Nhưng TTFB của LLM trung bình 3.76s mỗi lần gọi (mini: 1.21–1.49s), mỗi lượt gọi LLM 2 lần nên chậm thêm khoảng 4s |

Thành phần của một lượt (TTFB, cấu hình #0–#2): STT 0.86–2.48s (`gpt-4o-transcribe` không
streaming), LLM lần 1 để chọn tool 1.20–1.80s, LLM lần 2 để trả lời 1.15–2.26s, TTS 0.07–0.93s.
VAD 0.2–0.6s là phần nhỏ nhất. Nút cổ chai là hai lần gọi LLM và STT.

Kết luận cấu hình chốt và trade-off: chọn **`VAD_STOP_SECS=0.6` + `gpt-4.1-mini` +
`LLM_MAX_TOKENS=300`**, cộng hai bản sửa rút ra từ chính các thí nghiệm này:

1. `VAD_STOP_SECS=0.6` loại hết lỗi cắt lời ở câu ngập ngừng (3 → 0) mà latency không tăng đo
   được.
2. Giữ `gpt-4.1-mini`: `gpt-4.1` đúng hơn một câu nhưng chậm gần gấp đôi (10.1s so với 6.0s ở các
   lượt có gọi tool), quá chậm cho hội thoại giọng nói. Phần chính xác hơn của `gpt-4.1` đến từ
   việc luôn gọi tool, nên mình sửa prompt để `gpt-4.1-mini` cũng làm vậy.
3. `LLM_MAX_TOKENS` không ảnh hưởng (prompt đã giới hạn 3 câu), giữ 300 để không cắt cụt câu dài.
4. Sửa grounding (commit `9117f99`): prompt bắt buộc gọi `search_knowledge` cho mọi câu trừ chào
   hỏi, kể cả câu kể và câu nghe lộn xộn; query là nguyên văn câu người dùng, không thêm từ; không
   thêm lời khuyên ngoài kết quả tool. Lý do: ở cả 4 cấu hình, nếu đưa nguyên văn câu STT vào
   tìm kiếm thì tìm đúng mục (0.27–0.68), nhưng LLM bỏ qua tool hoặc tự viết lại query thành câu
   không tìm thấy, ví dụ "Kengang Chim là gì".
5. `STT_PROMPT` gợi ý từ vựng (API key, repo, GitHub, bot…) cho STT. Tác dụng phụ đo được: STT
   lặp lại prompt khi im lặng; đã sửa bằng `PromptEchoFilter` và chỉ để danh sách từ (commit
   `281ad57`, xem `docs/EVALUATION.md` lỗi 3). Lý do thêm `STT_PROMPT`: "key" bị nghe thành "ký"
   ở 4 trong 9 lần nói câu 3 (qua 4 phiên), và 1 lần bị mất hẳn chữ "key".

Kết quả của cấu hình chốt trên toàn bộ 28 câu eval: xem `docs/EVALUATION.md`.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | Có: "học phí chương trình AI20k" bị từ chối đúng ở cả 4 cấu hình (tool trả `found=false`) |
| STT nghe sai / câu mơ hồ | Gọi tool với nguyên văn câu; không tìm thấy thì hỏi lại một câu ngắn | Có, và đã lộ lỗi: ở cấu hình #2 bot bịa 2 câu khi STT nghe sai mà không gọi tool. Đã sửa prompt (mục 4, commit `9117f99`), kiểm lại trong `docs/EVALUATION.md` |
| Người dùng ngắt lời | Bot dừng phát ngay, nghe câu mới (`ALLOW_INTERRUPTIONS=true`) | Có: phiên `1f40433b` lúc 17:24:44 và phiên quay demo `894cf043` lúc 18:06:58, câu trả lời được ghi `interrupted=true` và bot dừng để nghe lượt mới |
| Provider lỗi 401/429/timeout | Phát hiện trước khi chạy bằng `voice-agent check --online` (báo key sai / hết quota); lỗi giữa phiên thì Pipecat ghi lỗi vào log | Một phần: `check --online` đã chạy với key thật (báo hợp lệ). Lỗi giữa phiên chưa kiểm tra |
| Người dùng im lặng lâu | Bot chờ, không tự nói; `PipelineWorker` mặc định huỷ phiên sau 300s không có hoạt động (`idle_timeout_secs=300`) | Chưa kiểm tra thực tế; hành vi lấy theo chữ ký `PipelineWorker` của Pipecat 1.18.0 |

## 6. Reproducibility

| Mục | Giá trị |
| --- | --- |
| Python | 3.12.10 (Windows 11) |
| `pipecat-ai` | 1.18.0 |
| Cài đặt | `py -3.12 -m venv .venv` → `.\.venv\Scripts\Activate.ps1` → `python -m pip install -e ".[dev]"` |
| Chạy | `voice-agent run`, mở <http://localhost:7860/client> trên Chrome, đeo tai nghe |
| Đo latency | `voice-agent latency logs/transcript-<session>.jsonl` (mục 7) |
| Kiểm tra | `ruff check . && pytest -q && voice-agent eval && voice-agent submission-check` |
| Máy / mạng khi đo | Laptop Windows 11 Home, mạng Wi-Fi tại Việt Nam (GMT+7). Bot chạy `localhost`, gọi API OpenAI qua internet. Đo ngày 12/12/2026, 17:15–17:40 |

## 7. Bài nâng cao C: đo latency tự động

**Vấn đề.** Đọc TTFB trong log chỉ cho thời gian từng service riêng lẻ (STT, LLM, TTS), không
gồm thời gian chờ VAD. Bấm giờ tay thì sai số lớn và mất công.

**Cách làm.** `LatencyObserver` (`src/voice_agent/observers.py`) là một observer Pipecat, được
truyền vào `PipelineWorker(observers=[...])` trong `bot.py`. Nó nghe hai loại frame (chỉ lấy lần
đẩy đầu tiên của mỗi frame, `first_push=True`, vì một frame được đẩy lại qua từng processor):

| Mốc | Frame | Thời điểm |
| --- | --- | --- |
| Người dùng ngừng nói | `VADUserStoppedSpeakingFrame` | `timestamp − stop_secs` (VAD chỉ báo dừng sau khi đã im lặng đủ `stop_secs`) |
| Bot bắt đầu nói | `BotStartedSpeakingFrame` | `timestamp` (transport bắt đầu gửi âm thanh) |

Logic ghép mốc nằm trong `LatencyTracker` (`src/voice_agent/latency.py`, thuần Python): lấy lần
dừng **cuối** trước khi bot nói (người dùng ngập ngừng làm VAD dừng nhiều lần), bỏ qua lời chào
(bot nói khi chưa có lượt người dùng), mỗi lượt chỉ tính một lần. Mỗi lượt ghi một dòng
`{"role": "latency", "latency_s": ...}` vào transcript và một dòng log
`Latency lượt này: ...`. Lệnh `voice-agent latency <file|glob>` in số lượt, trung bình, p90
(nearest-rank), nhanh/chậm nhất; lệnh tự mở rộng glob vì PowerShell không làm việc này.

Thời gian chờ VAD được tính vào latency. Vì vậy khi tăng `VAD_STOP_SECS` ở mục 4, số đo tăng
theo đúng như cảm nhận của người dùng.

**Giới hạn.** Không gồm độ trễ mạng/WebRTC và bộ đệm phát âm thanh của trình duyệt (vài chục ms
khi chạy `localhost`). Nếu VAD báo dừng vì tiếng ồn mà bot không trả lời, mốc đó bị lượt sau ghi đè.

**Test.** `tests/test_latency.py`: tracker (lượt thường, lời chào, ngập ngừng, đếm một lần),
`summarize` (trung bình, p90, rỗng), đọc JSONL, CLI (glob, không có dữ liệu, thiếu file) và
observer với frame Pipecat thật.

Số liệu trước/sau (cộng TTFB tay so với observer): xem `docs/EVALUATION.md` mục 5.
