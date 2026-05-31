# Query Refinement Agent - Hướng Dẫn Chi Tiết

## 🎯 Mục Đích

QueryRefinementAgent được thêm vào để **giải quyết vấn đề các agent không hiểu rõ ý của người dùng**, dẫn đến kết quả tìm kiếm bị sai.

### Vấn Đề Trước Đây
- Người dùng nhập từ khóa "mediapine" nhưng agent tìm thấy "mediapipe" (khác nhau hoàn toàn)
- Từ khóa có nghĩa chuyên biệt mà search engine không hiểu
- Câu hỏi dài dòng không được tối ưu hóa thành query tìm kiếm hiệu quả
- Không có lớp xử lý trước để làm rõ ý định người dùng

### Giải Pháp
**QueryRefinementAgent** chạy ở bước **Step 0** trong pipeline:

```
User Input
    ↓
[QueryRefinementAgent] ← Hiểu ý intent, tạo optimized queries
    ↓
[SearchAgent] ← Sử dụng primary query từ agent trên
    ↓
[SummaryAgent] ← Tóm tắt kết quả
    ↓
[WriterAgent] ← Viết báo cáo
```

## 🔄 Quy Trình Hoạt Động

### Bước 1: Người Dùng Nhập Từ Khóa
```
Input: "mediapine"
```

### Bước 2: QueryRefinementAgent Phân Tích
Agent sử dụng LLM (Gemini) để:
1. **Nhận diện loại query**: Tên sản phẩm? Thuật ngữ kỹ thuật? Câu hỏi chung?
2. **Phát hiện nhầm lẫn tiềm ẩn**: 
   - "mediapine" có phải "MediaPipe" không? 
   - "mediapine" là gì chính xác?
3. **Tạo queries tối ưu**: 
   - Query chính (strict): Chính xác hơn
   - Query phụ (mở rộng): Nếu query chính quá hẹp
   - Query context: Nếu cần thêm background

### Bước 3: Lựa Chọn Query Tốt Nhất
- Agent chọn **primary query** (priority 1) để SearchAgent sử dụng
- Các queries phụ có thể dùng nếu cần

### Output (JSON)
```json
{
  "user_intent": "Tìm hiểu về một công cụ hoặc dự án tên 'mediapine'",
  "query_type": "tên sản phẩm",
  "main_keywords": ["mediapine"],
  "potential_confusion": "Có thể nhầm lẫn với 'MediaPipe' (công cụ khác của Google)",
  "context_needed": "Cần xác định: mediapine là công cụ, library hay dự án gì?",
  "optimized_queries": [
    {
      "query": "mediapine tool definition",
      "priority": 1,
      "reason": "Tìm định nghĩa chính xác của mediapine"
    },
    {
      "query": "mediapine vs MediaPipe difference",
      "priority": 2,
      "reason": "Nếu query chính không tìm thấy, so sánh với MediaPipe có thể giúp"
    },
    {
      "query": "mediapine github repository",
      "priority": 3,
      "reason": "Tìm repository chính thức nếu nó là dự án mã nguồn mở"
    }
  ]
}
```

## 💡 Ví Dụ Thực Tế

### Ví Dụ 1: Thuật Ngữ Kỹ Thuật Được Hiểu Rõ
**Input**: `"transformer attention mechanism"`
**Output**: 
```
Intent: Hiểu về cơ chế attention trong Transformer models
Primary Query: "transformer attention mechanism explanation"
```

### Ví Dụ 2: Từ Khóa Rối
**Input**: `"best practices for async javascript"`
**Output**:
```
Intent: Tìm best practices khi viết async code trong JavaScript
Primary Query: "async await JavaScript best practices"
Query 2: "promises callbacks async patterns"
```

### Ví Dụ 3: Tên Sản Phẩm Không Rõ
**Input**: `"duckdb"`
**Output**:
```
Intent: Tìm hiểu về DuckDB (database)
Potential Confusion: Không nhầm lẫn với "duck type" hay "duck language"
Primary Query: "DuckDB database engine"
Context Needed: Xác nhận DuckDB là SQL database engine, không liên quan đến "duck typing"
```

## 🛠️ Tích Hợp Vào Code

### Trong Orchestrator
```python
from agents.query_refinement_agent import QueryRefinementAgent

class ResearchOrchestrator:
    def __init__(self):
        self.query_refinement_agent = QueryRefinementAgent()
        self.search_agent = SearchAgent()
        # ...

    async def conduct_research(self, topic: str, max_results: int = 5):
        # Step 0: Refine query
        refined = await self.query_refinement_agent.refine(topic)
        primary_query = refined.get_primary_query()
        
        # Step 1: Search using refined query
        search_results = await self.search_agent.search(primary_query, max_results)
        # ...
```

### Truy Cập Kết Quả Refinement
```python
# Từ QueryRefinementResult:
result.get_primary_query()      # Lấy query chính
result.get_all_queries()         # Lấy tất cả queries theo thứ tự
result.user_intent               # Ý định người dùng
result.potential_confusion       # Cảnh báo nhầm lẫn
result.context_needed            # Context cần biết
```

## ⚡ Lợi Ích

| Vấn Đề | Giải Pháp | Kết Quả |
|--------|----------|--------|
| Từ khóa không rõ ràng | LLM phân tích intent | Query chính xác hơn |
| Nhầm lẫn với thuật ngữ tương tự | Agent phát hiện & cảnh báo | Tránh nhầm lẫn |
| Câu hỏi dài | Agent tạo query ngắn, hiệu quả | Tìm kiếm nhanh hơn |
| Không biết context | Agent yêu cầu context nếu cần | Kết quả phù hợp hơn |

## 🔍 Debug & Monitoring

Agent in log để bạn theo dõi:
```
[QueryRefinementAgent] Intent: Tìm hiểu về công cụ X
[QueryRefinementAgent] Optimized queries: ['query1', 'query2', ...]
```

Từ Frontend, bạn có thể xem:
```json
{
  "refined_intent": "Tìm hiểu về...",
  "search_query_used": "actual query that SearchAgent used"
}
```

## 📝 Ghi Chú

- **LLM sử dụng**: Gemini 2.0 Flash (nhanh, hiểu tốt)
- **Temperature**: 0.3 (deterministic, không quá creative)
- **Fallback**: Nếu LLM lỗi, sử dụng original query
- **Cost**: Mỗi request = 1 LLM call thêm (trước khi search)

## 🚀 Cách Sử Dụng

Không cần thay đổi gì ở frontend! System tự động:
1. Nhận keyword từ người dùng
2. Refine nó qua QueryRefinementAgent
3. Sử dụng primary query để search
4. Trả về report kèm intent được hiểu

Nếu muốn, frontend có thể hiển thị `refined_intent` để người dùng biết agent hiểu ý họ thế nào.
