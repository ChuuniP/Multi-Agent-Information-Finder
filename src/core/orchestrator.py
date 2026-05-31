import asyncio
from typing import List
from src.agents.query_refinement_agent import QueryRefinementAgent
from src.agents.search_agent import SearchAgent
from src.agents.summary_agent import SummaryAgent
from src.agents.writer_agent import WriterAgent
from src.core.models import ResearchReport, SearchResult, SourceSummary

class ResearchOrchestrator:
    def __init__(self):
        self.query_refinement_agent = QueryRefinementAgent()
        self.search_agent = SearchAgent()
        self.summary_agent = SummaryAgent()
        self.writer_agent = WriterAgent()

    async def conduct_research(self, topic: str, max_results: int = 5) -> ResearchReport:
        # Step 0: Query Refinement (Phân tích và lấy domain chủ đề)
        refined = await self.query_refinement_agent.refine(topic)
        primary_query = refined.get_primary_query()
        
        # Đọc thuộc tính domain (đảm bảo file query_refinement_agent.py của bạn đã bổ sung topic_domain)
        topic_domain = getattr(refined, "topic_domain", "other")
        
        print(f"\n[Orchestrator] Original topic: '{topic}'")
        print(f"[Orchestrator] Refined intent: {refined.user_intent}")
        print(f"[Orchestrator] Detected Domain: {topic_domain}")
        print(f"[Orchestrator] Primary search query: '{primary_query}'")

        # Step 1: Search & Collect (Truyền topic_domain vào SearchAgent nếu file search_agent hỗ trợ)
        search_kwargs = {"max_results": max_results}
        if "topic_domain" in self.search_agent.search.__code__.co_varnames:
            search_kwargs["topic_domain"] = topic_domain

        search_results: List[SearchResult] = await self.search_agent.search(primary_query, **search_kwargs)

        if not search_results:
            return ResearchReport(
                topic=topic,
                markdown_report="# No Results Found\nCould not fetch any resources for the topic. Please try a different search query.",
                summaries=[],
                sources=[],
                refined_intent=refined.user_intent,
                search_query_used=primary_query
            )

        # Step 2: Summarize & Verify
        # ĐÃ SỬA: Truyền đầy đủ 'topic' và 'topic_domain' vào hàm xử lý song song để SummaryAgent không bị chạy ở chế độ vô danh
        summary_tasks = [
            self.summary_agent.summarize_and_verify(res, topic=topic, topic_domain=topic_domain) 
            for res in search_results
        ]
        summaries: List[SourceSummary] = await asyncio.gather(*summary_tasks)

        # Step 2.5: Validate & Filter summaries
        valid_summaries = []
        valid_sources = []
        
        for s, res in zip(summaries, search_results):
            s_lower = s.summary.lower() if s.summary else ""
            exp_lower = s.credibility_explanation.lower() if s.credibility_explanation else ""
            
            critical_failures = [
                "no repositories found", "0 repos", "connection refused",
                "unable to summarize", "insufficient content"
            ]
            
            if any(indicator in s_lower or indicator in exp_lower for indicator in critical_failures):
                print(f"Skipping failed source: {s.url}")
                continue
            
            if s.credibility_score <= 2:
                print(f"Filtering out very low credibility ({s.credibility_score}/10): {s.url}")
                continue
            
            if not s.summary or len(s.summary.strip()) < 10:
                print(f"Skipping empty summary for: {s.url}")
                continue
                
            valid_summaries.append(s)
            valid_sources.append(res)

        if not valid_summaries and summaries:
            print(f"Warning: All summaries filtered. Using top {min(3, len(summaries))} by credibility.")
            sorted_summaries = sorted(zip(summaries, search_results), key=lambda x: x[0].credibility_score, reverse=True)
            for s, res in sorted_summaries[:min(3, len(sorted_summaries))]:
                valid_summaries.append(s)
                valid_sources.append(res)

        # Step 2.7: Rewrite summaries with WriterAgent
        valid_summaries = await self.writer_agent.rewrite_summaries(topic, valid_summaries)

        # Step 3: Write & Format
        # ĐÃ SỬA: Truyền topic_domain vào để WriterAgent chọn đúng cấu trúc hiển thị Markdown
        report_markdown = await self.writer_agent.write_report(topic, valid_summaries, topic_domain=topic_domain)

        return ResearchReport(
            topic=topic,
            markdown_report=report_markdown,
            summaries=valid_summaries,
            sources=valid_sources,
            refined_intent=refined.user_intent,
            search_query_used=primary_query
        )