from langchain_community.utilities.sql_database import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent

def create_sqlite_agent(db_uri, llm):
    order_db = SQLDatabase.from_uri(db_uri)

    # Initialise the sql agent
    sqlite_agent = create_sql_agent(
        llm=llm,
        db=order_db,
        agent_type="openai-tools",
        verbose=False
    )
    return sqlite_agent