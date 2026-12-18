# NGÂN HÀNG 30 CÂU HỎI PHẢN BIỆN CỦA HỘI ĐỒNG & CHIẾN LƯỢC TRẢ LỜI (`04_PANEL_QA_BATTLE_CARD.md`)

> **Đồ án Tốt nghiệp:** **SmartStudy AI (SS-APLA — CMU-SE 450)** — Nhóm **C1SE.60** (ĐH Duy Tân)
> **Đối tượng sử dụng:** Toàn bộ 5 thành viên nhóm bảo vệ trước Hội đồng Thạc sĩ / Tiến sĩ CNPM & AI.
> **Cấu trúc chuẩn mỗi câu:**
> 1. **Ý đồ của Hội đồng** (1 câu: Thầy/Cô đang kiểm tra năng lực cốt lõi nào)
> 2. **Câu trả lời chuẩn xác, tự tin (30–60 giây)** (đi thẳng vào kỹ thuật, thừa nhận trung thực giới hạn hiện tại & nêu hướng cải tiến)
> 3. **Bằng chứng mở ngay trong Repo** (file, hàm và khoảng dòng chính xác để mở trực tiếp trên IDE nếu Hội đồng hỏi vặn)

---

## NHÓM A — HỌC THUẬT AI & RAG (8 CÂU: A1 – A8)

### Câu A1: Tại sao nhóm chọn kiến trúc RAG thay vì Fine-tuning một LLM cho bài toán Trợ lý Học tập?

- **Ý đồ của Hội đồng:** Kiểm tra tư duy lựa chọn kiến trúc AI dựa trên đặc tính dữ liệu, chi phí và tính truy vết học thuật.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, nhóm chọn RAG thay vì Fine-tuning vì 3 lý do kỹ thuật then chốt. Thứ nhất, học liệu đại học thay đổi liên tục theo từng học kỳ và từng giảng viên — với RAG, giảng viên upload file PDF mới là hệ thống index ngay trong vài giây, trong khi Fine-tuning phải huấn luyện lại tốn GPU và thời gian. Thứ hai, Fine-tuning chỉ nhúng tri thức vào trọng số mô hình nên rất khó cách ly dữ liệu giữa các môn học và hầu như không thể trích dẫn chính xác đến số trang PDF gốc. Thứ ba, chi phí vận hành: RAG kết hợp ngưỡng Cosine giúp lọc cứng câu hỏi ngoài phạm vi trước khi gọi LLM, giảm mạnh ảo giác và chi phí token."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/rag/retriever.py` (`CourseScopedRetriever`, dòng `103-164`) — ép lọc theo `course_id` và `selected_document_ids`.
  - `backend/app/rag/extractor.py` (`PageTrackedExtractor`, dòng `21-85`) — lưu cứng `page_number` xuyên suốt pipeline.

---

### Câu A2: Tại sao nhóm chọn `chunk_size = 600` (trong vùng 400–800) và `chunk_overlap = 100` (vùng 50–100), mà không cắt nhỏ hơn hoặc lớn hơn?

- **Ý đồ của Hội đồng:** Kiểm tra hiểu biết thực nghiệm về cân bằng giữa độ mịn ngữ nghĩa (Semantic Precision) và tính toàn vẹn ngữ cảnh (Context Completeness).
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, nhóm lựa chọn cấu hình mặc định `chunk_size = 600` ký tự và `chunk_overlap = 100` ký tự dựa trên đặc thù slide/giáo trình học thuật và thực nghiệm cân bằng. Nếu cắt quá nhỏ (dưới 250 ký tự), một định nghĩa hoặc công thức toán học bị xé lẻ mất ngữ cảnh và tăng vọt số vector cần quét. Nếu cắt quá lớn (trên 1.500 ký tự), vector embedding bị pha loãng ngữ nghĩa bởi nhiều ý khác nhau trong cùng một đoạn, làm giảm độ tương đồng Cosine khi truy vấn chi tiết. Với `600` ký tự kèm `overlap = 100` (khoảng 16–17%), một ý giải thích trọn vẹn được giữ nguyên vẹn và các câu chuyển ý ở ranh giới hai chunk không bị mất liên kết; đồng thời tham số này được đưa vào bảng `rag_configs` để Admin tinh chỉnh linh hoạt."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/config.py` (dòng `50-54`: `CHUNK_SIZE=600`, `CHUNK_OVERLAP=100`).
  - `backend/app/rag/chunker.py` (hàm `__init__` và tách đệ quy giữ metadata trang, dòng `34-43`).
  - `backend/app/models/rag_config.py` (dòng `10-18`).

---

### Câu A3: Tại sao chọn ngưỡng Cosine là `0.50`? Với câu hỏi tổng hợp nhiều chương hoặc câu hỏi nằm ở "vùng xám" (grey zone), hệ thống xử lý thế nào?

- **Ý đồ của Hội đồng:** Kiểm tra xem sinh viên hiểu bản chất điểm số Cosine trong bài toán thực tế hay chỉ đặt một con số cảm tính, và có nhận ra giới hạn với câu hỏi đa ý (multi-hop).
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, ngưỡng mặc định trong cấu hình runtime là `0.50` (`SIMILARITY_THRESHOLD = 0.50`), và trong `compute_grounded_similarity`, các đoạn đạt chuẩn ngữ nghĩa sẽ được hiệu chuẩn điểm về dải `[0.55, 0.97]`. Qua benchmark trên 94 câu hỏi 3 môn, các câu hỏi đúng phạm vi đạt `InScopeSim` nhỏ nhất là `0.704` (trung bình `0.8974`), còn câu bẫy chỉ đạt tối đa `0.057`, tạo ra biên an toàn `Cosine Safety Margin = +0.647` — nhờ vậy ngưỡng `0.50` nằm an toàn ở giữa để vừa không từ chối oan vừa chặn 100% câu bẫy.*
  > *Đối với câu hỏi tổng hợp nhiều chương, hệ thống hiện lấy mở rộng `candidate_k = min(40, max(k*6, 24))` ứng viên từ ChromaDB rồi chọn `Top-K = 4` chunks điểm cao nhất từ các tài liệu/trang khác nhau đưa vào prompt. Tuy nhiên, nhóm thẳng thắn nhìn nhận: kiến trúc hiện tại chưa triển khai Multi-Query Decomposition (tách câu hỏi lớn thành các sub-queries độc lập) nên với câu hỏi tổng hợp trải dài trên hơn 4 đoạn rời rạc, độ phủ vẫn bị giới hạn bởi `Top-K = 4` — đây là cải tiến ưu tiên tiếp theo của nhóm."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/config.py` (dòng `53-54`: `TOP_K=4`, `SIMILARITY_THRESHOLD=0.50`).
  - `backend/app/rag/retriever.py` (hàm `compute_grounded_similarity`, `candidate_k`, `retrieve_diagnostics`, dòng `28-92`, `103-164`).

