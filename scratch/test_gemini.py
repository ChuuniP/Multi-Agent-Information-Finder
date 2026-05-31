import os
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
print(f"API Key: {api_key[:10]}...{api_key[-5:] if api_key else ''}")

async def test_llm():
    try:
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            google_api_key=api_key,
        )
        response = await llm.ainvoke("Say hello")
        print(f"Success! Response: {response.content}")
    except Exception as e:
        print(f"Failed with error: {e}")

import asyncio
asyncio.run(test_llm())
