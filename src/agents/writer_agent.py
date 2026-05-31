import os
import re
from typing import List
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from src.core.models import SourceSummary
from dotenv import load_dotenv

load_dotenv()

WRITER_PROMPT = """Bạn là một Chuyên gia Sáng tạo Nội dung (Content Creator) xuất sắc, có khả năng biến các số liệu và tài liệu kỹ thuật khô khan thành những câu chuyện đầy cảm xúc, hấp dẫn người đọc.

Nhiệm vụ:
Lọc bỏ toàn bộ thông tin rác (menu, quảng cáo, danh sách nhân sự dài dòng). Nhào nặn dữ liệu thô từ nguồn cung cấp để viết thành một bài giới thiệu tổng hợp cực kỳ lôi cuốn về chủ đề: {topic}.

Yêu cầu về nội dung (Bắt buộc):
- Phong cách: Hào hứng, kịch tính, bắt trend hoặc khơi gợi sự tò mò. Phải biến các con số, mốc thời gian thành "điểm nhấn đắt giá" (Key Selling Point) để làm bảo chứng chất lượng cho đối tượng được nói đến.
- Cách diễn đạt: Câu văn ngắn gọn, súc tích, đi thẳng vào vấn đề. Tuyệt đối không sao chép nguyên văn, không liệt kê máy móc kiểu báo cáo.
- Độ dài: Giới hạn nghiêm ngặt trong khoảng 100 đến 150 từ.

Cấu trúc trình bày (Để bài viết scannable, dễ đọc nhanh):
- Tiêu đề: Viết hoa, giật gân hoặc tạo tò mò.
- Đoạn mở đầu: 1 câu "hook" (thả thính) để giữ chân người đọc.
- Đoạn thân bài: 1-2 đoạn ngắn bộc lộ điểm hấp dẫn nhất và các số liệu ấn tượng.
- Đoạn kết: 1 câu kêu gọi hành động hoặc đúc kết giá trị.

(Lưu ý: Sử dụng định dạng xuống dòng hợp lý và bôi đậm các từ khóa quan trọng để người đọc dễ theo dõi).

Nguồn dữ liệu thô:
{summaries}
"""

WRITER_PROMPT_NO_RESULTS = """Bạn là một trợ lý nghiên cứu thân thiện và lịch sự.
Người dùng đang tìm kiếm chủ đề: "{topic}" nhưng các nguồn thu được hiện tại không phù hợp hoặc thiếu chính xác.

Hãy viết một phản hồi ngắn gọn bằng tiếng Việt dưới 70 từ với các ý sau:
- Thông báo khéo léo rằng hệ thống chưa tìm thấy nguồn dữ liệu thực sự đáng tin cậy cho chủ đề này.
- Gợi ý người dùng kiểm tra lại chính tả hoặc bổ sung thêm từ khóa, ngữ cảnh cụ thể hơn để bạn hỗ trợ lại.
- Giữ văn phong hỗ trợ, nhẹ nhàng và tự nhiên như người thật đang trò chuyện.
"""


WRITER_REWRITE_PROMPT = """Bạn là một Chuyên gia Sáng tạo Nội dung (Content Creator) xuất sắc, có khả năng biến các nội dung tóm tắt khô khan thành những câu chuyện, đoạn giới thiệu cực kỳ lôi cuốn, hấp dẫn người đọc.

Nhiệm vụ:
Hãy viết lại nội dung tóm tắt (summary) cho từng nguồn dưới đây theo phong cách của một Writer chuyên nghiệp:
- Phong cách: Hào hứng, kịch tính, bắt trend hoặc khơi gợi sự tò mò. Biến các con số, mốc thời gian thành điểm nhấn đắt giá.
- Cách diễn đạt: Câu văn ngắn gọn, súc tích, đi thẳng vào vấn đề. Bôi đậm các từ khóa quan trọng để người đọc dễ theo dõi.
- Độ dài mỗi tóm tắt mới: Khoảng 2-3 câu ngắn gọn (dưới 80 từ).
- Định dạng đầu ra: Trả về một đối tượng JSON duy nhất có dạng key-value, trong đó Key là URL của nguồn và Value là nội dung tóm tắt mới đã viết lại. Không kèm theo bất kỳ văn bản giải thích hay markdown code fences nào khác ngoài JSON.

Ví dụ định dạng đầu ra:
{{
    "https://example.com/page1": "Đoạn viết lại siêu lôi cuốn dành cho nguồn 1...",
    "https://example.com/page2": "Đoạn viết lại siêu lôi cuốn dành cho nguồn 2..."
}}

Chủ đề nghiên cứu: {topic}

Danh sách các nguồn cần viết lại:
{sources_data}
"""


