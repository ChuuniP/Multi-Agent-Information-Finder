import asyncio
import os
from dotenv import load_dotenv
from core.orchestrator import ResearchOrchestrator

load_dotenv()

async def main():
    orchestrator = ResearchOrchestrator()
    print("Conducting research for 'mediapine'...")
    report = await orchestrator.conduct_research("mediapine", max_results=5)
    print("\n=== Result report ===")
    print(f"Topic: {report.topic}")
    print(f"Refined Intent: {report.refined_intent}")
    print(f"Query Used: {report.search_query_used}")
    print(f"Number of summaries: {len(report.summaries)}")
    print(f"Number of sources: {len(report.sources)}")
    print(f"Markdown snippet:\n{report.markdown_report[:1000]}")

asyncio.run(main())
