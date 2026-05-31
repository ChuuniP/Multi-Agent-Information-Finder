# Multi-Agent Information Finder

Multi-Agent Information Finder là một nền tảng nghiên cứu thông minh, sử dụng kiến trúc multi-agent để tìm kiếm, phân tích và tổng hợp thông tin chất lượng từ nhiều nguồn.

## Tổng quan

Dự án được thiết kế nhằm giúp người dùng:
- Tìm kiếm nguồn thông tin phù hợp bằng cách tối ưu câu truy vấn.
- Làm sạch và phân tích nội dung thô từ web.
- Tóm tắt và đánh giá độ tin cậy từng nguồn.
- Tổng hợp kết quả thành báo cáo tiếng Việt rõ ràng, dễ đọc.

## Điểm nổi bật

- Kiến trúc agent rõ ràng: `QueryRefinementAgent`, `SearchAgent`, `SummaryAgent`, `WriterAgent`.
- Backend FastAPI chuyên trách điều phối luồng nghiên cứu.
- Frontend Streamlit thân thiện cho người dùng cuối.
- Mô hình dữ liệu Pydantic để bảo đảm đầu vào/đầu ra nhất quán.
- Thiết kế dễ mở rộng để thêm nguồn tìm kiếm, agent mới hoặc logic lọc nâng cao.

## Cấu trúc dự án

- `backend/api/` – Backend FastAPI và API endpoint.
  - `main.py` – Entrypoint cho server FastAPI.
  - `routes.py` – Định nghĩa các endpoint nghiên cứu.
- `frontend/` – Giao diện Streamlit.
  - `app.py` – Ứng dụng frontend chính.
- `src/` – Thư mục nguồn chính.
  - `src/agents/` – Các agent xử lý tìm kiếm, tóm tắt, và viết báo cáo.
  - `src/core/` – Mô hình dữ liệu và orchestrator điều phối workflow.
  - `src/utils/` – Tiện ích chung, ví dụ xuất PDF hoặc xử lý prompt.
- `tests/` – Tập hợp test mẫu và kịch bản kiểm tra cơ bản.
- `docs/` – Tài liệu tham khảo và hướng dẫn phụ.
- `archive/experimental/` – File thử nghiệm và prototype cũ.

## Yêu cầu

- Python 3.11 hoặc mới hơn
- `pip` đã được cập nhật

## Cài đặt nhanh

1. Mở terminal trong thư mục dự án:
   ```powershell
   cd "E:\Antigravity\Multi-Agent Information Finder"
   ```

2. Tạo và kích hoạt môi trường ảo:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Cài đặt dependency:
   ```powershell
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

## Cấu hình môi trường

Tạo file `.env` tại thư mục gốc với nội dung tương tự:

```env
HOST=127.0.0.1
PORT=8000
GEMINI_API_KEY=your_gemini_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

> Nếu bạn không sử dụng Gemini hoặc Tavily, hãy điều chỉnh logic agent hoặc thay API key phù hợp.

## Chạy dự án

### Backend

```powershell
python -m backend.api.main
```

Hoặc dùng Uvicorn trực tiếp:

```powershell
uvicorn backend.api.main:app --reload
```

Sau đó truy cập:
- `http://127.0.0.1:8000`
- `http://127.0.0.1:8000/api/research`
- `http://127.0.0.1:8000/docs`

### Frontend

```powershell
streamlit run frontend/app.py
```

Mở trình duyệt theo URL Streamlit cung cấp, thường là `http://localhost:8501`.

## Kiểm thử

Chạy các script test cơ bản bằng cách:

```powershell
python tests/test_agents.py
python tests/test_query_refinement.py
```

## Ghi chú

- `docs/QUERY_REFINEMENT_GUIDE.md` chứa hướng dẫn tinh chỉnh truy vấn.
- `archive/experimental/` lưu các prototype và thử nghiệm không còn dùng trực tiếp.
- Nếu muốn đổi cơ chế tìm kiếm hoặc LLM, hãy chỉnh sửa `src/agents/*.py`.

## Mở rộng

Bạn có thể mở rộng dự án bằng cách:
- Thêm agent mới cho phân loại chủ đề hoặc phân tích cảm xúc.
- Bổ sung nguồn tìm kiếm khác hoặc thay đổi API tìm kiếm.
- Tạo giao diện frontend nâng cao với bộ lọc kết quả và báo cáo xuất file.

## Liên hệ

Dự án là một nền tảng nghiên cứu tự động, phù hợp cho nghiên cứu nội dung, tổng hợp tin tức và tạo báo cáo nhanh. Nếu cần hỗ trợ, xem kỹ code tại `src/` và `backend/api/`.