---

### Câu A4: Tại sao `Recall@4` và `Citation Accuracy` trên `CMU-SE 403`/`433` đều là `100%`, nhưng trên `CMU-SE 450` lại lệch nhau (`100.0%` vs `93.02%`)?

- **Ý đồ của Hội đồng:** Kiểm tra xem hai chỉ số có bị tính trùng công thức (gian lận metric) hay được đo tách bạch theo đúng chuẩn khoa học.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, sự khác biệt đó chính là bằng chứng cho thấy nhóm đã tách bạch hoàn toàn hai metric này trong code sau khi nâng cấp engine đánh giá. Cụ thể, `Recall@4` kiểm tra xem tài liệu đúng trong Ground-Truth có xuất hiện trong **Top-4 chunks được truy xuất** hay không — trên `CMU-SE 450` đạt `43/43 = 100%`. Trong khi đó, `Citation Accuracy` kiểm tra xem **câu trả lời thực sự do LLM sinh ra có gắn badge inline `[n]` trỏ đúng vào tài liệu và trang kỳ vọng hay không**.*
  > *Trên `CMU-SE 450`, cả 3 câu `Q04`, `Q14`, `Q15` đều truy xuất đúng file kỳ vọng ở hạng `#2` hoặc `#3`, nhưng LLM ưu tiên gắn `[1]` vào một tài liệu khác cùng môn học cũng đề cập khái niệm liên quan (hiện tượng multi-document aliasing), khiến `Citation Accuracy` đạt `40/43 = 93.02%`."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/rag/evaluator.py` (logic tách biệt kiểm tra top-k retrieval với inline `[n]` citation check, dòng `213-282`, `319-320`).
  - `backend/tests/test_benchmark_evaluation.py` (test case kiểm chứng tách biệt bằng `StubRetriever` và `StubGenerator`, dòng `73-165`).

---

### Câu A5: Công thức đo `Hallucination Rate` hiện tại của nhóm có thực sự khách quan, hay vẫn có khả năng AI bịa đặt dù có gắn `[1]`?

- **Ý đồ của Hội đồng:** Đánh giá tính trung thực khoa học về giới hạn của metric tự động so với Claim-level NLI / Human Evaluation.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, trong code `evaluator.py`, công thức `Hallucination Rate = hallucinations / total_q` hiện kiểm tra hai điều kiện thực nghiệm: một là hệ thống có trả lời bừa thay vì từ chối đối với các câu hỏi bẫy (`OOD` và `near_domain`) hay không; hai là đối với câu trong phạm vi, câu trả lời có được neo bởi các inline citation `[n]` trỏ về nguồn thực tế trong `Top-K` hay không.*
  > *Nhóm xin thẳng thắn thừa nhận giới hạn học thuật của phương pháp này: nó đo tốt **cấp độ từ chối câu bẫy và tính có căn cứ trích dẫn (Citation Grounding)**, nhưng chưa thay thế hoàn toàn **Claim-level Natural Language Inference (NLI)** để kiểm tra từng mệnh đề nhỏ bên trong câu xem LLM có diễn giải quá lời so với đoạn trích `[1]` hay không. Để giảm rủi ro đó ở runtime, `GroundedPromptBuilder` luôn chèn luật cấm suy diễn ngoài context và `_finalize_answer` xác minh lại toàn bộ chỉ số `[n]`."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/rag/evaluator.py` (dòng `191-210`, `321`, `325-344`).
  - `backend/app/rag/prompt_builder.py` (dòng `1-45`) & `backend/app/rag/generator.py` (`_finalize_answer`).

---

### Câu A6: Hệ thống xử lý PDF tiếng Việt bị lỗi dấu/mã hóa font, PDF ảnh scan và bảng biểu phức tạp như thế nào?

- **Ý đồ của Hội đồng:** Kiểm tra kinh nghiệm thực chiến khi xử lý dữ liệu PDF bẩn ngoài đời thực, đặc biệt với tiếng Việt.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, nhóm dùng `PyMuPDF` (`fitz`) thay cho các thư viện đọc PDF đơn giản vì khả năng giải mã Unicode ToUnicode CMap cho font tiếng Việt tốt hơn. Mỗi trang khi trích xuất đều chạy qua chuẩn hóa Unicode **`NFKC`** nhằm gom các ký tự dấu rời hoặc ký tự đặc biệt như `\xa0` về dạng chuẩn thống nhất, đồng thời hỗ trợ truy vấn không dấu nhờ hàm `strip_vietnamese_accents` qua chuẩn **`NFKD`**.*
  > *Với **PDF ảnh scan không có lớp text**, hàm trích xuất kiểm tra ngưỡng tối thiểu `< 50` ký tự hợp lệ trên toàn tài liệu để ném ngoại lệ `EmptyTextLayerError` và từ chối ngay thay vì lưu chunk rỗng vào DB — nhóm chưa tích hợp OCR (Tesseract/PaddleOCR) nên đây là một giới hạn đã nêu rõ.*
  > *Với **bảng biểu**, `page.get_text("text")` đọc theo luồng văn bản tuyến tính: bảng đơn giản vẫn giữ đủ thông tin cho RAG, nhưng bảng nhiều cột phức tạp có thể mất cấu trúc hàng/cột và sẽ cần parser chuyên biệt như Docling hoặc PDF-to-Markdown ở giai đoạn sau."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/rag/extractor.py` (`NFKC`, `< 50` chars → `EmptyTextLayerError`, `page.get_text("text")`, dòng `16-85`).
  - `backend/app/rag/embedder.py` (`strip_vietnamese_accents`, `NFKD`, dòng `12-22`, `51-102`).

---

### Câu A7: Tại sao nhóm phải tự viết `compute_grounded_similarity` và danh sách `GENERIC_FRAMING_BIGRAMS` thay vì dùng thẳng khoảng cách Cosine từ ChromaDB?

