import os
import re
import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from src.core.models import SearchResult, SourceSummary
from dotenv import load_dotenv

load_dotenv()

SUMMARIZE_PROMPT = """You are a savvy Content Curator and Trends Analyst. Analyze the source text, verify its relevance to the topic, and extract the most compelling elements suitable for a short viral post.

Research Topic (EXACT): "{topic}"
Topic Domain: "{topic_domain}"

Source Title: {title}
Source URL: {url}
Source Content:
{content}

Instructions:
- Strip all UI, ads, breadcrumbs, and raw code. Focus only on meaningful content.
- Check relevance: if the source is off-topic, set "entity_match" to false.
- Output: Respond ONLY with a JSON object containing exactly these keys: "entity_match" (true/false), "summary" (one or two punchy Vietnamese sentences), "key_points" (an array with 1-3 short strings). No other keys, no markdown fences, no commentary.

Example valid output (literal braces are shown here):
{{
    "entity_match": true,
    "summary": "Một câu ngắn hấp dẫn, kích thích tò mò về nội dung...",
    "key_points": ["Số ấn tượng đầu tiên", "Điểm nhấn quan trọng thứ hai"]
}}

Make sure the JSON is valid and parsable.
"""


def _clean_fallback_summary(text: str, max_chars: int = 350) -> str:
    if not text:
        return "Unable to summarize."
    text = _strip_markdown_noise(text)
    text = re.sub(r"\s+", " ", text.strip())
    if len(text) <= max_chars:
        return text
    truncated = text[:max_chars]
    last_punc = max(truncated.rfind('.'), truncated.rfind('?'), truncated.rfind('!'))
    if last_punc > max_chars // 2:
        return truncated[:last_punc + 1]
    return truncated.rstrip() + "..."


def _strip_markdown_noise(text: str) -> str:
    if not text:
        return ""
    text = re.sub(r"!\[[^\]]*\]\([^\)]*\)", " ", text)
    text = re.sub(r"<img[^>]*>", " ", text)
    text = re.sub(r"data:image\/[a-zA-Z0-9.+-]+;base64,[A-Za-z0-9+/=]+", " ", text)
    text = re.sub(r"\[([^\]]+)\]\((?:https?://|http?://|/)[^\)]+\)", r"\1", text)
    text = re.sub(r"\((?:https?://|http?://)[^\)]+\)", " ", text)
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"www\.[^\s]+", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _clean_summary_text(text: str) -> str:
    if not text:
        return ""
    text = text.replace("#", " ").replace("*", " ")
    text = re.sub(r"\s+", " ", text.strip())
    return text.strip()


def _limit_words(text: str, max_words: int = 200) -> str:
    if not text:
        return text
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]).strip()


def _extract_first_sentences(text: str, max_sentences: int = 3) -> str:
    if not text:
        return "Unable to summarize."
    normalized = re.sub(r"\s+", " ", text.strip())
    sentences = re.split(r'(?<=[.!?])\s+', normalized)
    summary_sentences = []
    for sentence in sentences:
        clean_sentence = sentence.strip()
        if clean_sentence:
            summary_sentences.append(clean_sentence)
            if len(summary_sentences) >= max_sentences:
                break
    if summary_sentences:
        return " ".join(summary_sentences).strip()
    return _clean_fallback_summary(normalized)


class SummaryAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            temperature=0.1,
            google_api_key=os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"),
        )
        self.prompt = PromptTemplate.from_template(SUMMARIZE_PROMPT)

    async def summarize_and_verify(
        self, result: SearchResult, topic: str, topic_domain: str = "other"
    ) -> SourceSummary:
        if not result.content or len(result.content.strip()) < 80:
            print(f"Warning: Insufficient content from {result.url}")
            return SourceSummary(
                url=result.url,
                title=result.title,
                summary="Content too short to summarize.",
                credibility_score=1,
                credibility_explanation="Source provided insufficient content.",
            )

        content = _strip_markdown_noise(result.content)
        content = re.sub(r"\s+", " ", content).strip()

        # Đã sửa lỗi: Truyền đầy đủ topic và topic_domain thực tế vào prompt
        formatted_prompt = self.prompt.format(
            topic=topic,
            topic_domain=topic_domain,
            title=result.title,
            url=result.url,
            content=content,
        )

        try:
            response = await self.llm.ainvoke(formatted_prompt)
            content_str = response.content.strip()

            for fence in ("```json", "```"):
                if content_str.startswith(fence):
                    content_str = content_str[len(fence):]
            if content_str.endswith("```"):
                content_str = content_str[:-3]
            content_str = content_str.strip()

            try:
                parsed = json.loads(content_str)
            except json.JSONDecodeError as je:
                print(f"JSON parse error for {result.url}: {je}. Raw: {content_str[:200]}")
                fallback_sum = _extract_first_sentences(result.content)
                return SourceSummary(
                    url=result.url,
                    title=result.title,
                    summary=fallback_sum,
                    credibility_score=3,
                    credibility_explanation="Auto-analysis failed; used a cleaned summary fallback.",
                )

            # Minimal expected output: entity_match, summary, key_points
            entity_match = parsed.get("entity_match", True)
            summary_text = parsed.get("summary", "").strip()
            if summary_text:
                summary_text = re.sub(r'^[\"\'`]+|[\"\'`]+$', '', summary_text).strip()
                summary_text = _clean_summary_text(summary_text)
            else:
                summary_text = _extract_first_sentences(result.content)

            # Default credibility: if entity mismatch, low; otherwise medium
            credibility = 1 if not entity_match else 5
            credibility_explanation = "Entity mismatch." if not entity_match else "Auto-assigned credibility."

            summary_text = _extract_first_sentences(summary_text, max_sentences=2)
            summary_text = _limit_words(summary_text, max_words=200)

            return SourceSummary(
                url=result.url,
                title=result.title,
                summary=summary_text,
                credibility_score=credibility,
                credibility_explanation=credibility_explanation,
            )

        except Exception as e:
            print(f"Error in SummaryAgent for {result.url}: {type(e).__name__}: {e}")
            fallback_sum = _extract_first_sentences(result.content) if result.content else "Unable to summarize."
            return SourceSummary(
                url=result.url,
                title=result.title,
                summary=fallback_sum,
                credibility_score=3,
                credibility_explanation=f"Processed with fallback logic (Gemini API failed: {type(e).__name__}).",
            )