from pydantic import BaseModel
from typing import Optional, List, Any, Dict
from datetime import datetime


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class QueryResult(BaseModel):
    columns: List[str]
    rows: List[Dict[str, Any]]
    total_count: int
    page: int = 1
    page_size: int = 100


class ChatResponse(BaseModel):
    id: str
    message: str
    response: str
    sql_query: Optional[str] = None
    query_result: Optional[QueryResult] = None
    timestamp: datetime
    error: Optional[str] = None
    
    class Config:
        from_attributes = True


class ConversationHistory(BaseModel):
    conversation_id: str
    messages: List[ChatResponse]