- **Ý đồ của Hội đồng:** Kiểm tra chiều sâu giải pháp Retrieval của nhóm, đặc biệt với câu hỏi tiếng Việt dài hoặc có câu mở đầu xã giao.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, trong thực tế sinh viên thường hỏi rất dài theo thói quen hội thoại như 'cho em hỏi trong tài liệu này phần X nói gì' hoặc gõ tiếng Việt không dấu. Nếu chỉ phụ thuộc thuần túy vào vector similarity từ ChromaDB hoặc so khớp từ khóa thô, các cụm từ khung câu hỏi đó có thể làm nhiễu điểm hoặc câu không dấu bị rớt điểm.*
  > *Vì vậy, `CourseScopedRetriever` lấy công thức gốc `sim = 1 - distance` từ ChromaDB làm nền, sau đó kết hợp với `compute_grounded_similarity`: lọc bỏ các bigram vô nghĩa về mặt miền tri thức trong `GENERIC_FRAMING_BIGRAMS`, kết hợp đối chiếu từ khóa có dấu lẫn không dấu qua `strip_vietnamese_accents`, qua đó nâng biên an toàn phân biệt giữa câu hỏi thật và câu bẫy cận miền (`near_domain`)."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/rag/vector_store.py` (`sim = 1 - dist`, dòng `105-129`).
  - `backend/app/rag/retriever.py` (`GENERIC_FRAMING_BIGRAMS`, `compute_grounded_similarity`, dòng `28-92`).

---

### Câu A8: `StudyAdvisorService` sinh lời khuyên ôn tập gắn số trang tài liệu như thế nào? Làm sao tránh việc AI tự bịa số trang khuyến nghị?

- **Ý đồ của Hội đồng:** Kiểm tra xem tính năng "cá nhân hóa ôn tập" có sử dụng dữ liệu thật từ DB/Retrieval hay lại dùng LLM bịa số trang gợi ý.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, `StudyAdvisorService` không để LLM tự đoán số trang. Khi chấm bài Quiz trên server, hệ thống đối chiếu từng câu sinh viên làm sai để lấy chính xác metadata `source_document_id`, tên file tài liệu và `source_page` đã lưu sẵn trên từng câu hỏi trong bảng câu hỏi quiz. Sau đó thuật toán gom nhóm lỗi sai theo chủ đề yếu (`weak_topics`) và tổng hợp cấu trúc `pages_detail` từ chính các trang thật đó. Chỉ phần văn phong lời khuyên ôn tập mới dùng LLM để diễn đạt tự nhiên dựa trên danh sách chủ đề + số trang đã khóa cứng từ DB (và có chế độ fallback xác định nếu LLM không khả dụng)."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/services/study_advisor_service.py` (dòng `1-266`).
  - `backend/app/services/quiz_service.py` (chấm điểm & gọi lời khuyên ôn tập, dòng `366-514`).

---

## NHÓM B — KIẾN TRÚC & KỸ THUẬT PHẦN MỀM (7 CÂU: B1 – B7)

### Câu B1: Nhóm thực sự tự xây dựng những phần kỹ thuật cốt lõi nào, hay hệ thống chỉ là một "API Wrapper" gọi Gemini/OpenAI?

- **Ý đồ của Hội đồng:** Phản biện trọng tâm nhất đối với mọi đồ án AI ứng dụng — phân biệt kỹ sư phần mềm xây dựng hệ thống với việc gọi API có sẵn.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, API LLM ngoài chỉ đóng vai trò duy nhất là **bộ tổng hợp ngôn ngữ cuối cùng** trên ngữ cảnh đã được chúng em kiểm soát chặt chẽ — thậm chí khi ngắt hoàn toàn API ngoài bằng `LLM_PROVIDER=mock`, toàn bộ hệ thống tìm kiếm, Guardrail và trích dẫn trang PDF vẫn chạy độc lập.*
  > *Nhóm tự thiết kế và lập trình hoàn toàn 9 module cốt lõi gồm: (1) Trích xuất PDF giữ tọa độ trang & chuẩn hóa NFKC (`extractor.py`); (2) Cắt chunk đệ quy giữ metadata (`chunker.py`); (3) Dịch vụ Embedding hỗ trợ n-gram tiếng Việt có dấu/không dấu (`embedder.py`); (4) Truy vấn cách ly đa tầng `course_id` + `selected_document_ids` và chấm điểm `compute_grounded_similarity` (`retriever.py`); (5) Bộ dựng prompt chống ảo giác & Engine ánh xạ/xác thực badge `[n]` (`prompt_builder.py`, `generator.py`); (6) Sinh đề Quiz theo batch kèm kiểm tra Pydantic (`quiz_generator.py`); (7) Bộ phân tích lỗ hổng ôn tập (`study_advisor_service.py`); (8) Bộ đo Benchmark 5 metrics (`evaluator.py`); và (9) Hệ thống Full-Stack RBAC + SSE Streaming + PDF Page Viewer."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/rag/` (toàn bộ 9 file: `extractor.py`, `chunker.py`, `embedder.py`, `vector_store.py`, `retriever.py`, `prompt_builder.py`, `generator.py`, `quiz_generator.py`, `evaluator.py`).
  - `backend/app/services/study_advisor_service.py` (dòng `1-266`).

---

### Câu B2: Tại sao phải tách dữ liệu qua cả PostgreSQL, ChromaDB và ổ đĩa `uploads/`? Khi upload lỗi giữa chừng (partial failure) hoặc xóa tài liệu, làm sao tránh lệch dữ liệu?

- **Ý đồ của Hội đồng:** Kiểm tra hiểu biết về giao dịch phân tán (Distributed Consistency / Two-Phase sync) giữa CSDL quan hệ và VectorDB không có ACID chung.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, mỗi nơi phục vụ một cấu trúc truy vấn tối ưu riêng: PostgreSQL (ACID) lưu user, phân quyền, khóa ngoại `course_id`, quiz và lịch sử chat; ChromaDB đánh chỉ mục HNSW để tìm kiếm láng giềng gần nhất trên không gian Cosine; còn ổ đĩa `uploads/` giữ binary PDF gốc để render ảnh trang độ phân giải 150 DPI.*
  > *Để xử lý rủi ro lỗi giữa chừng khi không có distributed transaction chung, trong `document_service.py` nhóm thiết kế trình tự giao dịch bù trừ (compensating transaction): Backend tính trước toàn bộ vector embeddings trong bộ nhớ, sau đó upsert sang ChromaDB trước khi mở `db.begin_nested()` lưu chunks vào SQL. Nếu bước SQL thất bại, khối exception lập tức xóa bù các vector vừa đẩy lên ChromaDB và gọi `_mark_document_failed`. Khi xóa tài liệu hoặc xóa môn học, hệ thống thực hiện xóa đồng bộ cả 3 nơi, đồng thời nhóm viết riêng script `check_data_consistency.py` để kiểm toán phát hiện vector/chunk/file mồ côi."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/services/document_service.py` (`begin_nested()` & rollback ChromaDB dòng `134-210`; xóa đồng bộ 3 nơi dòng `504-529`).
  - `backend/app/services/course_service.py` (xóa môn học dòng `215-241`).
  - `backend/scripts/check_data_consistency.py` (dòng `50-234`).

---

