import os
import re
import httpx
from typing import List, Optional
from dotenv import load_dotenv
from src.core.models import SearchResult

load_dotenv()

# Giữ nguyên bộ lọc nhiễu nhưng cải tiến logic nới lỏng dòng
_NOISE_PATTERNS = re.compile(
    r"(subscribe to (our )?newsletter|stay connected|share\s*\n|"
    r"on this page\s*\n|navigation|cookie policy|privacy policy|"
    r"terms of (use|service)|all rights reserved|copyright ©|"
    r"follow us on|sign up for|related (posts?|articles?)|"
    r"you might also like|advertisement|sponsored|"
    r"[\w\s]+ in Google (AI|Developers) Blog[\s\n]*|"
    r"(read more|learn more|click here|see also)[\s:]+\S+)",
    re.IGNORECASE,
)

# Tập hợp các từ khóa dấu hiệu học thuật để SearchAgent tự quét bổ trợ nếu Orchestrator không truyền domain
_ACADEMIC_SIGNALS = re.compile(
    r"\b(framework|algorithm|architecture|neural|machine learning|deep learning|"
    r"computer vision|nlp|research|paper|dataset|benchmark|library|api|sdk|"
    r"protocol|theorem|equation|methodology|implementation|technical|"
    r"open.?source|inference|training|pipeline|transformer|diffusion|"
    r"embedding|vector|compiler|runtime|specification|whitepaper)\b",
    re.IGNORECASE,
)

# Danh sách nguồn tập trung theo yêu cầu
ACADEMIC_DOMAINS = [
    "arxiv.org", "researchgate.net", "scholar.google.com", "semanticscholar.org",
    "nature.com", "science.org", "springer.com", "ieeexplore.ieee.org",
    "pubmed.ncbi.nlm.nih.gov", "plos.org", "mdpi.com", "sciencedirect.com", "wiley.com"
]

WORLD_NEWS_DOMAINS = [
    "reuters.com", "apnews.com", "bbc.com", "cnn.com", "nytimes.com",
    "theguardian.com", "bloomberg.com", "cnbc.com", "aljazeera.com",
    "economist.com", "ft.com", "time.com", "wsj.com"
]

DOMESTIC_NEWS_DOMAINS = [
    "vnexpress.net", "tuoitre.vn", "thanhnien.vn", "vietnamnet.vn",
    "dantri.com.vn", "vtv.vn", "laodong.vn", "vietnamplus.vn",
    "nhandan.vn", "baochinhphu.vn"
]

def _clean_snippet(text: str) -> str:
    if not text:
        return ""

    # Loại bỏ hoàn toàn thẻ hình ảnh Markdown và HTML
    text = re.sub(r"!\[[^\]]*\]\([^\)]*\)", " ", text)
    text = re.sub(r"<img[^>]*>", " ", text)

    # Loại bỏ ảnh Base64 và các chuỗi data:image gây nhiễu Tokenizer
    text = re.sub(r"data:image\/[a-zA-Z0-9.+-]+;base64,[A-Za-z0-9+/=]+", " ", text)

    # Loại bỏ các link Markdown, giữ lại văn bản trong ngoặc vuông nếu có
    text = re.sub(r"\[([^\]]+)\]\((?:https?://|http?://|/)[^\)]+\)", r"\1", text)
    text = re.sub(r"\((?:https?://|http?://)[^\)]+\)", " ", text)

    # Loại bỏ URL trần và chuỗi icon/link hệ thống
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"www\.[^\s]+", " ", text)

    text = _NOISE_PATTERNS.sub(" ", text)

    # Giữ các dòng có nội dung hợp lý, tránh xóa những đoạn mô tả ngắn nhưng quan trọng
    lines = [l for l in text.splitlines() if len(l.strip()) >= 15]
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r" {2,}", " ", text)
    return text.strip()


