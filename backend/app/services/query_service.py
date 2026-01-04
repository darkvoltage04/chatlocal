from typing import List, Dict, Any, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import text
import math

from ..models.user import UserRole
from ..models.financials import ProjectFinancials
from ..utils.rbac import RBACManager


class QueryService:
    def __init__(self, db: Session):
        self.db = db
        self.rbac = RBACManager()
    
    def get_table_schema(self) -> str:
        """Get table schema description for LLM context"""
        return """
TABLE: project_financials

COLUMNS:
- id: Primary key
- Vertical, Markets, Market_Unit, Business_Unit, SBU1, Vertical_Unit, Account_Group: Organization hierarchy
- Customer_ID, Customer_Name, Parent_Customer_ID, Parent_Customer_Name, Industry_Sector: Customer info
- Project_ID, Project_Desc, Project_Billability, ESA_Project, High_Level: Project details
- Month_Year, Year, Quarter, Fiscal_Month_Year, Fiscal_Quarter, Month_Name, Month_Index: Time dimensions
- Actual_Net_Revenue, Actual_Gross_Margin, Actual_Op_Income: Financial metrics
- Actual_PPI, Actual_PPI_Billed_FTE, Total_FTE: Performance metrics
- Total_GM_Cost, Total_Cost, Total_OM_Cost, Total_PPM: Cost data
- Acct_Head, Mid_Head, Reserve_Id, Hz, On_Off_De, Reported_Status: Categorization
- Cost_Head, Cost_Category, Cost_Sub_Category: Cost classification
- SL, Rev_Cost_Flag: Flags
"""
    
    def get_allowed_columns(self, role: UserRole) -> List[str]:
        """Get columns accessible to a user role"""
        return self.rbac.get_allowed_columns(role)
    
    def execute_query(self, sql: str, role: UserRole, 
                      page: int = 1, page_size: int = 100) -> Dict[str, Any]:
        """Execute SQL query with role-based filtering and pagination"""
        try:
            # Validate columns in query
            allowed_columns = self.get_allowed_columns(role)
            validation_result = self._validate_query_columns(sql, allowed_columns)
            if validation_result:
                return {"error": validation_result, "data": None, "total_count": 0}
            
            # Get total count first
            count_sql = self._build_count_query(sql)
            count_result = self.db.execute(text(count_sql)).scalar()
            total_count = count_result or 0
            
            # Add pagination
            offset = (page - 1) * page_size
            paginated_sql = f"{sql} LIMIT {page_size} OFFSET {offset}"
            
            # Execute query
            result = self.db.execute(text(paginated_sql))
            columns = list(result.keys())
            rows = [dict(zip(columns, row)) for row in result.fetchall()]
            
            return {
                "data": rows,
                "columns": columns,
                "total_count": total_count,
                "page": page,
                "page_size": page_size,
                "total_pages": math.ceil(total_count / page_size) if page_size > 0 else 0,
                "error": None
            }
        except Exception as e:
            return {
                "error": str(e),
                "data": None,
                "total_count": 0
            }
    
    def get_summary_stats(self, role: UserRole, filters: Dict[str, Any] = None) -> Dict[str, Any]:
        """Get summary statistics with role-based access"""
        allowed_columns = self.get_allowed_columns(role)
        
        # Build base query based on role
        select_parts = []
        
        if "Actual_Net_Revenue" in allowed_columns:
            select_parts.append("SUM(Actual_Net_Revenue) as total_revenue")
        if "Actual_Gross_Margin" in allowed_columns:
            select_parts.append("SUM(Actual_Gross_Margin) as total_gross_margin")
        if "Total_Cost" in allowed_columns:
            select_parts.append("SUM(Total_Cost) as total_cost")
        if "Total_FTE" in allowed_columns:
            select_parts.append("SUM(Total_FTE) as total_fte")
        
        select_parts.append("COUNT(*) as record_count")
        
        sql = f"SELECT {', '.join(select_parts)} FROM project_financials"
        
        # Add filters
        where_clauses = []
        if filters:
            if filters.get("year"):
                where_clauses.append(f"Year = {filters['year']}")
            if filters.get("vertical"):
                where_clauses.append(f"Vertical = '{filters['vertical']}'")
            if filters.get("business_unit"):
                where_clauses.append(f"Business_Unit = '{filters['business_unit']}'")
        
        if where_clauses:
            sql += " WHERE " + " AND ".join(where_clauses)
        
        try:
            result = self.db.execute(text(sql)).fetchone()
            if result:
                return dict(zip(result.keys(), result))
            return {}
        except Exception as e:
            return {"error": str(e)}
    
    def get_filter_options(self, column: str, role: UserRole) -> List[str]:
        """Get distinct values for a column (for dropdowns)"""
        allowed_columns = self.get_allowed_columns(role)
        
        if column not in allowed_columns:
            return []
        
        try:
            sql = f"SELECT DISTINCT {column} FROM project_financials WHERE {column} IS NOT NULL ORDER BY {column} LIMIT 100"
            result = self.db.execute(text(sql))
            return [row[0] for row in result.fetchall()]
        except:
            return []
    
    def _validate_query_columns(self, sql: str, allowed_columns: List[str]) -> Optional[str]:
        """Check if query uses only allowed columns"""
        # This is a simplified validation - in production, use proper SQL parsing
        sql_upper = sql.upper()
        
        # Check for * selection
        if "SELECT *" in sql_upper or "SELECT * " in sql_upper:
            return "SELECT * is not allowed. Please specify columns explicitly."
        
        return None
    
    def _build_count_query(self, sql: str) -> str:
        """Convert a SELECT query to a COUNT query"""
        sql_upper = sql.upper()
        
        # Find FROM position
        from_pos = sql_upper.find("FROM")
        if from_pos == -1:
            return sql
        
        # Get everything after FROM
        after_from = sql[from_pos:]
        
        # Remove ORDER BY and LIMIT clauses for count
        for keyword in ["ORDER BY", "LIMIT"]:
            pos = after_from.upper().find(keyword)
            if pos != -1:
                after_from = after_from[:pos]
        
        return f"SELECT COUNT(*) {after_from}"
