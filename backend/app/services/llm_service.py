import httpx
import json
from typing import Optional, Dict, Any
from ..config import get_settings

settings = get_settings()


class LLMService:
    def __init__(self):
        self.base_url = settings.ollama_base_url
        self.model = settings.ollama_model
        
    async def generate_sql(self, user_question: str, table_schema: str, 
                           allowed_columns: list, user_role: str) -> Dict[str, Any]:
        """Generate SQL query from natural language question"""
        
        prompt = self._build_sql_prompt(user_question, table_schema, allowed_columns, user_role)
        
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "stream": False,
                        "options": {
                            "temperature": 0.1,
                            "top_p": 0.9,
                        }
                    }
                )
                response.raise_for_status()
                result = response.json()
                
                return self._parse_sql_response(result.get("response", ""))
        except httpx.TimeoutException:
            return {"error": "LLM request timed out", "sql": None}
        except httpx.HTTPError as e:
            return {"error": f"LLM request failed: {str(e)}", "sql": None}
    
    async def generate_response(self, question: str, query_results: str, 
                                 context: str = "") -> str:
        """Generate natural language response from query results"""
        
        prompt = f"""Based on the following data, provide a clear and concise answer to the user's question.

User Question: {question}

Query Results:
{query_results}

{f"Additional Context: {context}" if context else ""}

Provide a helpful, accurate response that directly addresses the question. 
If the data shows specific numbers, include them in your response.
Keep your response professional and easy to understand."""

        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "stream": False,
                        "options": {
                            "temperature": 0.7,
                        }
                    }
                )
                response.raise_for_status()
                result = response.json()
                return result.get("response", "I couldn't generate a response.")
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    def _build_sql_prompt(self, question: str, table_schema: str, 
                          allowed_columns: list, user_role: str) -> str:
        columns_str = ", ".join(allowed_columns)
        
        return f"""You are a SQL expert. Generate a MySQL query based on the user's question.

TABLE SCHEMA:
{table_schema}

ALLOWED COLUMNS FOR THIS USER (role: {user_role}):
{columns_str}

RULES:
1. ONLY use columns from the allowed list above
2. Always use the table name 'project_financials'
3. For aggregations, use appropriate GROUP BY clauses
4. Limit results to 1000 rows maximum unless user specifies otherwise
5. Use proper SQL syntax for MySQL
6. For date/time queries, use Month_Year, Year, Quarter columns
7. Return ONLY the SQL query, no explanations

USER QUESTION: {question}

SQL QUERY:"""

    def _parse_sql_response(self, response: str) -> Dict[str, Any]:
        """Parse and validate SQL from LLM response"""
        # Clean up the response
        sql = response.strip()
        
        # Remove markdown code blocks if present
        if sql.startswith("```sql"):
            sql = sql[6:]
        if sql.startswith("```"):
            sql = sql[3:]
        if sql.endswith("```"):
            sql = sql[:-3]
        
        sql = sql.strip()
        
        # Basic validation
        sql_upper = sql.upper()
        
        # Block dangerous operations
        dangerous_keywords = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "TRUNCATE", "CREATE", "GRANT", "REVOKE"]
        for keyword in dangerous_keywords:
            if keyword in sql_upper:
                return {
                    "error": f"Dangerous SQL operation detected: {keyword}",
                    "sql": None
                }
        
        # Ensure it's a SELECT query
        if not sql_upper.startswith("SELECT"):
            return {
                "error": "Only SELECT queries are allowed",
                "sql": None
            }
        
        return {"sql": sql, "error": None}
    
    async def check_health(self) -> bool:
        """Check if Ollama service is available"""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                return response.status_code == 200
        except:
            return False
