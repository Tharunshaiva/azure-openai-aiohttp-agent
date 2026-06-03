"""
Research service for conducting multi-agent research workflows.
Orchestrates the research process across multiple specialized agents.
"""

import asyncio
import json
from typing import List, Optional, AsyncGenerator

from app.agents import (
    AgentRunner,
    RESEARCH_PLANNER_AGENT,
    RESEARCHER_AGENT,
    REPORT_WRITER_AGENT,
    QUALITY_CHECKER_AGENT,
)
from app.agents.runner import extract_json
from app.schemas import SearchPlan, SearchItem, ResearchFindings, ReportData
from app.utils import gen_trace_id, get_logger


logger = get_logger(__name__)


class ResearchManager:
    """Orchestrates multi-agent research workflow"""
    
    async def run(self, query: str, trace_id: Optional[str] = None) -> AsyncGenerator[str, None]:
        """
        Run the complete research process.
        
        Args:
            query: Research query
            trace_id: Optional trace ID for tracking
        
        Yields:
            Status messages during research
        """
        if trace_id is None:
            trace_id = gen_trace_id()
        
        logger.info(f"Starting research for: {query} (trace_id={trace_id})")
        
        yield f"📊 Trace ID: {trace_id}"
        yield f"🔍 Starting research for: {query}"
        
        try:
            # Step 1: Plan research
            logger.info("Step 1: Planning research strategy")
            yield "📋 Planning search strategy..."
            search_plan = await self.plan_research(query)
            logger.info(f"Planned {len(search_plan.searches)} searches")
            yield f"✅ Planned {len(search_plan.searches)} searches"
            
            # Step 2: Conduct research
            logger.info("Step 2: Conducting research")
            yield "🔎 Conducting research..."
            research_results = await self.conduct_research(search_plan)
            logger.info(f"Completed {len(research_results)} research tasks")
            yield f"✅ Completed research"
            
            # Step 3: Write report
            logger.info("Step 3: Writing report")
            yield "✍️ Writing comprehensive report..."
            report = await self.write_report(query, research_results)
            logger.info("Report written successfully")
            yield f"✅ Report written"
            
            # Step 4: Quality check
            logger.info("Step 4: Quality checking")
            yield "🔍 Performing quality check..."
            feedback = await self.check_quality(report)
            logger.info("Quality check complete")
            yield f"✅ Quality check complete"
            
            # Return final report
            yield "=" * 60
            yield "📄 FINAL REPORT"
            yield "=" * 60
            yield report.markdown_report
            
        except Exception as e:
            logger.error(f"Research failed: {str(e)}", exc_info=True)
            yield f"❌ Research failed: {str(e)}"
            raise
    
    async def plan_research(self, query: str) -> SearchPlan:
        """Plan the research approach"""
        try:
            response = await AgentRunner.run(
                RESEARCH_PLANNER_AGENT,
                f"Create a search plan for: {query}",
                SearchPlan
            )
            
            json_data = extract_json(response)
            if json_data:
                return SearchPlan(**json_data)
            else:
                logger.warning(f"Failed to parse search plan, using default")
                return SearchPlan(
                    searches=[SearchItem(query=query, reason="Primary research")],
                    strategy="Direct search"
                )
        except Exception as e:
            logger.error(f"Research planning failed: {str(e)}")
            raise
    
    async def conduct_research(self, search_plan: SearchPlan) -> List[ResearchFindings]:
        """Conduct research on all planned searches"""
        # Cap the searches to at most 3 items to avoid rate limits (429) on demo deployment
        searches = search_plan.searches[:3]
        logger.info(f"Conducting research on {len(searches)} items (capped from {len(search_plan.searches)})")
        
        semaphore = asyncio.Semaphore(1)  # Limit concurrency to avoid rate limits/timeouts
        
        async def sem_research(item: SearchItem):
            async with semaphore:
                res = await self.research_item(item)
                await asyncio.sleep(1.5)  # Cooldown between requests to recover rate limits
                return res
                
        tasks = [
            asyncio.create_task(sem_research(item))
            for item in searches
        ]
        
        results = []
        completed = 0
        
        for task in asyncio.as_completed(tasks):
            result = await task
            if result is not None:
                results.append(result)
            completed += 1
            logger.info(f"Research progress: {completed}/{len(tasks)} completed")
        
        return results
    
    async def research_item(self, item: SearchItem) -> Optional[ResearchFindings]:
        """Research a single search item"""
        try:
            input_text = f"Search Query: {item.query}\nContext: {item.reason}"
            response = await AgentRunner.run(
                RESEARCHER_AGENT,
                input_text,
                ResearchFindings
            )
            
            try:
                data = extract_json(response)
                if data:
                    return ResearchFindings(**data)
                else:
                    raise ValueError("Could not extract JSON from response")
            except Exception as e:
                logger.warning(f"Failed to parse research findings: {str(e)}")
                return ResearchFindings(
                    query=item.query,
                    key_findings=[response],
                    sources=[]
                )
        except Exception as e:
            logger.error(f"Error researching '{item.query}': {str(e)}")
            return None
    
    async def write_report(
        self, query: str, results: List[ResearchFindings]
    ) -> ReportData:
        """Write the final report"""
        try:
            findings_text = "\n\n".join([
                f"**{r.query}**\n" + "\n".join([f"- {f}" for f in r.key_findings])
                for r in results
            ])
            
            input_text = f"Original Query: {query}\n\nResearch Findings:\n{findings_text}"
            
            response = await AgentRunner.run(
                REPORT_WRITER_AGENT,
                input_text,
                ReportData
            )
            
            try:
                data = extract_json(response)
                if data:
                    return ReportData(**data)
                else:
                    raise ValueError("Could not extract JSON from response")
            except Exception as e:
                logger.warning(f"Failed to parse report: {str(e)}")
                return ReportData(
                    title="Research Report",
                    summary=query,
                    sections=[response],
                    markdown_report=response
                )
        except Exception as e:
            logger.error(f"Report writing failed: {str(e)}")
            raise
    
    async def check_quality(self, report: ReportData) -> str:
        """Quality check the report"""
        try:
            input_text = f"Review this report:\n\nTitle: {report.title}\n\nContent:\n{report.markdown_report}"
            
            feedback = await AgentRunner.run(
                QUALITY_CHECKER_AGENT,
                input_text
            )
            return feedback
        except Exception as e:
            logger.error(f"Quality check failed: {str(e)}")
            raise
