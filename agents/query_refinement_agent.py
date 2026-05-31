import os
import json
from typing import List, Dict
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv

load_dotenv()

# PROMPT ĐÃ ĐƯỢC NÂNG CẤP ĐỂ ĐỊNH HƯỚNG CHUYÊN BIỆT CHỦ ĐỀ (TOPIC DOMAIN)
REFINE_QUERY_PROMPT = """
Bạn là một chuyên gia tối ưu hóa truy vấn tìm kiếm (Search Query Optimization Expert) cấp cao.

NHIỆM VỤ CỦA BẠN:
Phân tích từ khóa (user_query) do người dùng nhập vào, hiểu rõ ý định thực sự của họ và biên dịch nó thành các câu lệnh tìm kiếm tối ưu nhất cho công cụ tìm kiếm Tavily/Google. Đồng thời, xác định chính xác lĩnh vực/chủ đề mà người dùng đang hướng tới để định hướng cho hệ thống xử lý chuyên sâu.

CÁC QUY TẮC PHÂN LOẠI CHỦ ĐỀ CHUYÊN BIỆT (BẮT BUỘC):
Xác định "topic_domain" dựa trên các tiêu chí sau:
- "academic": Nếu truy vấn thuộc lĩnh vực nghiên cứu khoa học, công nghệ chuyên sâu, thuật toán, mạng neural, y học, luật pháp hoặc tài liệu nghiên cứu học thuật.
- "world_news": Nếu truy vấn liên quan đến tin tức thế giới, thời sự quốc tế, các sự kiện toàn cầu đang diễn ra hoặc thông tin cụ thể ở nước ngoài.
- "domestic_news": Nếu truy vấn liên quan đến tin tức thời sự, sự kiện, kinh tế, xã hội, chính trị hoặc thông tin cụ thể trong nước Việt Nam.
- "other": Nếu không thuộc các nhóm trên.

CÁC QUY TẮC TỐI ƯU TRUY VẤN:
1. SỬA LỖI & TÁCH TỪ: Nếu phát hiện từ khóa bị viết dính liền do gõ sai (ví dụ: "mediapine"), hãy phân tích ngữ cảnh để tách từ thành "mediapipe" hoặc định danh thực thể chính xác.
2. ÉP CHÍNH XÁC (EXACT MATCH): 
   - Nếu từ khóa là một thuật ngữ chuyên ngành đặc biệt, tên dự án, mã lỗi, hoặc tên thương hiệu độc nhất: Hãy CHỦ ĐỘNG bọc cụm từ đó trong dấu nháy kép (ví dụ: "FastAPI") tại query chính để ép tìm kiếm chính xác, chặn việc bộ lọc tự động sửa từ của Google.
   - Nếu từ khóa là một câu hỏi dài hoặc mô tả chung chung: GIỮ NGUYÊN, KHÔNG bọc dấu nháy kép.
3. THỜI GIAN (RECENCY): Nếu người dùng tìm kiếm các nội dung mang tính xu hướng, công nghệ mới (có các từ như trending, latest, mới nhất, cập nhật...), hãy tự động thêm năm "2026" vào query nếu hợp lý.

INPUT (Từ khóa gốc của người dùng):
"{user_query}"

ĐỊNH DẠNG PHẢN HỒI (BẮT BUỘC LÀ JSON THUẦN, KHÔNG CÓ MARKDOWN FENCES TRIPLE BACKTICKS):
{{
  "user_intent": "Mô tả ngắn gọn bằng tiếng Việt về ý định thực sự của người dùng",
  "topic_domain": "academic / world_news / domestic_news / other",
  "query_type": "technical_term / brand_name / general_question / other",
  "main_keywords": ["keyword1", "keyword2"],
  "potential_confusion": "Mô tả sự nhầm lẫn hoặc lỗi chính tả/dính chữ đã được phát hiện và xử lý (hoặc null)",
  "context_needed": "Ngữ cảnh bổ sung nếu cần (hoặc null)",
  "optimized_queries": [
    {{
      "query": "Chuỗi câu lệnh tìm kiếm chính thức (đã áp dụng quy tắc bọc nháy kép hoặc sửa lỗi dính chữ nếu cần)",
      "priority": 1,
      "reason": "Tại sao câu lệnh này đem lại kết quả tốt nhất"
    }},
    {{
      "query": "Chuỗi câu lệnh mở rộng hoặc thêm ngữ cảnh nền (nếu cần, nếu không cần có thể bỏ qua)",
      "priority": 2,
      "reason": "Tại sao cần câu lệnh phụ này"
    }}
  ]
}}
"""

