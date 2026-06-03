"""
Pydantic models for request/response validation and agent outputs.
Ensures type-safe data handling throughout the application.
"""

from pydantic import BaseModel, Field
from typing import List, Optional


# ============================================================================
# Agent Output Models
# ============================================================================

class SearchItem(BaseModel):
    """Search item with query and reason"""
    query: str = Field(description="The search query")
    reason: str = Field(description="Why this search is needed")


class SearchPlan(BaseModel):
    """Plan for multiple searches"""
    searches: List[SearchItem] = Field(description="List of searches to perform")
    strategy: str = Field(description="Overall search strategy")


class ResearchFindings(BaseModel):
    """Findings from a search"""
    query: str = Field(description="Original search query")
    key_findings: List[str] = Field(description="Key findings from the search")
    sources: List[str] = Field(description="Source references")


class ReportData(BaseModel):
    """Final report structure"""
    title: str = Field(description="Report title")
    summary: str = Field(description="Executive summary")
    sections: List[str] = Field(description="Report sections")
    markdown_report: str = Field(description="Full markdown report")


class AssistantResponse(BaseModel):
    """Response from the assistant agent"""
    response: str = Field(description="The assistant's response to the user")
    reasoning: str = Field(description="The reasoning behind the response")
    suggestions: List[str] = Field(description="Suggestions for follow-up questions")


# ============================================================================
# API Request/Response Models
# ============================================================================

class ChatRequest(BaseModel):
    """Request for chat endpoint"""
    message: str = Field(..., min_length=1, description="User message")
    trace_id: Optional[str] = Field(None, description="Optional trace ID for tracking")


class ChatResponse(BaseModel):
    """Response from chat endpoint"""
    response: str = Field(description="Assistant response")
    reasoning: str = Field(description="Reasoning behind the response")
    suggestions: List[str] = Field(description="Follow-up suggestions")
    trace_id: str = Field(description="Trace ID for request tracking")


class ResearchRequest(BaseModel):
    """Request for research endpoint"""
    query: str = Field(..., min_length=1, description="Research query")
    trace_id: Optional[str] = Field(None, description="Optional trace ID for tracking")


class ResearchResponse(BaseModel):
    """Response from research endpoint"""
    query: str = Field(description="Original query")
    report: str = Field(description="Generated research report")
    trace_id: str = Field(description="Trace ID for request tracking")
    status: str = Field(description="Research status")


class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(description="Service status")
    service: str = Field(description="Service name")
    version: str = Field(description="Service version")


class ErrorResponse(BaseModel):
    """Error response"""
    error: str = Field(description="Error message")
    trace_id: Optional[str] = Field(None, description="Trace ID for debugging")
    status_code: int = Field(description="HTTP status code")
