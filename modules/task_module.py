# task_module.py
from crewai import Task

from .output_json import OutputJson

def create_db_query_tasks(sql_agent, data_analyst_agent, user_input, needs_visuals):
    sql_task = Task(
        description=f"Generate and execute an SQL query to answer the question: {user_input}",
        agent=sql_agent,
        expected_output="SQL query results in pandas dataframe format."
    )
    if needs_visuals:
        data_analysis_task = Task(
            description=f"Take the SQL query results and create relevant visualizations using Python. Save the generated image files in the 'data/' folder. For each visualization, provide a concise description explaining the insights. Return a list of dictionaries, where each dictionary contains the 'image_name' and its 'description'.",
            agent=data_analyst_agent,
            output_json= OutputJson,
            expected_output="A list of dictionaries, each containing the 'image_name' and 'description' of a visualization."
        )
        return [sql_task, data_analysis_task]
    else:
         data_analysis_task = Task(
            description=f"Take the SQL query results and create a well-formatted text report to answer: {user_input}.",
            agent=data_analyst_agent,
            expected_output="A well-formatted text report generated from the SQL query results."
        )
         return [sql_task, data_analysis_task]

def create_classification_task(classifier_agent, user_query):
    return Task(
        description=f"Classify the following user query to determine if it requires database interaction and if visualizations are needed: '{user_query}'. "
                    "Possible classifications: "
                    "1. 'db_query_with_visuals' (requires database and visuals are requested or necessary), "
                    "2. 'db_query_without_visuals' (requires database but visuals are not needed), "
                    "3. 'general_query' (does not require database interaction). "
                    "Return only the classification.",
        agent=classifier_agent,
        expected_output="The classification of the user query. Return only the classification string."
    )
def create_generic_task(generic_agent, user_query):
    return Task(
        description=f"Answer the following general query: {user_query}",
        agent=generic_agent,
        expected_output="A helpful answer to the general query."
    )