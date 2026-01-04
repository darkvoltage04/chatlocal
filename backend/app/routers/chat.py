from datetime import datetime
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.user import User
from ..schemas.chat import ChatRequest, ChatResponse, QueryResult
from ..services.auth_service import get_current_active_user
from ..services.llm_service import LLMService
from ..services.query_service import QueryService

router = APIRouter(prefix="/api/chat", tags=["Chat"])


@router.post("/message", response_model=ChatResponse)
async def send_message(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Process a chat message and return response with optional query results"""
    
    llm_service = LLMService()
    query_service = QueryService(db)
    
    # Check LLM availability
    llm_available = await llm_service.check_health()
    
    if not llm_available:
        return ChatResponse(
            id=str(uuid4()),
            message=request.message,
            response="The AI assistant is currently unavailable. Please ensure Ollama is running with the Mistral model.",
            timestamp=datetime.utcnow(),
            error="LLM service unavailable"
        )
    
    # Get allowed columns for user's role
    allowed_columns = query_service.get_allowed_columns(current_user.role)
    table_schema = query_service.get_table_schema()
    
    # Generate SQL query from natural language
    sql_result = await llm_service.generate_sql(
        user_question=request.message,
        table_schema=table_schema,
        allowed_columns=allowed_columns,
        user_role=current_user.role.value
    )
    
    if sql_result.get("error"):
        return ChatResponse(
            id=str(uuid4()),
            message=request.message,
            response=f"I couldn't generate a valid query: {sql_result['error']}",
            timestamp=datetime.utcnow(),
            error=sql_result["error"]
        )
    
    sql_query = sql_result["sql"]
    
    # Execute query
    query_result = query_service.execute_query(
        sql=sql_query,
        role=current_user.role,
        page=1,
        page_size=100
    )
    
    if query_result.get("error"):
        return ChatResponse(
            id=str(uuid4()),
            message=request.message,
            response=f"There was an error executing the query: {query_result['error']}",
            sql_query=sql_query,
            timestamp=datetime.utcnow(),
            error=query_result["error"]
        )
    
    # Generate natural language response
    results_summary = _format_results_for_llm(query_result)
    natural_response = await llm_service.generate_response(
        question=request.message,
        query_results=results_summary
    )
    
    return ChatResponse(
        id=str(uuid4()),
        message=request.message,
        response=natural_response,
        sql_query=sql_query,
        query_result=QueryResult(
            columns=query_result.get("columns", []),
            rows=query_result.get("data", []),
            total_count=query_result.get("total_count", 0),
            page=query_result.get("page", 1),
            page_size=query_result.get("page_size", 100)
        ),
        timestamp=datetime.utcnow()
    )


@router.get("/health")
async def chat_health():
    """Check chat service health including LLM availability"""
    llm_service = LLMService()
    llm_available = await llm_service.check_health()
    
    return {
        "status": "healthy" if llm_available else "degraded",
        "llm_available": llm_available,
        "llm_model": llm_service.model
    }


def _format_results_for_llm(query_result: dict) -> str:
    """Format query results for LLM context"""
    data = query_result.get("data", [])
    total = query_result.get("total_count", 0)
    
    if not data:
        return "No results found."
    
    # Limit to first 10 rows for LLM context
    sample_data = data[:10]
    
    result_str = f"Total records: {total}\n\n"
    
    if sample_data:
        # Get column headers
        columns = list(sample_data[0].keys())
        result_str += "Sample data:\n"
        result_str += " | ".join(columns) + "\n"
        result_str += "-" * 50 + "\n"
        
        for row in sample_data:
            values = [str(row.get(col, "")) for col in columns]
            result_str += " | ".join(values) + "\n"
    
    if total > 10:
        result_str += f"\n... and {total - 10} more records"
    
    return result_str