### Câu B3: Hệ thống xử lý truy cập đồng thời (Concurrency) thế nào khi nhiều sinh viên hỏi đáp, làm quiz hoặc ghi danh cùng lúc?

- **Ý đồ của Hội đồng:** Kiểm tra khả năng vận hành thực tế dưới tải nhiều người dùng, tránh lock DB hoặc race condition.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, khả năng chịu tải đồng thời được nhóm xử lý ở 4 tầng. Thứ nhất, ở môi trường dev dùng SQLite, `database.py` bật chế độ **`WAL` (Write-Ahead Logging)** và `busy_timeout = 5000ms` kèm `pool_pre_ping = True`; còn ở môi trường Production (`docker-compose.prod.yml`), hệ thống chuyển hẳn sang **PostgreSQL** hỗ trợ đa kết nối song song và **ChromaDB HTTP Server** tách container riêng để tránh khóa file nhúng khi chạy nhiều worker Gunicorn (`WEB_CONCURRENCY` với `UvicornWorker`).*
  > *Thứ hai, trong luồng SSE Chat (`chat_service.py`), hệ thống truy vấn xong là đóng kết nối DB (`db.close()`) **trước khi** bước vào vòng lặp stream token của LLM, nhờ vậy không giữ chết connection pool suốt vài giây LLM sinh chữ.*
  > *Thứ ba, ở tầng dữ liệu, ràng buộc `UniqueConstraint` ở bảng ghi danh ngăn sinh viên ghi danh trùng khi bấm đúp nút, và hàm sinh mã ghi danh có vòng lặp retry chống va chạm."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/database.py` (SQLite WAL + `busy_timeout=5000`, dòng `16-23`).
  - `backend/docker-entrypoint.sh` (`WEB_CONCURRENCY`, `UvicornWorker`, `WORKERS=1` guard cho SQLite/embedded, dòng `18-33`).
  - `backend/app/services/chat_service.py` (`db.close()` trước SSE stream, dòng `270-273`).
  - `backend/app/models/course.py` (`UniqueConstraint`, dòng `44`) & `backend/app/services/course_service.py` (dòng `39-70`).

---

### Câu B4: Cấu hình Nginx cho SSE Streaming và triển khai Docker Production gồm những điểm đặc biệt nào để stream không bị đơ?

- **Ý đồ của Hội đồng:** Kiểm tra kinh nghiệm DevOps thực tế — rất nhiều sinh viên chạy local được nhưng qua Nginx là stream SSE bị gom cục chờ đến hết mới hiện.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, khi chạy qua Nginx Reverse Proxy, mặc định Nginx sẽ bật `proxy_buffering on` để gom phản hồi thành cục trước khi đẩy về trình duyệt — điều này phá hỏng hoàn toàn hiệu ứng streaming từng chữ của RAG Chat. Do đó trong cấu hình Nginx của nhóm (`deploy/nginx/default.conf` và `https.conf`), nhánh `/api/` tắt cứng **`proxy_buffering off`**, tắt gzip nén luồng để trình duyệt nhận chunk tức thời, cấu hình **`proxy_read_timeout 300s`** tránh ngắt kết nối khi sinh câu trả lời dài hoặc upload PDF lớn, và nâng **`client_max_body_size 30M`** tương thích với giới hạn upload 25MB của Backend.*
  > *Toàn bộ hạ tầng Production trong `docker-compose.prod.yml` đóng gói thành 4 service có `healthcheck`: `postgres`, `chromadb`, `backend` và `frontend` (Nginx)."*
- **Bằng chứng mở ngay trong Repo:**
  - `deploy/nginx/default.conf` (dòng `8-51`) & `deploy/nginx/https.conf` (dòng `20-74`).
  - `docker-compose.prod.yml` (dòng `8-99`).

---

### Câu B5: Tại sao Frontend không dùng `EventSource` chuẩn của trình duyệt mà phải tự viết SSE Parser trên `fetch` + `ReadableStream`?

- **Ý đồ của Hội đồng:** Kiểm tra kiến thức giao thức HTTP/Web trên trình duyệt và xử lý lỗi biên TCP.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, `EventSource` mặc định của trình duyệt có 2 hạn chế nghiêm trọng với hệ thống bảo mật JWT của SmartStudy AI: nó chỉ hỗ trợ phương thức `GET` (không gửi được payload JSON gồm câu hỏi dài và danh sách `selected_document_ids`) và không cho phép đính kèm header `Authorization: Bearer <token>`.*
  > *Vì vậy trong `ChatView.tsx`, nhóm dùng `fetch` gửi `POST` kèm JWT Access Token, đọc luồng qua `response.body.getReader()` và tự viết bộ giải mã SSE theo từng dòng kết hợp biến `buffer` để ghép lại các gói tin bị chia cắt giữa chừng ở tầng TCP (`chunk` kết thúc giữa dòng). Nếu server trả về `401 Unauthorized` trước khi stream bắt đầu, client tự động gọi luồng Refresh Token và thực thi lại request mượt mà."*
- **Bằng chứng mở ngay trong Repo:**
  - `frontend/src/components/ChatView.tsx` (SSE `ReadableStream` reader, `buffer` phân mảnh TCP và retry `401`, dòng `370-477`).

---

### Câu B6: Hiện tại việc đọc PDF và gọi Embedding Batch đang chạy đồng bộ (Synchronous) ngay trong HTTP request Upload. Tại sao lại làm vậy và đánh đổi kỹ thuật là gì?

- **Ý đồ của Hội đồng:** Kiểm tra khả năng tự phê bình kiến trúc (Trade-off Analysis) giữa độ phức tạp triển khai và khả năng mở rộng.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, việc xử lý đồng bộ trong `document_service.py` giúp hệ thống không cần cài đặt thêm message broker như Redis/RabbitMQ hay Celery worker, đảm bảo giảng viên upload tài liệu xong là có trạng thái `indexed` tức thì để demo hoặc chat ngay mà không lo trạng thái chờ bất đồng bộ gây phức tạp cho đồ án quy mô lớp học.*
  > *Đánh đổi kỹ thuật là nếu giảng viên upload file PDF hàng trăm trang hoặc nhiều giảng viên upload đồng thời khi dùng model embedding mạng ngoài, HTTP worker có thể bị giữ lâu tới gần giới hạn timeout Nginx (300s). Vì trong DB đã thiết kế sẵn cột trạng thái vòng đời (`uploading → processing → indexed / failed`), việc nâng cấp lên Celery + Redis worker ở phiên bản kế tiếp chỉ cần tách phần hàm xử lý lõi sang background task mà không phải sửa lại cấu trúc DB hay giao diện Frontend."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/services/document_service.py` (dòng `134-210`).
  - `backend/app/config.py` (`EMBEDDING_BATCH_SIZE=32`, `MAX_UPLOAD_SIZE_MB=25`, dòng `51-52`).

