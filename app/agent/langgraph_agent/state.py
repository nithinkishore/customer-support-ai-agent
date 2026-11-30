
from typing import TypedDict, Optional, Any


class CustomerSupportState(TypedDict):
    """
    Shared state passed between LangGraph nodes.
    """

    # Customer information
    customer_id: int
    customer_name: str

    # User query
    query: str

    # Intent classification
    intent: str
    needs_clarification: bool

    # Agent execution
    tool_result: Optional[Any]
    response: str

    # Workflow tracking
    requires_human: bool
    error: Optional[str]
