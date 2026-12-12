# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

Mô tả luồng từ âm thanh người dùng đến âm thanh trả lời, gồm transport, VAD, STT, LLM, tool,
TTS và nơi ghi transcript. Sửa sơ đồ nếu bạn thay đổi pipeline.

```text
Mic ─► WebRTC ─► VAD ─► STT ─► LLM ◄──► search_knowledge
                                │
Loa ◄── WebRTC ◄──────── TTS ◄──┘
```

TODO: domain đã chọn, người dùng mục tiêu, phạm vi câu hỏi agent được trả lời.

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | TODO | TODO | TODO |
| LLM | TODO | TODO | TODO |
| TTS | TODO | TODO | TODO |
| VAD / turn-taking | TODO | TODO | TODO |
| Knowledge base | TODO (số mục, nguồn) | `KB_TOP_K`, `KB_MIN_SCORE` | TODO |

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

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`) | TODO | TODO | TODO | TODO |
| 1 | TODO | TODO | TODO | TODO | TODO |
| 2 | TODO | TODO | TODO | TODO | TODO |
| 3 | TODO | TODO | TODO | TODO | TODO |

Kết luận cấu hình chốt và trade-off: TODO

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | TODO |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn | TODO |
| Người dùng ngắt lời | TODO | TODO |
| Provider lỗi 401/429/timeout | TODO | TODO |
| Người dùng im lặng lâu | TODO | TODO |

## 6. Reproducibility

| Mục | Giá trị |
| --- | --- |
| Python | 3.12.10 (Windows 11) |
| `pipecat-ai` | 1.18.0 |
| Cài đặt | `py -3.12 -m venv .venv` → `.\.venv\Scripts\Activate.ps1` → `python -m pip install -e ".[dev]"` |
| Chạy | `voice-agent run`, mở <http://localhost:7860/client> trên Chrome, đeo tai nghe |
| Đo latency | `voice-agent latency logs/transcript-<session>.jsonl` (mục 7) |
| Kiểm tra | `ruff check . && pytest -q && voice-agent eval && voice-agent submission-check` |
| Máy / mạng khi đo | TODO |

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

Số liệu trước/sau (đo tay so với đo tự động): xem `docs/EVALUATION.md` mục 5.