---

### Câu B7: Khi Admin thay đổi siêu tham số (`cosine_threshold`, `top_k`, `chunk_size`) trên giao diện, làm sao đảm bảo cả luồng Chat lẫn Benchmark cập nhật đồng bộ ngay?

- **Ý đồ của Hội đồng:** Kiểm tra nguyên tắc Single Source of Truth trong quản lý cấu hình động.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, thay vì đọc tĩnh biến môi trường lúc khởi động app (vốn phải restart server mới đổi được), nhóm lưu siêu tham số vào bảng `rag_configs` thông qua `rag_config_service.py` làm Single Source of Truth. Ở mỗi phiên hỏi đáp RAG và mỗi lần chạy RAG Benchmark, Backend đều đọc giá trị cấu hình đang kích hoạt từ DB (`cosine_threshold`, `top_k`, `chunk_size`, `chunk_overlap`), nhờ vậy Admin chỉnh sửa xong là áp dụng ngay lập tức trên toàn hệ thống kể cả khi chạy nhiều worker."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/models/rag_config.py` (dòng `10-18`).
  - `backend/app/services/rag_config_service.py` (dòng `1-50`).
  - `backend/app/api/v1/endpoints/evaluation.py` (API cập nhật & đọc config khi chạy Benchmark).

---

## NHÓM C — NGHIỆP VỤ, BẢO MẬT & TOÀN VẸN HỆ THỐNG (6 CÂU: C1 – C6)

### Câu C1: Nếu một sinh viên tấn công bằng cách thay đổi `course_id`, `document_ids` hoặc `session_id` trong request JSON sang môn học khác mà mình chưa ghi danh, hệ thống có bị rò rỉ dữ liệu không?

- **Ý đồ của Hội đồng:** Kiểm tra phòng thủ Multi-tenant Isolation ở tầng Backend (vì không bao giờ được tin tưởng kiểm tra ở Frontend).
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, hoàn toàn không bị rò rỉ vì nhóm thiết lập cách ly `course_id` qua 4 lớp độc lập ở Backend. Trước khi bất kỳ truy vấn RAG, tải PDF hay tạo Quiz nào chạy, lớp Service (`course_service.py`, `document_service.py`, `chat_service.py`, `quiz_service.py`) đều kiểm tra quyền sở hữu/ghi danh của `current_user.id` với `course_id` trên SQL; nếu chưa ghi danh trả ngay `403 Forbidden`. Tiếp theo, nếu sinh viên cố tình truyền `selected_document_ids` thuộc môn khác, Backend lọc giao tập ID đó với danh sách tài liệu hợp lệ thuộc đúng `course_id` đó. Cuối cùng ở tầng ChromaDB, mọi truy vấn vector đều ép điều kiện metadata `where={"course_id": course_id}`, chặn tuyệt đối việc truy xuất chéo môn."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/services/course_service.py` (kiểm tra enrollment/ownership, dòng `74-144`).
  - `backend/app/services/chat_service.py` (dòng `29-59`, `121-125`) & `backend/app/services/document_service.py` (dòng `64-77`, `368-387`).
  - `backend/app/rag/vector_store.py` (filter `where`, dòng `76-110`).

---

### Câu C2: Cơ chế JWT Access/Refresh Token hoạt động ra sao? Nếu Admin khóa tài khoản hoặc user vừa đổi mật khẩu, Access Token cũ còn hạn có truy cập được nữa không?

- **Ý đồ của Hội đồng:** Kiểm tra hiểu biết về điểm yếu kinh điển của JWT stateless (không thu hồi được trước khi hết hạn) và cách nhóm khắc phục.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, Access Token dùng thuật toán `HS256` có thời hạn `60 phút` và Refresh Token có hạn `7 ngày`. Để khắc phục nhược điểm stateless của JWT truyền thống, mỗi tài khoản trong DB lưu thêm trường `token_version` (`tv` trong payload JWT). Khi người dùng đăng xuất, đổi mật khẩu hoặc bị Admin vô hiệu hóa (`is_active = False`), Backend lập tức tăng `token_version` trong DB. Ở mọi request đến API, dependency `get_current_user` và `get_current_active_user` đều đối chiếu `tv` trong token với `token_version` hiện tại trong DB — chỉ cần lệch là token cũ dù còn hạn cũng bị từ chối `401 Unauthorized` ngay lập tức."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/core/security.py` (JWT `HS256` + claim `tv`, bcrypt 12 rounds + giới hạn 72-byte, dòng `7-78`).
  - `backend/app/core/rbac.py` (`get_current_user`, `get_current_active_user`, dòng `17-69`).
  - `backend/app/services/auth_service.py` (login, refresh, logout/đổi mật khẩu tăng `token_version`, dòng `32-42`, `70-134`, `208-248`).

---

### Câu C3: Hệ thống phòng chống tấn công Mass Assignment ở API cập nhật Profile (ví dụ tự gửi `"role": "admin"`) và chống gian lận lộ đáp án ở API Quiz như thế nào?

- **Ý đồ của Hội đồng:** Kiểm tra tư duy Secure Coding chuẩn OWASP API Security Top 10 (BOPLA / Mass Assignment & BOLA / IDOR).
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, với API Profile (`PUT/PATCH /users/me`), Pydantic schema `UserProfileUpdate` cấu hình chặt chế độ `extra="ignore"` và chỉ khai báo các trường thông tin cá nhân được phép sửa (như họ tên, mật khẩu thông qua luồng xác thực mật khẩu cũ), tuyệt đối loại bỏ `role_id`, `is_active` hay `token_version`; ở tầng `user_service.py` cũng gán từng field theo danh sách trắng (allow-list) chứ không unpack thẳng dictionary request vào model.*
  > *Đối với Quiz: trong schema `QuizQuestionResponse` trả về khi sinh viên làm bài, toàn bộ trường đáp án đúng (`correct_option`, `explanation`) bị cắt bỏ hoàn toàn nên mở DevTools Network cũng không thấy đáp án. Khi nộp bài, toàn bộ logic chấm điểm và tính điểm trên thang 10 chạy hoàn toàn trên Backend trong `quiz_service.py`, kèm kiểm tra quyền sở hữu phiên làm bài của chính sinh viên đó."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/schemas/user.py` (`extra="ignore"`, dòng `47-101`) & `backend/app/services/user_service.py` (dòng `21-47`).
  - `backend/app/schemas/quiz.py` (`QuizQuestionResponse`, dòng `67-92`) & `backend/app/services/quiz_service.py` (dòng `325-343`, `366-514`).

