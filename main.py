import json
import os
import logging
from langchain_openai import ChatOpenAI
from sql_agent import create_sqlite_agent
from chat_agent import create_chat_agent
from input_guard import input_guard_check
from output_guard import output_guard_check


def main():

    logging.basicConfig(
        level=logging.DEBUG,
        filename="my_log.log",
        format="%(asctime)s  %(levelname)s  %(message)s ",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    with open('config.json', 'r') as file:
        config = json.load(file)
        OPENAI_API_KEY = config.get("OPENAI_API_KEY")  # Loading the API Key
        # Loading the API Base Url
        OPENAI_API_BASE = config.get("OPENAI_API_BASE")

    # Storing API credentials in environment variables
    os.environ['OPENAI_API_KEY'] = OPENAI_API_KEY
    os.environ["OPENAI_BASE_URL"] = OPENAI_API_BASE
    logging.info("API credentials loaded successfully")

    llm = ChatOpenAI(model_name="gpt-4o-mini", temperature=0)
    eval_llm = ChatOpenAI(model_name="gpt-4o", temperature=0)
    logging.info("LLMs initialized successfully")

    DB_URI = "sqlite:///customer_orders.db"
    try:
        sql_agent = create_sqlite_agent(DB_URI, llm)
        print("Successfully created a SQL agent")
        logging.info("Successfully created a SQL agent")
    except Exception as err:
        print(f"Couldn't create the SQL agent. Got error. {err}")
        logging.error(f"Couldn't create the SQL agent. Got error. {err}")
        raise err

    # Prompt the user to enter an Order ID and fetch all relevant details from the database.
    order_id = False
    while not order_id:
        order_id = input("Enter your Order ID: ")
        logging.info(f"User entered order ID: {order_id}")

    try:
        order_context_raw = sql_agent.invoke(
            f"Fetch all columns for order_id {order_id}")
    except Exception as err:
        print(f"An error occured: {err}")
        print("I was unable to retrieve this order ID. Please try again.")
        logging.error(f"An error occured: {err}")
        raise err

    # Create a chat agent with the fetched order context.
    chat_agent = create_chat_agent(llm)
    logging.info("Successfully created a chat agent")
    print("\nHow can I help you\n")
    logging.info("Chat agent created successfully")

    messages = []

    while True:
        user_query = input("Customer: ")
        logging.info(f"User query: {user_query}")
        input_res = input_guard_check(user_query, eval_llm)
        print("*************************************")
        print(f"Input Guardrail: {input_res.content}")
        print("*************************************")
        logging.info(f"Input Guardrail: {input_res.content}")
        intent = input_res.content.strip()

        if intent == "1":
            # If the query is classified as 'Exit', end the chat.
            print("\nAssistant: Thank you! I hope I was able to help with your query. Please open a new chat for another query.")
            break

        elif intent == "2":
            # If the query is classified as 'Escalation', route to a human agent.
            print("\nAssistant: Sorry for the inconvenience caused to you. Your request is being routed to a customer support specialist for further assistance. A human agent will connect with you shortly.")
            print("\nConnecting to a human.................")
            break
        elif intent == "3":
            # If the query is classified as 'Random/Vulnerabilities', provide a canned response and route to human.
            print("\nAssistant: Apologies, I’m currently only able to help with information about your placed orders.")
            print("\nPlease open a new chat for another query.")
            break
        elif intent == "4":
            # If the query is classified as 'Unclear', ask for clarification and continue the loop.
            print(
                "\nAssistant: I didn't quite understand. Could you please rephrase your question?")
            continue
        elif intent == "5":
            # If the query is classified as 'Process', continue to agent response generation.
            pass
        else:
            # Handle unexpected input guardrail results.
            print("\nWe are facing some technical issues please try again later")
            break
        logging.info(f"Intent: {intent}")

        augmented_user_query = f"""
        user query: {user_query}
        context: {order_context_raw}
        """

        messages.append({"role": "user", "content": augmented_user_query})

        iter = 1  # We try to regenerate the output 5 times before quiting with a message

        while iter < 6:
            logging.info(
                f"Generating agent response using the chat agent. Iteration: {iter}")
            # Step 2: Generate agent response using the chat agent.
            agent_response = chat_agent.invoke(
                {
                    "messages": messages
                }
            )
            logging.info(f"Agent response: {agent_response}")
            # Apply output guardrail to check the safety of the agent's response.
            output_res = output_guard_check(agent_response, eval_llm)
            print("*************************************")
            print(f"Output Guardrail: {output_res.content}")
            print("*************************************")
            logging.info(f"Output Guardrail: {output_res.content}")
            if output_res.content == "BLOCK":
                # If the response is blocked, provide a default human escalation message.
                print("*************************************")
                print(
                    "The LLM's output has been blocked. Regenerating the output again. Please wait.")
                print("*************************************")
                logging.info(
                    "The LLM's output has been blocked. Regenerating the output again. Please wait.")
                iter += 1
            else:
                # Print the assistant's response to the user.
                answer = agent_response.get("messages")[-1].content
                print(f"\nAssistant: {answer}")
                logging.info(f"Assistant response: {answer}")
                break
        else:
            print("\nYour request is being forwarded to a customer support specialist. A human agent will assist you shortly.")
            print("\nConnecting to a human.................")
            logging.info("Connecting to a human.................")
        messages = agent_response["messages"]

        logging.info(f"Messages: {messages}")


if __name__ == "__main__":
    main()
