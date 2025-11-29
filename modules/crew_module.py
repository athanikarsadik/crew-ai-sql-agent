# crew_module.py
import json
import re
from crewai import Crew
from .agent_module import create_sql_agent, create_data_analyst_agent, create_generic_agent, create_classifier_agent
from .task_module import create_db_query_tasks, create_classification_task, create_generic_task
from .database_module import CONNECTION_STRING
from langchain_community.utilities import SQLDatabase
from langchain_community.tools.sql_database.tool import QuerySQLDatabaseTool

def run_crew(user_query):
    classifier_agent = create_classifier_agent()
    classification_task = create_classification_task(classifier_agent, user_query)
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
        result = crew.kickoff()
        items_list = result["items"]
        
        print(f"Raw Result from Data Analyst: {items_list}, type: {type(items_list)}")
        
        return items_list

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
        generic_task = create_generic_task(generic_agent,user_query)
        generic_crew = Crew(
            agents=[generic_agent],
            tasks=[generic_task],
            verbose=True
        )
        output_text = generic_crew.kickoff()
        return {"text": output_text, "image": None}
    else:
            return {"text": f"Could not classify the query: {user_query}. Classification output: {classification_result}", "image": None}