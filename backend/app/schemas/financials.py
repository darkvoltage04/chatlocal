from pydantic import BaseModel
from typing import Optional, List, Any, Dict


class FinancialsFilter(BaseModel):
    vertical: Optional[str] = None
    business_unit: Optional[str] = None
    customer_id: Optional[str] = None
    project_id: Optional[str] = None
    year: Optional[int] = None
    quarter: Optional[str] = None
    month_year: Optional[str] = None
    page: int = 1
    page_size: int = 100


class FinancialsResponse(BaseModel):
    data: List[Dict[str, Any]]
    total_count: int
    page: int
    page_size: int
    total_pages: int
    
    class Config:
        from_attributes = True


class FinancialsSummary(BaseModel):
    total_revenue: float
    total_gross_margin: float
    total_cost: float
    total_fte: float
    record_count: int
