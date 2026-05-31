import asyncio
import os
import time
from dotenv import load_dotenv
load_dotenv()

async def test():
    print("Testing SearchAgent...")
    from src.agents.search_agent import SearchAgent
    search_agent = SearchAgent()
    
    start_time = time.time()
    try:
        results = await search_agent.search("test topic", max_results=2)
        print(f"Search completed in {time.time() - start_time:.2f} seconds. Found {len(results)} results.")
        for res in results:
            print(f"- {res.title} ({res.url})")
    except Exception as e:
        print(f"SearchAgent failed: {e}")
        results = []

    if results:
        print("\nTesting SummaryAgent...")
        from src.agents.summary_agent import SummaryAgent
        summary_agent = SummaryAgent()
        
        start_time = time.time()
        try:
            summary = await summary_agent.summarize_and_verify(results[0], topic="test topic", topic_domain="other")
            print(f"Summary completed in {time.time() - start_time:.2f} seconds.")
            print(f"Credibility Score: {summary.credibility_score}")
            print(f"Summary: {summary.summary[:100]}...")
        except Exception as e:
            print(f"SummaryAgent failed: {e}")
            
    print("\nTesting WriterAgent...")
    from src.agents.writer_agent import WriterAgent
    writer_agent = WriterAgent()
    
    from src.core.models import SourceSummary
    dummy_summary = SourceSummary(
        url="https://example.com",
        title="Example",
        summary="This is a test summary.",
        credibility_score=8,
        credibility_explanation="Good test."
    )
    
    start_time = time.time()
    try:
        report = await writer_agent.write_report("test topic", [dummy_summary])
        print(f"WriterAgent completed in {time.time() - start_time:.2f} seconds.")
        print(f"Report length: {len(report)}")
    except Exception as e:
        print(f"WriterAgent failed: {e}")

if __name__ == "__main__":
    asyncio.run(test())
