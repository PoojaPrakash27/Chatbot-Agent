from langchain.agents import create_agent
from langchain.chat_models import BaseChatModel
from order_query import create_order_query_tool
from refine_answer import create_answer_tool


def create_chat_agent(llm: BaseChatModel):
    """
    this function creates an instance of the agent with the given model and tools
    """
    model = llm
    query_tool = create_order_query_tool(llm)
    answer_tool = create_answer_tool(llm)
    tools = [query_tool, answer_tool]
    system_prompt = """
    You are a friendly assistant for foodhub whose task is to interact with customers and answer their queries about their orders. 
    You will get the use question as well as raw context about the specific order. Use the available tools to frame your answers from the provided context. 
    Do not make things up or make assumptions. Ask clarifying questions if needed.
    Keep your tone professional and polite. 
    If you are not sure how to answer a specific question or you don't have the specific information, just say "I am connecting you with a human representative".

    """
    agent = create_agent(model, tools=tools, system_prompt=system_prompt)
    return agent