class QueryRefinementResult:
    def __init__(self, data: Dict):
        self.user_intent = data.get("user_intent", "")
        self.topic_domain = data.get("topic_domain", "other")  # Lưu trữ chủ đề học thuật hoặc chủ đề khác
        self.query_type = data.get("query_type", "")
        self.main_keywords = data.get("main_keywords", [])
        self.potential_confusion = data.get("potential_confusion")
        self.context_needed = data.get("context_needed")
        self.optimized_queries = data.get("optimized_queries", [])
    
    def get_primary_query(self) -> str:
        """Lấy query chính (priority 1)"""
        for q in self.optimized_queries:
            if q.get("priority") == 1:
                return q.get("query", "")
        return self.optimized_queries[0].get("query", "") if self.optimized_queries else ""
    
    def get_all_queries(self) -> List[str]:
        """Lấy tất cả queries theo thứ tự priority"""
        sorted_q = sorted(self.optimized_queries, key=lambda x: x.get("priority", 999))
        return [q.get("query", "") for q in sorted_q if q.get("query")]
    
    def __repr__(self):
        return f"QueryRefinementResult(intent='{self.user_intent}', domain='{self.topic_domain}', queries={self.get_all_queries()})"


class QueryRefinementAgent:
    def __init__(self):
        api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            google_api_key=api_key,
            temperature=0.2,  # Giảm xuống 0.2 để tăng độ chính xác cấu trúc
            max_retries=2,
            model_kwargs={"response_format": {"type": "json_object"}}  # Ép Gemini trả về JSON thuần ở tầng API
        )
    
    async def refine(self, user_query: str) -> QueryRefinementResult:
        prompt = PromptTemplate.from_template(REFINE_QUERY_PROMPT)
        formatted_prompt = prompt.format(user_query=user_query)
        
        try:
            response = self.llm.invoke(formatted_prompt)
            response_text = response.content.strip()
            
            # Parse JSON trực tiếp bảo mật hơn
            data = json.loads(response_text)
            result = QueryRefinementResult(data)
            
            print(f"[QueryRefinementAgent] Intent: {result.user_intent}")
            print(f"[QueryRefinementAgent] Domain Detected: {result.topic_domain}")
            print(f"[QueryRefinementAgent] Optimized queries: {result.get_all_queries()}")
            
            return result
            
        except json.JSONDecodeError as e:
            print(f"[QueryRefinementAgent] JSON parse error: {e}")
            print(f"[QueryRefinementAgent] Response: {response_text}")
            return QueryRefinementResult({
                "user_intent": "Fallback - Dùng truy vấn gốc",
                "topic_domain": "other",
                "query_type": "fallback",
                "main_keywords": [user_query],
                "optimized_queries": [{"query": user_query, "priority": 1, "reason": "Fallback do lỗi định dạng JSON"}]
            })
        except Exception as e:
            print(f"[QueryRefinementAgent] Error: {e}")
            return QueryRefinementResult({
                "user_intent": f"Error: {str(e)}",
                "topic_domain": "other",
                "query_type": "fallback",
                "main_keywords": [user_query],
                "optimized_queries": [{"query": user_query, "priority": 1, "reason": "Fallback do lỗi hệ thống"}]
            })