def _build_query(topic: str, topic_domain: Optional[str] = None) -> str:
    """
    Tối ưu hóa câu lệnh tìm kiếm theo từng chủ đề xác định.
    """
    topic = topic.strip()
    words = topic.split()
    
    is_academic = (topic_domain == "academic") or bool(_ACADEMIC_SIGNALS.search(topic))

    if is_academic:
        if len(words) <= 3 and not topic.startswith('"'):
            return f'"{topic}" (documentation OR architecture OR technical specification OR library OR paper)'
        else:
            return f"{topic} research paper methodology analysis"

    if topic_domain in ["world_news", "domestic_news"]:
        # Tin tức thì giữ nguyên hoặc thêm từ khóa năm hiện tại nếu có yếu tố xu hướng
        topic_lower = topic.lower()
        time_kws = ["trending", "latest", "recent", "top", "best", "new", "mới nhất", "cập nhật", "nóng"]
        has_year = any(yr in topic_lower for yr in ["2023", "2024", "2025", "2026"])
        if any(kw in topic_lower for kw in time_kws) and not has_year:
            return f"{topic} 2026"
        return topic

    # Xử lý cho các chủ đề thông thường khác
    if len(words) > 4:
        return topic

    if not topic.startswith('"'):
        return f'"{topic}"'
    return topic


class SearchAgent:
    def __init__(self):
        self.api_key = os.getenv("TAVILY_API_KEY")

    async def search(self, topic: str, max_results: int = 5, topic_domain: Optional[str] = None) -> List[SearchResult]:
        """
        Kích hoạt tìm kiếm nâng cao với query được tối ưu chuyên biệt cho từng domain chủ đề.
        """
        if not self.api_key or self.api_key.startswith("your_"):
            print(f"Warning: TAVILY_API_KEY not set. Cannot search for: {topic}")
            return []

        max_results = min(max_results, 8)
        
        enhanced_query = _build_query(topic, topic_domain)
        print(f"[SearchAgent] Generated enhanced query: {enhanced_query} (Domain: {topic_domain})")

        # Xác định include_domains dựa trên topic_domain
        include_domains = None
        if topic_domain == "academic":
            include_domains = ACADEMIC_DOMAINS
        elif topic_domain == "world_news":
            include_domains = WORLD_NEWS_DOMAINS
        elif topic_domain == "domestic_news":
            include_domains = DOMESTIC_NEWS_DOMAINS

        payload = {
            "api_key": self.api_key,
            "query": enhanced_query,
            "search_depth": "advanced",
            "include_answer": False,
            "include_raw_content": True,
            "max_results": max_results,
        }
        if include_domains:
            payload["include_domains"] = include_domains
            print(f"[SearchAgent] Restricting search to domains: {include_domains}")

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    "https://api.tavily.com/search", json=payload, timeout=25.0
                )
                response.raise_for_status()
                data = response.json()

                # Nếu không tìm thấy kết quả từ các nguồn tập trung và có giới hạn domain, thử tìm kiếm rộng hơn
                if include_domains and (not data.get("results") or len(data.get("results")) == 0):
                    print(f"[SearchAgent] No results with included domains. Falling back to general search...")
                    payload.pop("include_domains", None)
                    response = await client.post(
                        "https://api.tavily.com/search", json=payload, timeout=25.0
                    )
                    response.raise_for_status()
                    data = response.json()

                results = []
                invalid_indicators = [
                    "no repositories found", "0 repos", "an error occurred",
                    "error loading", "failed to fetch", "404 not found",
                    "access denied", "page not found", "empty data",
                    "no data found", "connection refused", "timed out",
                ]

                for res in data.get("results", []):
                    title = res.get("title", "Untitled").strip()
                    snippet = res.get("content", "").strip()
                    url_res = res.get("url", "").strip()
                    raw = res.get("raw_content") or res.get("content") or snippet
                    cleaned = _clean_snippet(raw)

                    # Đối với tài liệu học thuật/API, độ dài tối thiểu có thể ngắn nhưng chất lượng cao, hạ xuống 50 ký tự
                    if len(cleaned) < 50:
                        print(f"Skipping extremely low-content source: {url_res}")
                        continue

                    content_lower = cleaned.lower()
                    title_lower = title.lower()
                    if any(ind in content_lower or ind in title_lower for ind in invalid_indicators):
                        print(f"Skipping error page: {url_res}")
                        continue

                    results.append(SearchResult(
                        url=url_res,
                        title=title,
                        content=cleaned[:6000],  # Tăng lên 6000 ký tự để lưu nhiều đặc tả kỹ thuật hơn
                        snippet=_clean_snippet(snippet)[:400],
                    ))

                if not results:
                    print(f"No valid results found for optimized query: {enhanced_query}")
                return results

            except Exception as e:
                print(f"Error calling Tavily for '{topic}': {e}")
                raise