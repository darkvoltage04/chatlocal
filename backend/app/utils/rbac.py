from typing import List
from functools import wraps
from fastapi import HTTPException, status

from ..models.user import UserRole


class RBACManager:
    """Role-Based Access Control Manager"""
    
    # Define column access by role
    ROLE_COLUMNS = {
        UserRole.ADMIN: [
            # All columns
            "id", "Vertical", "Markets", "Market_Unit", "Business_Unit", "SBU1", 
            "Customer_ID", "Customer_Name", "Parent_Customer_ID", "Parent_Customer_Name", 
            "Industry_Sector", "Project_ID", "Project_Desc", "Project_Billability", 
            "ESA_Project", "High_Level", "Month_Year", "Actual_Net_Revenue", 
            "Actual_Gross_Margin", "Actual_Op_Income", "Acct_Head", "Mid_Head", 
            "Reserve_Id", "Hz", "On_Off_De", "Reported_Status", "Actual_PPI", 
            "Actual_PPI_Billed_FTE", "Total_FTE", "Vertical_Unit", "Account_Group", 
            "Cost_Head", "Cost_Category", "Cost_Sub_Category", "Total_GM_Cost", 
            "Total_Cost", "Total_OM_Cost", "Total_PPM", "Year", "Quarter", "SL", 
            "Fiscal_Month_Year", "Fiscal_Quarter", "Month_Name", "Rev_Cost_Flag", "Month_Index"
        ],
        UserRole.MANAGER: [
            # Business metrics, no detailed cost breakdown
            "id", "Vertical", "Markets", "Market_Unit", "Business_Unit", "SBU1",
            "Customer_ID", "Customer_Name", "Parent_Customer_ID", "Parent_Customer_Name",
            "Industry_Sector", "Project_ID", "Project_Desc", "Project_Billability",
            "ESA_Project", "High_Level", "Month_Year", "Actual_Net_Revenue",
            "Actual_Gross_Margin", "Actual_Op_Income", "Total_FTE", "Vertical_Unit",
            "Account_Group", "Year", "Quarter", "Fiscal_Month_Year", "Fiscal_Quarter",
            "Month_Name", "Month_Index", "Actual_PPI", "Actual_PPI_Billed_FTE"
        ],
        UserRole.ANALYST: [
            # Project and basic metrics, limited financial
            "id", "Vertical", "Markets", "Market_Unit", "Business_Unit",
            "Customer_ID", "Customer_Name", "Industry_Sector", "Project_ID",
            "Project_Desc", "Project_Billability", "Month_Year", "Total_FTE",
            "Year", "Quarter", "Month_Name", "Month_Index", "Actual_Net_Revenue"
        ],
        UserRole.VIEWER: [
            # Read-only aggregated data access
            "Vertical", "Business_Unit", "Customer_Name", "Project_ID",
            "Project_Desc", "Year", "Quarter", "Month_Name"
        ]
    }
    
    # Role hierarchy (higher number = more access)
    ROLE_HIERARCHY = {
        UserRole.VIEWER: 1,
        UserRole.ANALYST: 2,
        UserRole.MANAGER: 3,
        UserRole.ADMIN: 4
    }
    
    def get_allowed_columns(self, role: UserRole) -> List[str]:
        """Get columns accessible to a specific role"""
        return self.ROLE_COLUMNS.get(role, self.ROLE_COLUMNS[UserRole.VIEWER])
    
    def can_access_column(self, role: UserRole, column: str) -> bool:
        """Check if a role can access a specific column"""
        allowed = self.get_allowed_columns(role)
        return column in allowed
    
    def filter_columns(self, data: dict, role: UserRole) -> dict:
        """Filter dictionary to only include allowed columns"""
        allowed = self.get_allowed_columns(role)
        return {k: v for k, v in data.items() if k in allowed}
    
    def has_minimum_role(self, user_role: UserRole, required_role: UserRole) -> bool:
        """Check if user has at least the required role level"""
        return self.ROLE_HIERARCHY.get(user_role, 0) >= self.ROLE_HIERARCHY.get(required_role, 0)
    
    def get_data_restrictions(self, role: UserRole) -> dict:
        """Get data-level restrictions for a role"""
        restrictions = {
            "can_view_costs": role in [UserRole.ADMIN],
            "can_view_all_customers": role in [UserRole.ADMIN, UserRole.MANAGER],
            "can_view_financial_details": role in [UserRole.ADMIN, UserRole.MANAGER, UserRole.ANALYST],
            "can_export_data": role in [UserRole.ADMIN, UserRole.MANAGER],
            "max_rows_per_query": 10000 if role == UserRole.ADMIN else 1000
        }
        return restrictions


def require_role(allowed_roles: List[UserRole]):
    """Decorator to require specific roles for an endpoint"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Get current_user from kwargs
            current_user = kwargs.get("current_user")
            if not current_user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required"
                )
            
            if current_user.role not in allowed_roles:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Access denied. Required roles: {[r.value for r in allowed_roles]}"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator


def require_minimum_role(minimum_role: UserRole):
    """Decorator to require at least a minimum role level"""
    rbac = RBACManager()
    
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            current_user = kwargs.get("current_user")
            if not current_user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required"
                )
            
            if not rbac.has_minimum_role(current_user.role, minimum_role):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Access denied. Minimum role required: {minimum_role.value}"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator
