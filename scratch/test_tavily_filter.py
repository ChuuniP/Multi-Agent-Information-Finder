import os
import re
import httpx
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("TAVILY_API_KEY")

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

def _clean_snippet(text: str) -> str:
    text = _NOISE_PATTERNS.sub(" ", text)
    lines = [l for l in text.splitlines() if len(l.strip()) >= 40]
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r" {2,}", " ", text)
    return text.strip()

async def test_search(query):
    payload = {
        "api_key": api_key,
        "query": query,
        "search_depth": "advanced",
        "include_answer": False,
        "include_raw_content": True,
        "max_results": 5,
    }
    async with httpx.AsyncClient() as client:
        response = await client.post("https://api.tavily.com/search", json=payload, timeout=20.0)
        data = response.json()
        for idx, res in enumerate(data.get("results", [])):
            title = res.get("title", "Untitled")
            url = res.get("url", "")
            snippet = res.get("content", "")
            raw = res.get("raw_content") or snippet
            cleaned = _clean_snippet(raw)
            print(f"\n--- Result [{idx}] {title} ({url}) ---")
            print(f"Raw length: {len(raw)}, Cleaned length: {len(cleaned)}")
            if len(cleaned) < 80:
                print(">>> SKIPPED: Cleaned content too short (<80)")
            else:
                print(f"Cleaned Sample: {cleaned[:200]}")

import asyncio
asyncio.run(test_search('"mediapine"'))