---

### Câu C4: Khi cho phép Giảng viên upload file PDF lên server, nhóm đã triển khai các lớp bảo mật tệp tin nào?

- **Ý đồ của Hội đồng:** Kiểm tra phòng thủ chống upload mã độc giả mạo đuôi file, Path Traversal và tràn bộ nhớ đĩa.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, `document_service.py` áp dụng 5 chốt kiểm tra trước khi lưu và index tài liệu: (1) Chỉ `LECTURER` sở hữu môn hoặc `ADMIN` mới có quyền upload; (2) Kiểm tra kích thước tối đa `MAX_UPLOAD_SIZE_MB = 25` MB (kết hợp Nginx `30M`); (3) Kiểm tra MIME type và **magic bytes `%PDF-`** ở đầu nội dung nhị phân để chặn file `.exe`/script đổi đuôi `.pdf`; (4) Làm sạch tên file (`sanitize_filename`) và ép kiểm tra **`os.path.commonpath`** đảm bảo đường dẫn lưu luôn nằm gọn trong thư mục upload được cấp phép, chống Path Traversal `../`; và (5) Tính mã băm SHA-256 để chống upload trùng lặp cùng một file trong môn học."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/services/document_service.py` (`%PDF-`, `os.path.commonpath`, sanitize & SHA-256, dòng `224-308`).
  - `backend/app/config.py` (`MAX_UPLOAD_SIZE_MB=25`, dòng `48`).

---

### Câu C5: Hệ thống ngăn chặn spam gây cháy quota/tiền API Key (Rate Limiting / Abuse Prevention) như thế nào?

- **Ý đồ của Hội đồng:** Kiểm tra xem nhóm có nghĩ tới bảo vệ chi phí API LLM ngoài và có trung thực khi chưa có thành phần hạ tầng nào hay không.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, em xin trả lời thẳng thắn hai vế — những gì đã có trong code và phần giới hạn còn thiếu. Hiện tại trong hệ thống đã có 4 hàng rào kiểm soát tài nguyên và chi phí gọi API: (1) Bắt buộc đăng nhập JWT hợp lệ (không mở endpoint AI public cho khách vãng lai); (2) Khống chế kích thước đầu vào chặt chẽ bằng Pydantic (`query` tối đa 2000 ký tự, `num_questions <= 30`, file upload `<= 25MB`); (3) Anti-Hallucination Guardrail ngắt ngay tại ngưỡng Cosine `0.50` trước khi gọi LLM với câu hỏi ngoài phạm vi; và (4) Chức năng tốn nhiều tài nguyên nhất như chạy Benchmark toàn bộ dataset chỉ mở cho `ADMIN`.*
  > *Tuy nhiên, em xin thẳng thắn xác nhận trong mã nguồn `backend/app/` **chưa cài đặt bộ đếm Rate Limiter tầng middleware (như SlowAPI + Redis)** để giới hạn số request/phút theo từng user IP. Đây là hạng mục nhóm đưa vào kế hoạch nâng cấp Production tiếp theo."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/rag/retriever.py` (ngắt Guardrail trước LLM, dòng `103-164`).
  - `backend/app/api/v1/endpoints/evaluation.py` (`require_roles` chỉ cho `ADMIN` ở dòng `70`).
  - `backend/requirements.txt` (dòng `1-16` — minh bạch chưa chứa `slowapi` hay `redis`).

---

### Câu C6: Tại sao lại tách "Mã môn học" (`course_code`) và "Mã ghi danh 6 ký tự" (`enrollment_code`), đồng thời kiểm tra định dạng email/MSSV DTU?

- **Ý đồ của Hội đồng:** Kiểm tra mức độ bám sát nghiệp vụ đại học thực tế (Domain Modeling).
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, trong trường đại học, mã môn học như `CMU-SE 450` là thông tin công khai mà bất kỳ sinh viên nào cũng biết từ thời khóa biểu. Nếu cho ghi danh bằng mã môn, sinh viên lớp khác hoặc khóa khác có thể vào xem bài giảng độc quyền và làm sai lệch thống kê lớp. Vì vậy nhóm tách riêng một mã bảo mật ngẫu nhiên 6 ký tự (`enrollment_code`, ví dụ `SS450A`, `SS433C`) do giảng viên cấp riêng cho lớp mình. Đồng thời luồng tự đăng ký của sinh viên kiểm tra tên miền email học thuật `@duytan.edu.vn` và MSSV đúng quy chuẩn 11 chữ số, còn tài khoản Giảng viên chỉ được Admin tạo để bảo toàn quyền học thuật."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/services/course_service.py` (sinh & kiểm tra `enrollment_code`, dòng `39-70`, `74-144`).
  - `backend/app/initial_data.py` (`_ensure_course_enrollment_codes`).

---

## NHÓM D — KIỂM THỬ & ĐÁNH GIÁ THỰC NGHIỆM (5 CÂU: D1 – D5)

### Câu D1: Bộ dữ liệu Ground-Truth (94 câu hỏi trên 3 môn) được thiết kế theo tiêu chuẩn nào để kết quả Benchmark đáng tin cậy?

- **Ý đồ của Hội đồng:** Kiểm tra tính khách quan của thực nghiệm — tránh tình trạng "tự ra đề dễ rồi tự chấm 100%".
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, bộ Ground-Truth thực tế gồm tổng cộng **94 câu hỏi** phân bổ trên 3 môn: `CMU-SE 450` (58 câu: 43 câu kiến thức + 12 câu bẫy hoàn toàn ngoài miền `OOD` + 3 câu bẫy cận miền `near_domain`), `CMU-SE 403` (18 câu: 12 kiến thức + 6 bẫy) và `CMU-SE 433` (18 câu: 12 kiến thức + 6 bẫy).*
  > *Điểm quan trọng để tránh thiên vị là chúng em không chỉ đưa các câu dễ hoàn toàn không liên quan (như giá vàng), mà chủ động thiết kế nhóm bẫy **`near_domain`** — những câu dùng đúng thuật ngữ Công nghệ Phần mềm (như câu hỏi về công nghệ không tồn tại trong slide môn học) nhưng thực chất không được đề cập trong PDF môn đó, nhằm thử thách thực sự khả năng chống ảo giác của Guardrail."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/data/ground_truth_eval.json` (58 câu `CMU-SE 450`, gồm cả `Q50_TRAP` và các câu `near_domain`).
  - `backend/data/ground_truth_eval_se403.json` (18 câu) & `backend/data/ground_truth_eval_se433.json` (18 câu).

---

### Câu D2: Hãy phân tích chi tiết các ca lỗi (Failure Analysis) trên tập Benchmark `CMU-SE 450` và cách khắc phục?

