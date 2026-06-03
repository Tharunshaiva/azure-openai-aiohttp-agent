"""
Tracing utilities for request/operation tracking.
Provides distributed tracing support for debugging and monitoring.
"""

import uuid
from typing import Dict, List, Any
from datetime import datetime


def gen_trace_id() -> str:
    """Generate a unique trace ID"""
    return str(uuid.uuid4())


class TraceContext:
    """Context manager for operation tracing"""
    
    def __init__(self, name: str, trace_id: str):
        self.name = name
        self.trace_id = trace_id
        self.start_time = None
        self.end_time = None
        self.operations: List[Dict[str, Any]] = []
    
    def __enter__(self):
        self.start_time = datetime.utcnow()
        return self
    
    def __exit__(self, *args):
        self.end_time = datetime.utcnow()
    
    def add_operation(self, operation_name: str, status: str, details: Dict[str, Any] = None) -> None:
        """Add an operation to the trace"""
        self.operations.append({
            "name": operation_name,
            "status": status,
            "timestamp": datetime.utcnow().isoformat(),
            "details": details or {}
        })
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert trace to dictionary"""
        return {
            "trace_id": self.trace_id,
            "name": self.name,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration_ms": (self.end_time - self.start_time).total_seconds() * 1000 if self.start_time and self.end_time else None,
            "operations": self.operations
        }


# Global trace storage
_traces: Dict[str, TraceContext] = {}


def get_trace(trace_id: str) -> TraceContext:
    """Get a trace by ID"""
    return _traces.get(trace_id)


def store_trace(trace: TraceContext) -> None:
    """Store a trace in memory"""
    _traces[trace.trace_id] = trace


def clear_traces() -> None:
    """Clear all stored traces"""
    _traces.clear()


def trace(name: str, trace_id: str = None) -> TraceContext:
    """Context manager for tracing operations"""
    if trace_id is None:
        trace_id = gen_trace_id()
    return TraceContext(name, trace_id)
