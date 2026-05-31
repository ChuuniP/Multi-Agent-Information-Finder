# Multi-Agent Research Assistant

Multi-Agent Research Assistant là một ứng dụng nghiên cứu tự động, kết hợp nhiều agent chuyên biệt để tìm kiếm, phân tích và tóm tắt nội dung web theo ngữ cảnh. Hệ thống được thiết kế để giúp người dùng thu thập nhanh thông tin từ nhiều nguồn, tự động loại bỏ nhiễu và tạo báo cáo ngắn gọn, tự nhiên.

## Điểm nổi bật

- Multi-agent architecture: phân tách rõ ràng các agent chịu trách nhiệm tìm kiếm (`SearchAgent`), tóm tắt nguồn (`SummaryAgent`) và viết báo cáo tổng hợp (`WriterAgent`).
- Clean input pipeline: xử lý và loại bỏ thẻ Markdown, ảnh Base64, link thô trước khi gửi nội dung đến LLM.
- Factual-first summarization: đảm bảo không tự ý sửa tên nhân sự, giữ nguyên thông tin chính xác từ nguồn.
- Natural Vietnamese output: output được điều chỉnh để đọc tự nhiên, ngắn gọn và dễ hiểu, không sao chép nguyên văn.
- Frontend Streamlit nhẹ và backend FastAPI để triển khai nhanh, dễ mở rộng.

## Kiến trúc dự án

- `app.py` – ứng dụng Streamlit để tương tác với người dùng và trình bày kết quả.
- `api/main.py` – điểm vào backend FastAPI.
- `api/routes.py` – định nghĩa endpoint API cho truy vấn nghiên cứu.
- `agents/` – thư mục chứa các module agent chính:
  - `search_agent.py` – tìm kiếm nội dung thô và làm sạch dữ liệu.
  - `summary_agent.py` – tóm tắt nguồn, đánh giá độ phù hợp và độ tin cậy.
  - `writer_agent.py` – tạo báo cáo tổng hợp cuối cùng.
- `core/` – định nghĩa mô hình dữ liệu và điều phối luồng:
  - `models.py` – định nghĩa các model Pydantic.
  - `orchestrator.py` – điều phối gọi agent tuần tự và kết hợp kết quả.
- `utils/` – hỗ trợ tiện ích như xuất PDF và prompt thông minh.

## Công nghệ sử dụng

- Python 3.11
- Streamlit
- FastAPI
- LangChain Google Gemini (thông qua `langchain_google_genai`)
- `python-dotenv` để cấu hình môi trường
- `httpx` cho gọi API không đồng bộ
- `pydantic` để validate dữ liệu

## Cài đặt nhanh

1. Mở terminal tại thư mục dự án:
   ```powershell
   cd "e:\Antigravity\Multi-Agent Research Assistant"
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

Tạo file `.env` tại thư mục gốc nếu cần và thêm cấu hình cơ bản:

```env
HOST=127.0.0.1
PORT=8000
GEMINI_API_KEY=your_gemini_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

> Lưu ý: nếu bạn không sử dụng Gemini hay Tavily, hãy cập nhật logic agent tương ứng hoặc thay bằng khoá API phù hợp.

## Chạy dự án

### Backend

```powershell
python api/main.py
```

Mặc định backend sẽ chạy tại:
- `http://127.0.0.1:8000`
- API endpoint: `http://127.0.0.1:8000/api/research`
- Swagger UI: `http://127.0.0.1:8000/docs`

### Frontend

```powershell
streamlit run app.py
```

Mở trình duyệt theo URL Streamlit cung cấp, ví dụ `http://localhost:8501`.

## Luồng hoạt động

1. Người dùng nhập chủ đề nghiên cứu trên giao diện Streamlit.
2. `SearchAgent` tìm kiếm dữ liệu thô từ API tìm kiếm và làm sạch nhiễu.
3. `SummaryAgent` đánh giá phù hợp với chủ đề, tóm tắt nội dung và gán điểm độ tin cậy.
4. `WriterAgent` tổng hợp các bản tóm tắt đã lọc thành một báo cáo ngắn gọn, tự nhiên.
5. Kết quả được trả về và hiển thị trên giao diện.

## Lưu ý vận hành

- Đảm bảo các biến `GEMINI_API_KEY` và `TAVILY_API_KEY` được cấu hình đúng.
- Nếu chạy backend trên cổng khác, cập nhật cổng trong Streamlit hoặc `.env` phù hợp.
- Kiểm tra lại phần `agents/summary_agent.py` nếu bạn muốn điều chỉnh quy tắc tóm tắt và độ dài output.

## Mở rộng

Dự án có thể mở rộng dễ dàng bằng cách:
- thêm agent mới cho phân loại chủ đề, phân tích cảm xúc, hoặc trích xuất bảng biểu;
- thay thế hoặc bổ sung nguồn tìm kiếm khác;
- mở rộng frontend bằng chức năng lọc kết quả theo độ tin cậy.

## Tác giả

Dự án được xây dựng như một đồ án nghiên cứu về hệ thống multi-agent trong xử lý ngôn ngữ tự nhiên và tự động hoá tổng hợp thông tin. Nếu bạn cần hỗ trợ hoặc mở rộng tính năng, vui lòng tham khảo mã nguồn trong thư mục `agents/` và `core/`.
