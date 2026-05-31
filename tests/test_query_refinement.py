import asyncio
import json
from src.agents.query_refinement_agent import QueryRefinementAgent

async def test_query_refinement():
    """Test QueryRefinementAgent với các ví dụ"""
    agent = QueryRefinementAgent()
    
    test_cases = [
        "mediapine",
        "transformer attention mechanism",
        "best practices for async javascript",
        "duckdb",
        "what is the latest news about AI 2026",
        "kubernetes deployment strategies"
    ]
    
    print("=" * 80)
    print("TESTING QueryRefinementAgent")
    print("=" * 80)
    
    for i, query in enumerate(test_cases, 1):
        print(f"\n[Test {i}] Input: '{query}'")
        print("-" * 80)
        
        try:
            result = await agent.refine(query)
            
            print(f"Intent: {result.user_intent}")
            print(f"Type: {result.query_type}")
            print(f"Keywords: {result.main_keywords}")
            
            if result.potential_confusion:
                print(f"⚠️  Potential Confusion: {result.potential_confusion}")
            
            if result.context_needed:
                print(f"📋 Context Needed: {result.context_needed}")
            
            print(f"\nOptimized Queries:")
            for q in result.optimized_queries:
                print(f"  [{q.get('priority')}] {q.get('query')}")
                print(f"      Reason: {q.get('reason')}")
            
            print(f"\n✅ Primary Query: '{result.get_primary_query()}'")
            
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("\n" + "=" * 80)
    print("TEST COMPLETE")
    print("=" * 80)

if __name__ == "__main__":
    asyncio.run(test_query_refinement())
