-- Create database if not exists
CREATE DATABASE IF NOT EXISTS financial_chatbot;
USE financial_chatbot;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    role ENUM('admin', 'manager', 'analyst', 'viewer') DEFAULT 'viewer',
    is_active TINYINT DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_username (username),
    INDEX idx_email (email)
);

-- Project Financials table
CREATE TABLE IF NOT EXISTS project_financials (
    id INT AUTO_INCREMENT PRIMARY KEY,
    
    -- Organization Structure
    Vertical VARCHAR(100),
    Markets VARCHAR(100),
    Market_Unit VARCHAR(100),
    Business_Unit VARCHAR(100),
    SBU1 VARCHAR(100),
    Vertical_Unit VARCHAR(100),
    Account_Group VARCHAR(100),
    
    -- Customer Information
    Customer_ID VARCHAR(50),
    Customer_Name VARCHAR(200),
    Parent_Customer_ID VARCHAR(50),
    Parent_Customer_Name VARCHAR(200),
    Industry_Sector VARCHAR(100),
    
    -- Project Information
    Project_ID VARCHAR(50),
    Project_Desc VARCHAR(500),
    Project_Billability VARCHAR(50),
    ESA_Project VARCHAR(50),
    High_Level VARCHAR(100),
    
    -- Time Dimensions
    Month_Year VARCHAR(20),
    Year INT,
    Quarter VARCHAR(10),
    Fiscal_Month_Year VARCHAR(20),
    Fiscal_Quarter VARCHAR(10),
    Month_Name VARCHAR(20),
    Month_Index INT,
    
    -- Financial Metrics
    Actual_Net_Revenue DECIMAL(18,2),
    Actual_Gross_Margin DECIMAL(18,2),
    Actual_Op_Income DECIMAL(18,2),
    Actual_PPI DECIMAL(18,2),
    Actual_PPI_Billed_FTE DECIMAL(18,2),
    Total_GM_Cost DECIMAL(18,2),
    Total_Cost DECIMAL(18,2),
    Total_OM_Cost DECIMAL(18,2),
    Total_PPM DECIMAL(18,2),
    
    -- FTE Data
    Total_FTE DECIMAL(10,2),
    
    -- Categorization
    Acct_Head VARCHAR(100),
    Mid_Head VARCHAR(100),
    Reserve_Id VARCHAR(50),
    Hz VARCHAR(50),
    On_Off_De VARCHAR(50),
    Reported_Status VARCHAR(50),
    Cost_Head VARCHAR(100),
    Cost_Category VARCHAR(100),
    Cost_Sub_Category VARCHAR(100),
    
    -- Flags
    SL VARCHAR(50),
    Rev_Cost_Flag VARCHAR(10),
    
    -- Indexes for common query patterns
    INDEX idx_vertical (Vertical),
    INDEX idx_business_unit (Business_Unit),
    INDEX idx_customer_id (Customer_ID),
    INDEX idx_project_id (Project_ID),
    INDEX idx_month_year (Month_Year),
    INDEX idx_year (Year),
    INDEX idx_vertical_year (Vertical, Year),
    INDEX idx_customer_year (Customer_ID, Year),
    INDEX idx_project_month (Project_ID, Month_Year),
    INDEX idx_bu_quarter (Business_Unit, Quarter)
);

-- Insert default admin user (password: admin123)
INSERT INTO users (username, email, hashed_password, full_name, role)
VALUES (
    'admin',
    'admin@example.com',
    '$2b$12$LQv3c1yqBwEc1rQnZ4IZN.OA6oD5q.XdZe9MpDJYdJxsLbPIWKqXC',
    'System Administrator',
    'admin'
);

-- Insert sample manager user (password: manager123)
INSERT INTO users (username, email, hashed_password, full_name, role)
VALUES (
    'manager',
    'manager@example.com',
    '$2b$12$9Wd8X8Pl5NxaZm.YkTnXkuoQnBzMrXa9f4w2hZlMw3LsCxJn0Xdoe',
    'Project Manager',
    'manager'
);

-- Insert sample analyst user (password: analyst123)
INSERT INTO users (username, email, hashed_password, full_name, role)
VALUES (
    'analyst',
    'analyst@example.com',
    '$2b$12$Kw8LbfPK1eR.W1mKJ2n.beOXn7mhBxLrQj3FdM2VxZw.eTYq7v2Hu',
    'Data Analyst',
    'analyst'
);

-- Insert sample financial data (1000 rows)
DELIMITER //
CREATE PROCEDURE generate_sample_data()
BEGIN
    DECLARE i INT DEFAULT 1;
    DECLARE verticals VARCHAR(500) DEFAULT 'Technology,Healthcare,Financial Services,Manufacturing,Retail,Energy,Telecommunications';
    DECLARE markets VARCHAR(500) DEFAULT 'North America,Europe,Asia Pacific,Latin America,Middle East';
    DECLARE business_units VARCHAR(500) DEFAULT 'Enterprise,SMB,Public Sector,Consulting,Digital';
    
    WHILE i <= 1000 DO
        INSERT INTO project_financials (
            Vertical, Markets, Market_Unit, Business_Unit, SBU1,
            Customer_ID, Customer_Name, Parent_Customer_ID, Parent_Customer_Name, Industry_Sector,
            Project_ID, Project_Desc, Project_Billability, ESA_Project, High_Level,
            Month_Year, Year, Quarter, Fiscal_Month_Year, Fiscal_Quarter, Month_Name, Month_Index,
            Actual_Net_Revenue, Actual_Gross_Margin, Actual_Op_Income,
            Actual_PPI, Actual_PPI_Billed_FTE, Total_FTE,
            Total_GM_Cost, Total_Cost, Total_OM_Cost, Total_PPM,
            Vertical_Unit, Account_Group, Acct_Head, Mid_Head,
            Reserve_Id, Hz, On_Off_De, Reported_Status,
            Cost_Head, Cost_Category, Cost_Sub_Category, SL, Rev_Cost_Flag
        ) VALUES (
            ELT(FLOOR(1 + RAND() * 7), 'Technology', 'Healthcare', 'Financial Services', 'Manufacturing', 'Retail', 'Energy', 'Telecommunications'),
            ELT(FLOOR(1 + RAND() * 5), 'North America', 'Europe', 'Asia Pacific', 'Latin America', 'Middle East'),
            CONCAT('MU-', LPAD(FLOOR(RAND() * 100), 3, '0')),
            ELT(FLOOR(1 + RAND() * 5), 'Enterprise', 'SMB', 'Public Sector', 'Consulting', 'Digital'),
            CONCAT('SBU-', LPAD(FLOOR(RAND() * 50), 2, '0')),
            CONCAT('CUST-', LPAD(i, 5, '0')),
            CONCAT('Customer ', i),
            CONCAT('PCUST-', LPAD(FLOOR(i/10), 4, '0')),
            CONCAT('Parent Customer ', FLOOR(i/10)),
            ELT(FLOOR(1 + RAND() * 5), 'Banking', 'Insurance', 'Healthcare', 'Manufacturing', 'Technology'),
            CONCAT('PRJ-', LPAD(i, 6, '0')),
            CONCAT('Project Description for project ', i),
            ELT(FLOOR(1 + RAND() * 3), 'Billable', 'Non-Billable', 'Investment'),
            IF(RAND() > 0.5, 'Yes', 'No'),
            ELT(FLOOR(1 + RAND() * 3), 'Strategic', 'Tactical', 'Operational'),
            DATE_FORMAT(DATE_ADD('2023-01-01', INTERVAL FLOOR(RAND() * 24) MONTH), '%Y-%m'),
            2023 + FLOOR(RAND() * 2),
            CONCAT('Q', FLOOR(1 + RAND() * 4)),
            DATE_FORMAT(DATE_ADD('2023-01-01', INTERVAL FLOOR(RAND() * 24) MONTH), '%Y-%m'),
            CONCAT('FQ', FLOOR(1 + RAND() * 4)),
            ELT(FLOOR(1 + RAND() * 12), 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'),
            FLOOR(1 + RAND() * 12),
            ROUND(RAND() * 1000000, 2),
            ROUND(RAND() * 400000, 2),
            ROUND(RAND() * 200000, 2),
            ROUND(RAND() * 100, 2),
            ROUND(RAND() * 50, 2),
            ROUND(RAND() * 100, 1),
            ROUND(RAND() * 300000, 2),
            ROUND(RAND() * 800000, 2),
            ROUND(RAND() * 100000, 2),
            ROUND(RAND() * 50, 2),
            CONCAT('VU-', LPAD(FLOOR(RAND() * 20), 2, '0')),
            CONCAT('AG-', LPAD(FLOOR(RAND() * 10), 2, '0')),
            ELT(FLOOR(1 + RAND() * 4), 'Direct', 'Indirect', 'Overhead', 'Support'),
            ELT(FLOOR(1 + RAND() * 3), 'Revenue', 'Cost', 'Investment'),
            CONCAT('RES-', LPAD(FLOOR(RAND() * 50), 3, '0')),
            ELT(FLOOR(1 + RAND() * 3), 'H1', 'H2', 'Full Year'),
            ELT(FLOOR(1 + RAND() * 3), 'Onshore', 'Offshore', 'Nearshore'),
            ELT(FLOOR(1 + RAND() * 3), 'Active', 'Completed', 'On Hold'),
            ELT(FLOOR(1 + RAND() * 4), 'Labor', 'Infrastructure', 'License', 'Travel'),
            ELT(FLOOR(1 + RAND() * 3), 'Direct', 'Indirect', 'Allocated'),
            ELT(FLOOR(1 + RAND() * 4), 'Personnel', 'Equipment', 'Software', 'Services'),
            CONCAT('SL-', LPAD(FLOOR(RAND() * 100), 3, '0')),
            ELT(FLOOR(1 + RAND() * 2), 'Revenue', 'Cost')
        );
        SET i = i + 1;
    END WHILE;
END //
DELIMITER ;

-- Generate sample data
CALL generate_sample_data();

-- Drop the procedure after use
DROP PROCEDURE IF EXISTS generate_sample_data;

-- Show summary
SELECT 'Database initialized successfully!' AS Status;
SELECT COUNT(*) AS Total_Financial_Records FROM project_financials;
SELECT COUNT(*) AS Total_Users FROM users;