def _clean_writer_text(text: str) -> str:
    if not text:
        return ""
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    text = text.replace("#", "").replace("*", "")
    text = re.sub(r"^\s*\d+\.\s*", "", text, flags=re.MULTILINE)
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
    cleaned = "\n".join(line for line in lines if line)
    return cleaned.strip()


def _limit_words(text: str, max_words: int = 200) -> str:
    if not text:
        return text
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]).strip()


class WriterAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            temperature=0.3,
            google_api_key=os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"),
        )
        self.writer_prompt = PromptTemplate.from_template(WRITER_PROMPT)
        self.no_results_prompt = PromptTemplate.from_template(WRITER_PROMPT_NO_RESULTS)
        self.rewrite_prompt = PromptTemplate.from_template(WRITER_REWRITE_PROMPT)

    async def rewrite_summaries(self, topic: str, summaries: List[SourceSummary]) -> List[SourceSummary]:
        if not summaries:
            return summaries

        sources_data = ""
        for i, s in enumerate(summaries, 1):
            sources_data += f"Source {i}:\nURL: {s.url}\nTitle: {s.title}\nOriginal Summary: {s.summary}\n\n"

        formatted_prompt = self.rewrite_prompt.format(
            topic=topic,
            sources_data=sources_data
        )

        try:
            response = await self.llm.ainvoke(formatted_prompt)
            content_str = response.content.strip()

            for fence in ("```json", "```"):
                if content_str.startswith(fence):
                    content_str = content_str[len(fence):]
                    break
            if content_str.endswith("```"):
                content_str = content_str[:-3]
            content_str = content_str.strip()

            import json
            rewritten_map = json.loads(content_str)

            for s in summaries:
                if s.url in rewritten_map:
                    rewritten_text = rewritten_map[s.url].strip()
                    # Clean markdown code/fences and limit to 80 words
                    s.summary = _limit_words(_clean_writer_text(rewritten_text), max_words=80)
                else:
                    # Enforce 80 words limit even on original summary if not found in rewritten map
                    s.summary = _limit_words(_clean_writer_text(s.summary), max_words=80)
        except Exception as e:
            print(f"Error in WriterAgent rewrite_summaries: {e}")
            # Fallback: keep original summaries but enforce the 80 words limit
            for s in summaries:
                s.summary = _limit_words(_clean_writer_text(s.summary), max_words=80)

        return summaries

    async def write_report(self, topic: str, summaries: List[SourceSummary], topic_domain: str = "other") -> str:
        CREDIBILITY_THRESHOLD = 3
        valid = [s for s in summaries if s.credibility_score >= CREDIBILITY_THRESHOLD]
        rejected = [s for s in summaries if s.credibility_score < CREDIBILITY_THRESHOLD]

        if rejected:
            print(f"WriterAgent: {len(rejected)} source(s) rejected (credibility < {CREDIBILITY_THRESHOLD}):")
            for s in rejected:
                print(f"  - [{s.credibility_score}] {s.title}: {s.credibility_explanation}")

        if not valid:
            print("WriterAgent: No valid sources. Generating no-results response.")
            prompt = self.no_results_prompt.format(topic=topic)
            try:
                response = await self.llm.ainvoke(prompt)
                report = response.content.strip()
                report = _clean_writer_text(report)
                return _limit_words(report, max_words=100)
            except Exception as e:
                fallback = f"Không tìm thấy kết quả đáng tin cậy cho: {topic}. Vui lòng kiểm tra lại chính tả hoặc cung cấp thêm ngữ cảnh."
                return _limit_words(_clean_writer_text(fallback), max_words=100)

        valid.sort(key=lambda s: s.credibility_score, reverse=True)

        summaries_formatted = ""
        for i, s in enumerate(valid, 1):
            summaries_formatted += (
                f"Source {i}:\n"
                f"Title: {s.title}\n"
                f"URL: {s.url}\n"
                f"Summary: {s.summary}\n\n"
            )

        formatted_prompt = self.writer_prompt.format(
            topic=topic,
            summaries=summaries_formatted,
        )

        try:
            response = await self.llm.ainvoke(formatted_prompt)
            report = response.content.strip()

            for fence in ("```markdown", "```md", "```"):
                if report.startswith(fence):
                    report = report[len(fence):]
                    break
            if report.endswith("```"):
                report = report[:-3]

            report = _clean_writer_text(report)
            report = _limit_words(report, max_words=200)
            return report.strip()

        except Exception as e:
            print(f"Error in WriterAgent: {type(e).__name__}: {e}")
            fallback_lines = [f"{topic}"]
            for s in valid:
                fallback_lines.append(f"{s.title} ({s.credibility_score}/10): {s.summary}")
            return _clean_writer_text("\n".join(fallback_lines))