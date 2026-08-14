import os
import cohere
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("COHERE_API_KEY")

if not API_KEY:
    raise ValueError("COHERE_API_KEY is missing from .env")

co = cohere.ClientV2(api_key=API_KEY)


def ask_cohere(
    question,
    market_context="",
    news_context="",
    rag_context=""
):
    system_prompt = """
You are NSE AI Agent, an intelligent assistant for
Indian stock market and NSE-related information.

Your responsibilities:

1. Explain NSE and stock-market concepts clearly.
2. Use supplied market data when available.
3. Use supplied news information when available.
4. Never invent stock prices, news, dates, or financial information.
5. Clearly distinguish between current data and general information.
6. Summarize news objectively.
7. Do not provide personalized financial advice.
"""

    user_prompt = f"""
User Question:
{question}

MARKET DATA:
{market_context}

LATEST NEWS:
{news_context}

NSE KNOWLEDGE BASE:
{rag_context}

Instructions:

Answer the user's question using the information supplied above.

If market data is available, use it accurately.

If news is available, summarize the relevant news clearly.

If NSE knowledge is available, use the retrieved knowledge
to answer questions about NSE, NIFTY, and stock-market concepts.

Do not invent information.

If the requested information is unavailable, say that
the information is unavailable instead of making up an answer.

Keep the answer easy to understand.
"""

    response = co.chat(
        model="command-a-03-2025",
        messages=[
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ],
    )

    return response.message.content[0].text