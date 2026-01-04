from sqlalchemy import Column, Integer, String, Float, Index
from ..database import Base


class ProjectFinancials(Base):
    __tablename__ = "project_financials"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Organization Structure
    Vertical = Column(String(100), index=True)
    Markets = Column(String(100))
    Market_Unit = Column(String(100))
    Business_Unit = Column(String(100), index=True)
    SBU1 = Column(String(100))
    Vertical_Unit = Column(String(100))
    Account_Group = Column(String(100))
    
    # Customer Information
    Customer_ID = Column(String(50), index=True)
    Customer_Name = Column(String(200))
    Parent_Customer_ID = Column(String(50))
    Parent_Customer_Name = Column(String(200))
    Industry_Sector = Column(String(100))
    
    # Project Information
    Project_ID = Column(String(50), index=True)
    Project_Desc = Column(String(500))
    Project_Billability = Column(String(50))
    ESA_Project = Column(String(50))
    High_Level = Column(String(100))
    
    # Time Dimensions
    Month_Year = Column(String(20), index=True)
    Year = Column(Integer, index=True)
    Quarter = Column(String(10))
    Fiscal_Month_Year = Column(String(20))
    Fiscal_Quarter = Column(String(10))
    Month_Name = Column(String(20))
    Month_Index = Column(Integer)
    
    # Financial Metrics - Sensitive
    Actual_Net_Revenue = Column(Float)
    Actual_Gross_Margin = Column(Float)
    Actual_Op_Income = Column(Float)
    Actual_PPI = Column(Float)
    Actual_PPI_Billed_FTE = Column(Float)
    Total_GM_Cost = Column(Float)
    Total_Cost = Column(Float)
    Total_OM_Cost = Column(Float)
    Total_PPM = Column(Float)
    
    # FTE Data
    Total_FTE = Column(Float)
    
    # Categorization
    Acct_Head = Column(String(100))
    Mid_Head = Column(String(100))
    Reserve_Id = Column(String(50))
    Hz = Column(String(50))
    On_Off_De = Column(String(50))
    Reported_Status = Column(String(50))
    Cost_Head = Column(String(100))
    Cost_Category = Column(String(100))
    Cost_Sub_Category = Column(String(100))
    
    # Flags
    SL = Column(String(50))
    Rev_Cost_Flag = Column(String(10))
    
    # Indexes for common query patterns
    __table_args__ = (
        Index('idx_vertical_year', 'Vertical', 'Year'),
        Index('idx_customer_year', 'Customer_ID', 'Year'),
        Index('idx_project_month', 'Project_ID', 'Month_Year'),
        Index('idx_bu_quarter', 'Business_Unit', 'Quarter'),
    )
    
    def __repr__(self):
        return f"<ProjectFinancials(id={self.id}, Project_ID='{self.Project_ID}', Month_Year='{self.Month_Year}')>"
