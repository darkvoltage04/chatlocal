from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from ..database import get_db
from ..models.user import User, UserRole
from ..schemas.financials import FinancialsFilter, FinancialsResponse
from ..services.auth_service import get_current_active_user
from ..services.query_service import QueryService
from ..utils.rbac import RBACManager

router = APIRouter(prefix="/api/financials", tags=["Financials"])


@router.get("/data", response_model=FinancialsResponse)
async def get_financials_data(
    vertical: Optional[str] = None,
    business_unit: Optional[str] = None,
    customer_id: Optional[str] = None,
    project_id: Optional[str] = None,
    year: Optional[int] = None,
    quarter: Optional[str] = None,
    month_year: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get financial data with role-based filtering and pagination"""
    
    query_service = QueryService(db)
    allowed_columns = query_service.get_allowed_columns(current_user.role)
    
    # Build SQL query based on filters
    select_cols = ", ".join(allowed_columns)
    sql = f"SELECT {select_cols} FROM project_financials WHERE 1=1"
    
    if vertical:
        sql += f" AND Vertical = '{vertical}'"
    if business_unit:
        sql += f" AND Business_Unit = '{business_unit}'"
    if customer_id:
        sql += f" AND Customer_ID = '{customer_id}'"
    if project_id:
        sql += f" AND Project_ID = '{project_id}'"
    if year:
        sql += f" AND Year = {year}"
    if quarter:
        sql += f" AND Quarter = '{quarter}'"
    if month_year:
        sql += f" AND Month_Year = '{month_year}'"
    
    result = query_service.execute_query(sql, current_user.role, page, page_size)
    
    if result.get("error"):
        raise HTTPException(status_code=400, detail=result["error"])
    
    return FinancialsResponse(
        data=result.get("data", []),
        total_count=result.get("total_count", 0),
        page=page,
        page_size=page_size,
        total_pages=result.get("total_pages", 0)
    )


@router.get("/summary")
async def get_summary(
    year: Optional[int] = None,
    vertical: Optional[str] = None,
    business_unit: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get summary statistics for financial data"""
    
    query_service = QueryService(db)
    filters = {}
    
    if year:
        filters["year"] = year
    if vertical:
        filters["vertical"] = vertical
    if business_unit:
        filters["business_unit"] = business_unit
    
    return query_service.get_summary_stats(current_user.role, filters)


@router.get("/filters/{column}")
async def get_filter_options(
    column: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get distinct values for a column (for filter dropdowns)"""
    
    query_service = QueryService(db)
    options = query_service.get_filter_options(column, current_user.role)
    
    if not options:
        raise HTTPException(
            status_code=403,
            detail=f"Column '{column}' is not accessible with your role"
        )
    
    return {"column": column, "options": options}


@router.get("/columns")
async def get_accessible_columns(
    current_user: User = Depends(get_current_active_user)
):
    """Get list of columns accessible by current user's role"""
    
    rbac = RBACManager()
    columns = rbac.get_allowed_columns(current_user.role)
    restrictions = rbac.get_data_restrictions(current_user.role)
    
    return {
        "role": current_user.role.value,
        "accessible_columns": columns,
        "restrictions": restrictions
    }
