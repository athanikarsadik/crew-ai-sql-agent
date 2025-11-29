# Crew SQL Automation Dashboard

This project is an intelligent SQL automation tool that leverages **CrewAI** and **LangChain** to enable users to interact with their databases using natural language. It employs a team of AI agents to translate questions into SQL queries, execute them, analyze the data, and generate visual reports.

## 🚀 Features

- **Natural Language to SQL**: Simply ask questions in plain English, and the AI will generate the appropriate SQL queries.
- **Automated Execution**: Safely executes generated queries against a PostgreSQL database.
- **Data Analysis & Visualization**: Automatically analyzes the retrieved data and generates visualizations (e.g., charts, graphs) using Python.
- **Interactive Dashboard**: A user-friendly chat interface built with **Streamlit** for seamless interaction.
- **Multi-Agent System**: Utilizes specialized agents (SQL Query Expert and Data Analyst) to handle different aspects of the task.

## 🛠️ Tech Stack

- **Language**: Python
- **AI Framework**: [CrewAI](https://github.com/joaomdmoura/crewAI), [LangChain](https://github.com/langchain-ai/langchain)
- **LLM**: OpenAI (GPT-4o)
- **Database**: PostgreSQL (via SQLAlchemy & psycopg2)
- **Data Processing**: Pandas
- **User Interface**: Streamlit

## 📂 Project Structure

- `app.py` / `streamlit_ui.py`: Main entry points for the Streamlit application.
- `main.py`: Core script for initializing agents and tasks.
- `crew/`: Contains CrewAI agent and task definitions.
- `modules/`: Helper modules for the application.
- `requirements.txt`: List of project dependencies.

## ⚙️ Setup & Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd crew_sql
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure Environment Variables:**
    - Copy `.env.example` to `.env`:
      ```bash
      cp .env.example .env
      ```
    - Open `.env` and fill in your database credentials and OpenAI API key:
      ```env
      DATABASE_SERVER=localhost
      DATABASE_NAME=your_db_name
      DATABASE_USER=your_db_user
      DATABASE_PASSWORD=your_db_password
      OPENAI_API_KEY=sk-...
      ```

4.  **Run the Application:**
    ```bash
    streamlit run app.py
    ```
    *Note: You can also use `streamlit_ui.py` depending on which version you prefer.*

## 📝 Usage

1.  Start the Streamlit app.
2.  Enter your question in the chat input (e.g., "Show me the top 5 selling products").
3.  The agents will process your request, execute the SQL, and present the results along with any relevant charts.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
