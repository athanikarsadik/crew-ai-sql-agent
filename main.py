import os
from crewai import Agent, Task, Crew
from dotenv import load_dotenv
from crewai_tools import NL2SQLTool, CodeInterpreterTool
from langchain_openai import ChatOpenAI
from langchain.tools import tool
from typing import List
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
import pandas as pd
import subprocess

load_dotenv()

DB_SERVER = os.environ.get("DATABASE_SERVER")
DB_NAME = os.environ.get("DATABASE_NAME")
DB_USER = os.environ.get("DATABASE_USER")
DB_PASSWORD = os.environ.get("DATABASE_PASSWORD")
# Load environment variables
CONNECTION_STRING = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_SERVER}/{DB_NAME}"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Initialize ChatOpenAI model
llm = ChatOpenAI(model="gpt-4o", openai_api_key=OPENAI_API_KEY)


@tool
def execute_sql(sql_query: str) -> str:
    """Executes an SQL query against the database and returns the result."""
    try:
        engine = create_engine(CONNECTION_STRING)
        with engine.connect() as connection:
            result = connection.execute(text(sql_query))
            if result.returns_rows:
                df = pd.DataFrame(result.fetchall(), columns=result.keys())
                return df.to_markdown(index=False)
            else:
                return "Query executed successfully, but no data returned."
    except SQLAlchemyError as e:
        return f"Error executing SQL query: {e}"


def create_sql_agent(database_url):
    sql_tool = NL2SQLTool(db_uri=database_url)
    return Agent(
        role='SQL Query Expert',
        goal="Translate natural language queries to SQL and execute them.",
        backstory="An expert in database interactions with a knack for writing SQL queries.",
        tools=[sql_tool, execute_sql],
        llm=llm,
        verbose=True
    )

def create_data_analyst_agent():
    code_executor_tool = CodeInterpreterTool()
    return Agent(
        role="Data Analyst",
        goal="Analyze data from the database, create visualizations, and write reports.",
        backstory="An expert in data analysis, capable of writing Python code to visualize data.",
        tools=[code_executor_tool],
        llm=llm,
        verbose=True,
        allow_code_execution=True
    )

def create_tasks(sql_agent, data_analyst_agent, user_input):
    sql_task = Task(
        description=f"Generate and execute an SQL query to answer the question: {user_input}",
        agent=sql_agent,
        expected_output="SQL query results in pandas dataframe format."
    )
    data_analysis_task = Task(
        description="Take the SQL query results and create a report with visualizations using python.",
        agent=data_analyst_agent,
        expected_output="A report with visualizations generated from the SQL query results."
    )
    return [sql_task, data_analysis_task]

if __name__ == "__main__":
    user_query = "What are the names of all the companies and their products in the database? Create a pie chart to show the proportion of products from each company. Save the plot to 'plot.png'"
    if len(os.sys.argv) > 1:
        user_query = " ".join(os.sys.argv[1:])
    sql_agent = create_sql_agent(CONNECTION_STRING)
    data_analyst_agent = create_data_analyst_agent()

    tasks = create_tasks(sql_agent, data_analyst_agent, user_query)
    crew = Crew(
        agents=[sql_agent, data_analyst_agent],
        tasks=tasks,
        verbose=True
    )

    result = crew.kickoff()
    # Save the output to a file
    with open("output.txt", "w") as f:
        f.write(result)
    print("\n\nResults:")
    print(result)