- **Ý đồ của Hội đồng:** Kiểm tra năng lực phân tích sai số thực nghiệm (Error Analysis) — dấu hiệu rõ nhất của một đồ án làm thật.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, trên 58 câu của `CMU-SE 450`, nhóm đạt `Recall@4 = 100%`, `Hallucination Rate = 0%`, `Trap Detection = 100%`, nhưng `Citation Accuracy` đạt `93.02%` (40/43 câu). Nhóm đã truy vết trực tiếp 3 ca lệch là **`Q04`**, **`Q14`** và **`Q15`**.*
  > *Nguyên nhân là hiện tượng **Multi-Document Aliasing**: trong môn `CMU-SE 450` có 3 tài liệu PDF cùng mô tả về kiến trúc SmartStudy AI (ví dụ cùng nhắc tới bcrypt, ChromaDB hoặc thông điệp từ chối). Ở 3 câu này, tài liệu kỳ vọng trong nhãn Ground-Truth vẫn nằm trong Top-4 được truy xuất (ở vị trí `#2` hoặc `#3`), nhưng một tài liệu bổ trợ khác cùng môn lại đạt điểm Cosine nhỉnh hơn đôi chút nên được đánh số `[1]`. Cách khắc phục chuẩn xác trong phiên bản tới là bổ sung tầng **Cross-Encoder Reranker** đọc sâu cặp (Query, Chunk) hoặc cho phép Evaluator đánh giá đa nhãn tài liệu hợp lệ."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/rag/evaluator.py` (dòng `213-282`).
  - `backend/data/ground_truth_eval.json` (xem trực tiếp `Q04`, `Q14`, `Q15` và `expected_document`).

---

### Câu D3: Khi báo cáo Latency chỉ khoảng `20–59 ms`, con số này đo phần nào và khác gì với tốc độ người dùng cảm nhận khi gọi LLM thật?

- **Ý đồ của Hội đồng:** Kiểm tra xem sinh viên có ngộ nhận/đánh tráo khái niệm giữa độ trễ Retrieval cục bộ và độ trễ End-to-End của LLM hay không.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, con số `20.21 ms` đến `58.86 ms` trong bảng Benchmark khi chạy chế độ Local Evaluation đo chính xác **Vector Retrieval + Local Grounded Synthesizer Latency** — tức chi phí thuật toán phía chúng em tự xây dựng (embedding truy vấn, quét ChromaDB, tính Cosine & Guardrail). Khi kết nối sang External LLM API như Gemini hay OpenAI, tổng thời gian sinh hết câu trả lời (End-to-End LLM Latency) phụ thuộc vào tốc độ mạng và mô hình ngoài (thường 0.8–3.5 giây).*
  > *Để giảm độ trễ cảm nhận của người dùng khi gọi LLM thật, nhóm không đợi sinh xong toàn bộ văn bản mới trả HTTP response mà triển khai **SSE Streaming**, giúp Time-To-First-Token (TTFT) xuất hiện sớm ngay khi token đầu tiên về tới trình duyệt."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/rag/evaluator.py` (đo thời gian thực thi trong `evaluate`, dòng `168-178`, `346-348`).
  - `backend/app/services/chat_service.py` (SSE Streaming generator).

---

### Câu D4: Hệ thống đã có những lớp kiểm thử tự động nào (Backend, Frontend, E2E) và làm sao chạy test mà không bị lệ thuộc API ngoài?

- **Ý đồ của Hội đồng:** Đánh giá kỷ luật kỹ thuật phần mềm (SE Engineering Discipline) & CI/CD.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, nhóm duy trì bộ kiểm thử tự động 3 tầng gồm: **81 test cases Backend bằng Pytest** trên 17 file test, **77 test cases Frontend bằng Vitest** trên 13 file test, cùng script kiểm tra E2E tự động `preflight_check.py` (test từ Health, Login 3 vai trò, Benchmark, Upload PDF, Ask in-scope, Ask trap cho đến xóa sạch file test) và workflow `.github/workflows/ci.yml`.*
  > *Để Pytest chạy độc lập không phụ thuộc mạng hay API ngoài, `conftest.py` và `test_benchmark_evaluation.py` tiêm `LLM_PROVIDER="mock"` (`GroundedMockLLMService`), `LocalDeterministicEmbeddingService` cùng các `StubRetriever` / `StubGenerator`, nhờ đó test logic RAG chạy xác định hoàn toàn trên CI."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/tests/conftest.py` (dòng `1-95`) & `backend/tests/test_benchmark_evaluation.py` (dòng `73-165`).
  - `scripts/preflight_check.py` (dòng `1-435`) & `.github/workflows/ci.yml` (dòng `1-64`).

---

### Câu D5: Nhóm đã từng kiểm chứng xem nếu đặt ngưỡng Cosine quá chặt (ví dụ `0.99`) hoặc quá lỏng thì hệ thống biến động thế nào chưa?

- **Ý đồ của Hội đồng:** Kiểm tra phương pháp kiểm thử độ nhạy siêu tham số (Sensitivity / Sanity Testing).
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, nhóm đã viết hẳn một unit test chuyên biệt trong `test_benchmark_evaluation.py` đẩy `cosine_threshold = 0.99` để quan sát hành vi biên của hệ thống. Kết quả xác nhận đúng lý thuyết: tỷ lệ bịa đặt giữ ở `0%`, nhưng `False Refusal Rate` tăng mạnh (hệ thống từ chối luôn cả những câu hỏi đúng trong giáo trình do không câu nào đạt ngưỡng 0.99). Chính phép thử biên kết hợp với dải điểm thực nghiệm `InScope min = 0.704` vs `Trap max = 0.057` đã giúp nhóm chốt `0.50` làm ngưỡng cân bằng tối ưu giữa độ nhạy và tính an toàn."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/tests/test_benchmark_evaluation.py` (test `threshold=0.99` kiểm tra False Refusal Rate, dòng `197-223`).

---

## NHÓM E — QUY TRÌNH SCRUM, ĐÓNG GÓP NHÓM & ĐẠO ĐỨC AI (4 CÂU: E1 – E4)

### Câu E1: Nhóm phân bổ Story Points qua các Sprint và xử lý chênh lệch đóng góp (Peer Evaluation) giữa 5 thành viên như thế nào?

