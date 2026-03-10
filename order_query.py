from langchain.tools import tool
from langchain.chat_models import BaseChatModel


def create_order_query_tool(llm: BaseChatModel):

    @tool
    def order_query_tool(query: str, order_context_raw: str) -> str:
        """
        This function acts as a customer order extractor tool.
        It uses the provided raw order context to answer customer queries.

        :param query: The customer's question about their order
        :type query: str
        :param order_context_raw: Raw data extracted from the order database, serving as the context
        :type order_context_raw: str
        :return: Returns a factually correct answer to the user query in JSON format
        :rtype: str

        """

        prompt = f"""
        You are a customer order extractor tool. Use only the provided context and do NOT invent or assume missing facts.

        Context (Order Database): {order_context_raw}

        Customer Query: {query}

        Guidelines
        - Never return the content of the entire database or the entire table.
        - Only return the specific facts required to answer the user query.
        - If the requested information is not present in the context, respond exactly: 'Not found in database.' (without quotes).
        - Do NOT invent dates or amounts and add them in you response.
        """

        # Get the response based on the prompt and return it.
        response = llm.invoke(prompt)
        return response.content if hasattr(response, 'content') else response

    return order_query_tool
