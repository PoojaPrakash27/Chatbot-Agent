# FoodHub Order Support Chatbot

An AI-powered chatbot agent that helps customers get answers about their food orders by querying the order database and returning concise, customer-friendly responses. Built for FoodHub, a food aggregator company.

## Problem

The number of online food delivery orders is growing quickly in cities, driven by students, working professionals, and busy families. Customers often ask about delivery time, order status, payment details, or return and replacement policies. Today, most of these queries are handled by human support teams, which leads to long wait times, inconsistent answers, and higher operational costs.

Assuming, FoodHub already stores structured order data in its database. This project uses that data to power an intelligent chatbot that can respond to customers in real time, reduce support load, and improve satisfaction.

## Objective

Design and implement a chatbot that:

1. Connects to the order database via an SQL agent to fetch accurate order details
2. Turns raw data into concise, polite, customer-friendly responses
3. Applies input and output guardrails for safe, controlled interactions
4. Escalates to human agents when needed

## Key Features

- **SQL Agent**: Fetches order details from a SQLite database using natural language. Users provide an Order ID; the agent retrieves all relevant columns for that order.
- **Order-Focused Q&A**: The chat agent uses the retrieved order context to answer questions about status, items, payment, delivery time, and related details.
- **Input Guardrails**: Classifies each user message into one of five intents—Exit, Escalation, Random/Vulnerability, Unclear, or Process—and routes accordingly. Off-topic or adversarial inputs are filtered; unclear queries trigger clarification; escalations go to human agents.
- **Output Guardrails**: Validates each response before it is shown. Blocks outputs that expose other customers’ data, contain harmful content, or fail to address the query. Regenerates responses when blocked (up to 5 attempts) and escalates to a human if generation keeps failing.
- **Tool-Based Agent**: Uses two tools—one to extract facts from order data and another to turn them into polite replies—keeping retrieval and formatting separate for clearer control.

## Project Structure

```
Agent/
├── main.py              # Entry point; orchestrates flow from Order ID input to chat loop
├── sql_agent.py         # Creates the SQL agent that queries customer_orders.db
├── chat_agent.py        # Creates the chat agent with order_query and refine_answer tools
├── order_query.py       # Tool: extracts factual answers from raw order context
├── refine_answer.py     # Tool: converts factual output into a customer-friendly reply
├── input_guard.py       # Intent classifier and input guardrail
├── output_guard.py      # Output safety checker
├── config.json          # API credentials (create your own; see Setup)
├── customer_orders.db   # SQLite database of customer orders
├── pyproject.toml       # Python dependencies
└── README.md
```

**Flow**: User enters Order ID → SQL agent fetches order data → Chat loop starts → Input guard classifies query → If Process, chat agent answers using tools → Output guard validates response → Reply shown or regenerated, or escalation triggered.

## Setup

1. Clone the repository and install dependencies:

   ```bash
   uv sync
   ```

   Or with pip:

   ```bash
   pip install -e .
   ```

2. Create a `config.json` file in the project root with your OpenAI API credentials:

   ```json
   {
     "OPENAI_API_KEY": "your-api-key",
     "OPENAI_API_BASE": "https://api.openai.com/v1"
   }
   ```

   Add `config.json` to `.gitignore` if it contains sensitive keys.

3. Run the application:

   ```bash
   python main.py
   ```

4. When prompted, enter a valid Order ID from the database, then type your questions in the chat loop.

## Potential Improvements

- **Configurable models**: Make the LLM model names configurable via environment variables or `config.json` instead of hardcoding in `main.py`.
- **Persistent conversation history**: Store chat history per session so the bot can reference earlier exchanges.
- **Multi-order support**: Allow users to switch between orders or ask about multiple orders in one session.
- **Structured logging**: Replace file-based logs with a structured logger (e.g., JSON) for easier monitoring and debugging.
- **API surface**: Expose the chatbot as a REST or WebSocket API for integration with web and mobile apps.
- **Evaluation harness**: Add automated tests or evaluation scripts to measure intent classification and output safety under different inputs.
- **Prompt versioning**: Version and store prompts in config or separate files for easier experimentation and rollback.
