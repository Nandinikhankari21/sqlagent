# state.py

from typing import TypedDict, List, Optional, Dict, Any


class SQLAgentState(TypedDict):
    user_query: str  
    generated_sql: Optional[str]  
    sql_explanation: Optional[str]  
    query_result: Optional[List[Dict[str, Any]]]
    execution_error: Optional[str]
    is_safe: Optional[bool]