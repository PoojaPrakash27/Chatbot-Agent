import json
from langchain.tools import tool
from langchain.chat_models import BaseChatModel


def create_answer_tool(llm: BaseChatModel):

    @tool
    def answer_tool(tool_input: str, order_context_raw: str) -> str:
        """
        This function is designed to convert factual output from 'order_query_tool' into a polite user-facing reply. 
        Expects input in JSON format: {'query': original_customer_query, 'raw_response': factual_output_from_order_query_tool}".

        :param tool_input: A JSON string containing the original customer's question and the factual response extracted from order_query_tool_func.
        :type tool_input: str
        :param order_context_raw: Raw data extracted from the order database, serving as additional context.
        :type order_context_raw: str
        :return: Returns a accurate and friendly answer to the user query
        :rtype: str in JSON format
        """

        try:
            parsed_input = json.loads(tool_input)
            # Define possible key names for flexibility
            query_keys = ['query', 'user_query',
                          'customer_query', 'original_query']
            raw_response_keys = ['raw_response',
                                 'factual_output', 'tool_output', 'data_from_tool']

            # Search for query key
            for key in query_keys:
                if key in parsed_input:
                    query = parsed_input[key]
                    break

            # Search for raw_response key
            for key in raw_response_keys:
                if key in parsed_input:
                    raw_response = parsed_input[key]
                    break

        except json.JSONDecodeError:
            # If the agent doesn't provide JSON, assume the input is just the raw_response
            query = "Original query unknown (agent did not provide it in structured format)."
            raw_response = tool_input

        prompt = f"""
        You are a Polite Customer Order Assistant. Use the factual raw response provided and convert it into a short reply.

        Context (Database Extract): {order_context_raw}

        Customer Query: {query}

        Previous Response (facts from order_query_tool): {raw_response}

        Rules:
        - Never return the content of the entire database.
        - Keep the reply brief (1-2 sentences), formal and empathetic where appropriate.
        - If raw response is 'Not found in database.', reply exactly: 'The requested information is not available at the moment.'
        - If the user asks for bulk data (e.g., 'give me order information for all customers'), reply exactly: 'The requested information can not be completed. Please wait while I connect you with a human Support Representative.'.
        """

        # Get the response based on the prompt and return it.
        response = llm.invoke(prompt)
        return response.content if hasattr(response, 'content') else response

    return answer_tool
