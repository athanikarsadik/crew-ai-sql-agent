from crewai.tools import BaseTool
from langchain_community.tools.sql_database.tool import QuerySQLDatabaseTool
from langchain_community.utilities import SQLDatabase
from pydantic import BaseModel, Field

class SQLDatabaseQueryToolConfig(BaseModel):
    db_uri: str = Field(..., description="Database connection string")

    class Config:
        arbitrary_types_allowed = True

class SQLDatabaseQueryTool(BaseTool):
    name: str = "SQL Database Query"
    description: str = "Use this tool to query an SQL database."
    # args_schema: SQLDatabaseQueryToolConfig = SQLDatabaseQueryToolConfig
    # db: SQLDatabase = None
    # db_query_tool: QuerySQLDatabaseTool = None

    def __init__(self, db_uri: str):
        try:
            super().__init__()
            db = SQLDatabase.from_uri(db_uri)
            db_query_tool = QuerySQLDatabaseTool(db=db)
            print("Done")
        except Exception as e:
            print("Error initializing SQLDatabaseQueryTool:", str(e))

    def _run(self, db_uri: str, query: str) -> str:
        try:
            db = SQLDatabase.from_uri(db_uri)
            db_query_tool = QuerySQLDatabaseTool(db=db)
            return db_query_tool.run(query)
        except Exception as e:
            return f"Error querying database: {str(e)}"