import asyncio
import os
from dotenv import load_dotenv
load_dotenv()

async def test_rewrite():
    from core.orchestrator import ResearchOrchestrator
    orchestrator = ResearchOrchestrator()
    print("Conducting research on: 'Deep learning advancements in healthcare'")
    report = await orchestrator.conduct_research("Deep learning advancements in healthcare", max_results=2)
    print("\nResearch Report summaries:")
    for i, s in enumerate(report.summaries, 1):
        print(f"Source {i}: {s.title}")
        print(f"URL: {s.url}")
        print(f"Summary (by WriterAgent): {s.summary}\n")

if __name__ == "__main__":
    asyncio.run(test_rewrite())
