# crew/crew_executor.py
import os
from crewai import Agent, Task, Crew
from dotenv import load_dotenv
from crewai_tools import NL2SQLTool, CodeInterpreterTool
from langchain_openai import ChatOpenAI
from langchain.tools import tool
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
import pandas as pd
import base64
import re
from langchain.memory import ConversationBufferMemory

load_dotenv()

DB_SERVER = os.environ.get("DATABASE_SERVER")
DB_NAME = os.environ.get("DATABASE_NAME")
DB_USER = os.environ.get("DATABASE_USER")
DB_PASSWORD = os.environ.get("DATABASE_PASSWORD")
CONNECTION_STRING = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_SERVER}/{DB_NAME}"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

llm = ChatOpenAI(model="gpt-4o", openai_api_key=OPENAI_API_KEY)
memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)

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
        verbose=True,
        memory=memory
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
        allow_code_execution=True,
        memory=memory
    )

def create_generic_agent():
    return Agent(
        role="General Assistant",
        goal="Answer general questions and provide helpful information.",
        backstory="A helpful AI assistant skilled in various topics.",
        llm=llm,
        verbose=True,
        memory=memory
    )

def create_classifier_agent():
    return Agent(
        role="Query Classifier",
        goal="Classify user queries to determine the appropriate course of action.",
        backstory="An expert in understanding user intent and categorizing queries.",
        llm=llm,
        verbose=True,
        memory=memory
    )

def create_db_query_tasks(sql_agent, data_analyst_agent, user_input, needs_visuals):
    sql_task = Task(
        description=f"Generate and execute an SQL query to answer the question: {user_input}",
        agent=sql_agent,
        expected_output="SQL query results in pandas dataframe format."
    )
    if needs_visuals:
        data_analysis_task = Task(
            description=f"Take the SQL query results and create a report with visualizations to answer: {user_input}. Ensure the visualization is displayed or saved in a format that can be returned.",
            agent=data_analyst_agent,
            expected_output="A report with visualizations generated from the SQL query results, with the visualization data returned."
        )
        return [sql_task, data_analysis_task]
    else:
        data_analysis_task = Task(
            description=f"Take the SQL query results and create a well-formatted text report to answer: {user_input}.",
            agent=data_analyst_agent,
            expected_output="A well-formatted text report generated from the SQL query results."
        )
        return [sql_task, data_analysis_task]

def run_crew(user_query):
    classifier_agent = create_classifier_agent()
    classification_task = Task(
        description=f"Classify the following user query to determine if it requires database interaction and if visualizations are needed: '{user_query}'. "
                    "Possible classifications: "
                    "1. 'db_query_with_visuals' (requires database and visuals are requested or necessary), "
                    "2. 'db_query_without_visuals' (requires database but visuals are not needed), "
                    "3. 'general_query' (does not require database interaction). "
                    "Return only the classification.",
        agent=classifier_agent,
        expected_output="The classification of the user query."
    )
    classification_crew = Crew(
        agents=[classifier_agent],
        tasks=[classification_task],
        verbose=True
    )
    classification_result = classification_crew.kickoff()
    classification_result = str(classification_result).strip()
    print(f"Classification Result: {classification_result}")

    if "db_query_with_visuals" == classification_result:
        sql_agent = create_sql_agent(CONNECTION_STRING)
        data_analyst_agent = create_data_analyst_agent()
        tasks = create_db_query_tasks(sql_agent, data_analyst_agent, user_query, needs_visuals=True)
        crew = Crew(
            agents=[sql_agent, data_analyst_agent],
            tasks=tasks,
            verbose=True
        )
        output_text = ""
        plot_image_base64 = None
        result = crew.kickoff()
        
        if hasattr(result, 'text') and result.text:
           output_text = result.text
           base64_pattern = re.compile(r"data:image\/(?:png|jpeg|jpg);base64,([A-Za-z0-9+/=]+)")
           match = base64_pattern.search(output_text)
           if match:
                plot_image_base64 = match.group(0)
                output_text = base64_pattern.sub("",output_text)
        elif isinstance(result, str):
            output_text = result
            base64_pattern = re.compile(r"data:image\/(?:png|jpeg|jpg);base64,([A-Za-z0-9+/=]+)")
            match = base64_pattern.search(output_text)
            if match:
                plot_image_base64 = match.group(0)
                output_text = base64_pattern.sub("",output_text)

        return {"text": output_text, "image": plot_image_base64}

    elif "db_query_without_visuals" == classification_result:
        sql_agent = create_sql_agent(CONNECTION_STRING)
        data_analyst_agent = create_data_analyst_agent()
        tasks = create_db_query_tasks(sql_agent, data_analyst_agent, user_query, needs_visuals=False)
        crew = Crew(
            agents=[sql_agent, data_analyst_agent],
            tasks=tasks,
            verbose=True
        )
        output_text = crew.kickoff()
        return {"text": output_text, "image": None}

    elif "general_query" == classification_result:
        generic_agent = create_generic_agent()
        generic_task = Task(
            description=f"Answer the following general query: {user_query}",
            agent=generic_agent,
            expected_output="A helpful answer to the general query."
        )
        generic_crew = Crew(
            agents=[generic_agent],
            tasks=[generic_task],
            verbose=True
        )
        output_text = generic_crew.kickoff()
        return {"text": output_text, "image": None}
    else:
            return {"text": f"Could not classify the query: {user_query}. Classification output: {classification_result}", "image": None}

if __name__ == "__main__":
    user_query = "What are the names of all the companies and their products in the database? Show a pie chart."
    output = run_crew(user_query)
    print("\n\nResults:")
    print(output)