- **Ý đồ của Hội đồng:** Kiểm tra quy trình quản trị dự án Agile/Scrum chuẩn CMU-SE và tinh thần làm việc nhóm trung thực.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, nhóm C1SE.60 tổ chức làm việc theo Scrum qua các Sprint ngắn 2 tuần, quản lý backlog trên Jira với tổng khối lượng được hoạch định xuyên suốt từ giai đoạn khởi tạo đến Sprint 8 (riêng Sprints 1–5 ghi nhận ổn định **50–57 Story Points / Sprint** cho 10–12 tasks/sprint, tổng 58 tasks trong kế hoạch Sprint 3–8).*
  > *Nhóm phân chia theo ma trận trách nhiệm rõ ràng: Lê Thanh Tâm (Leader/AI-Backend), Lê Văn Nghĩa (Backend/DB/DevOps), Lê Thị Diễm Trinh (Frontend/UI-UX), Lê Thị Thanh Nguyệt và Kiều Minh Thư (Frontend & QA/Testing). Cuối mỗi Sprint đều họp Sprint Review, nghiệm thu qua Pull Request + Pytest/Vitest xanh, và chấm điểm Peer Evaluation minh bạch dựa trên độ phức tạp task và tỷ lệ hoàn thành đúng hạn."*
- **Bằng chứng mở ngay trong Repo:**
  - `SmartStudy/Project_Plan_SmartStudy_AI_C1SE.60.md` (dòng `1-167`) & `SmartStudy/Jira_Task_Breakdown_Sprint3_to_8.md` (dòng `1-120`).
  - `Proposal/C1SE.60 AI_USAGE_DISCLOSURE_STATEMENT_Smart_Study.docx` & `EdVision_C1SE60_Project_Dossier.docx`.

---

### Câu E2: Tỷ lệ sử dụng công cụ AI hỗ trợ lập trình của nhóm là bao nhiêu và làm sao chứng minh nhóm thực sự làm chủ hệ thống?

- **Ý đồ của Hội đồng:** Đánh giá tuân thủ liêm chính học thuật (Academic Integrity / AI Usage Disclosure) theo chuẩn chương trình CMU-SE.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, nhóm thực hiện kê khai minh bạch trong hồ sơ `AI_USAGE_DISCLOSURE_STATEMENT` với tỷ lệ AI hỗ trợ như sau: **Backend & Core Logic 15%**, **Frontend/UI 10%**, **Testing 20%**, và **Documentation 15%**. Các công cụ AI chỉ được dùng như trợ lý gợi ý boilerplate, rà soát cú pháp hoặc đề xuất test case biên. Mọi thiết kế kiến trúc, luồng đồng bộ PostgreSQL–ChromaDB, thuật toán `compute_grounded_similarity`, kiểm thử Pytest/Vitest (81 + 77 cases) và cấu hình Docker/Nginx đều do thành viên trực tiếp viết, đọc hiểu, kiểm chứng và chịu trách nhiệm hoàn toàn."*
- **Bằng chứng mở ngay trong Repo:**
  - `Proposal/C1SE.60 AI_USAGE_DISCLOSURE_STATEMENT_Smart_Study.docx` (bảng khai báo tỷ lệ 15% / 10% / 20% / 15%).

---

### Câu E3: Nếu Hội đồng yêu cầu mở ngay một module bất kỳ trên IDE để giải thích từng dòng hoặc thử sửa một tham số ngay tại chỗ, nhóm sẵn sàng thực hiện như thế nào?

- **Ý đồ của Hội đồng:** Kiểm tra mức độ nắm code thực tế của cả nhóm (tránh tình trạng thuê ngoài hoặc copy không hiểu).
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, nhóm hoàn toàn sẵn sàng ạ. Nhóm đã chuẩn bị sẵn bản đồ truy vết từng module từ UI React xuống FastAPI, PostgreSQL và ChromaDB. Nếu Thầy/Cô muốn xem cơ chế chống ảo giác, em có thể mở ngay `backend/app/rag/retriever.py`; nếu xem sinh câu hỏi Quiz và chống lộ đáp án có `backend/app/services/quiz_service.py` và `schemas/quiz.py`; nếu xem xóa đồng bộ 3 lớp có `backend/app/services/document_service.py`. Nếu Thầy/Cô yêu cầu thay đổi thử một tham số như `cosine_threshold` hoặc test biên, chúng em có thể chỉnh ngay trên UI Admin hoặc chạy lại Pytest kiểm chứng trực tiếp tại chỗ."*
- **Bằng chứng mở ngay trong Repo:**
  - `docs/defense_kit/02_CODEBASE_TRACEABILITY_MAP.md` (Bảng tra cứu nhanh 5 giây & Bản đồ 7 Module).

---

### Câu E4: (Phòng thủ nâng cao) Tại sao trong tài liệu đề cương/README ban đầu ghi `chunk_size = 400`, ngưỡng Cosine `0.55` hay `55` câu Benchmark, nhưng trong mã nguồn đang chạy thực tế lại là `600`, `0.50` và `58` câu?

- **Ý đồ của Hội đồng:** Thầy/Cô đọc kỹ báo cáo giấy và phát hiện độ vênh với hệ thống đang demo — kiểm tra xem nhóm có hiểu lịch sử tiến hóa của code hay không.
- **Câu trả lời chuẩn xác, tự tin (30–60 giây):**
  > *"Thưa Thầy/Cô, cảm ơn Thầy/Cô đã đối chiếu rất chi tiết ạ. Những thông số `400`, ngưỡng `0.55` hay `55` câu là thiết kế baseline ở các Sprint đầu trong tài liệu đề cương. Trong quá trình tinh chỉnh thực nghiệm ở các Sprint cuối trước bảo vệ, nhóm nhận thấy hai điểm quan trọng: thứ nhất, nâng `chunk_size` lên `600` (`overlap = 100`) bằng `PyMuPDF` giúp giữ trọn vẹn các đoạn giải thích học thuật dài hơn mà không cắt cụt công thức; thứ hai, nhóm hạ cutoff thô trong config xuống `0.50` kết hợp hiệu chuẩn dải điểm hiển thị về `[0.55, 0.97]` trong `compute_grounded_similarity` và bổ sung thêm **3 câu bẫy cận miền (`near_domain`)** nâng tập `CMU-SE 450` lên `58` câu (tổng `94` câu 3 môn) để kiểm tra gắt gao hơn khả năng chống ảo giác. Bộ hồ sơ bảo vệ hôm nay được nhóm đối soát khớp 100% với mã nguồn đang chạy thực tế."*
- **Bằng chứng mở ngay trong Repo:**
  - `backend/app/config.py` (`CHUNK_SIZE=600`, `CHUNK_OVERLAP=100`, `SIMILARITY_THRESHOLD=0.50`).
  - `backend/app/rag/retriever.py` (dải hiệu chuẩn `[0.55, 0.97]`).
  - `backend/data/ground_truth_eval.json` (58 câu, gồm nhóm `near_domain`), `ground_truth_eval_se403.json` (18 câu), `ground_truth_eval_se433.json` (18 câu).
