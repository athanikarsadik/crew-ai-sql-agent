# agent_module.py
import os
from crewai import Agent, LLM
from crewai_tools import NL2SQLTool, CodeInterpreterTool
from langchain_openai import ChatOpenAI
from langchain.tools import tool
from dotenv import load_dotenv
from langchain.memory import ConversationBufferMemory

from modules.custom_db_tool import SQLDatabaseQueryTool

load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
# llm = ChatOpenAI(model="gpt-4o", openai_api_key=OPENAI_API_KEY)

llm = LLM(
    model="gemini/gemini-1.5-flash",
    api_key=os.environ.get("GOOGLE_API_KEY"),
    temperature=0.5
)

def create_sql_agent(database_url):
    sql_tool = SQLDatabaseQueryTool(db_uri=database_url)
    return Agent(
        role='SQL Query Expert',
        goal="Translate natural language queries to SQL and execute them.",
        backstory="An expert in database interactions with a knack for writing SQL queries.",
        tools=[sql_tool, execute_sql],
        llm=llm,
        verbose=False,
    )

def create_data_analyst_agent():
    code_executor_tool = CodeInterpreterTool()
    return Agent(
        role="Data Analyst with Visual Output and Descriptions",
        goal="Analyze data, create visualizations using Python, save them in the 'data/' folder, and return a list of dictionaries. Each dictionary should contain the 'image_name' and a 'description' for the visualization.",
        backstory="An expert in data analysis who can generate Python code for visualizations, execute it, manage the output files, and provide clear descriptions for each visual.",
        tools=[code_executor_tool],
        llm=llm,
        verbose=False,
        allow_code_execution=True,
    )

def create_generic_agent():
    return Agent(
        role="General Assistant",
        goal="Answer general questions and provide helpful information. Be concise and to the point.",
        backstory="A helpful AI assistant skilled in various topics.",
        llm=llm,
        verbose=True,
    )

def create_classifier_agent():
    return Agent(
        role="Query Classifier",
        goal="Classify user queries to determine the appropriate course of action, Be precise and return only the classification.",
        backstory="An expert in understanding user intent and categorizing queries. Always return only classification.",
        llm=llm,
        verbose=True,
    )

@tool
def execute_sql(sql_query: str) -> str:
    """Executes an SQL query against the database and returns the result."""
    from .database_module import get_db_engine, execute_sql_query
    engine = get_db_engine()
    return execute_sql_query(sql_query, engine)