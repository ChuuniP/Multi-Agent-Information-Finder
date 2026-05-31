import os
import httpx
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("TAVILY_API_KEY")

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
        try:
            response = await client.post("https://api.tavily.com/search", json=payload, timeout=20.0)
            print(f"Query: {query}")
            print(f"Status code: {response.status_code}")
            data = response.json()
            results = data.get("results", [])
            print(f"Number of results: {len(results)}")
            for idx, res in enumerate(results):
                print(f"[{idx}] Title: {res.get('title')}")
                print(f"    URL: {res.get('url')}")
                print(f"    Snippet: {res.get('content')[:100]}...")
        except Exception as e:
            print(f"Error: {e}")

import asyncio
asyncio.run(test_search('"mediapine"'))
asyncio.run(test_search('mediapine'))
