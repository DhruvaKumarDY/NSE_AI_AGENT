import streamlit as st
import plotly.graph_objects as go

from cohere_client import ask_cohere
from market_data import get_stock_data, get_stock_history
from news import get_company_news
from rag import search_documents


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="NSE AI Agent",
    page_icon="📈",
    layout="wide",
)


# =========================================================
# TITLE
# =========================================================

st.title("📈 NSE AI Agent")

st.subheader(
    "Intelligent National Stock Exchange Assistant"
)

st.write(
    "Ask questions about NSE, stocks, companies, "
    "NIFTY and the Indian stock market."
)


# =========================================================
# STOCK SYMBOL MAPPING
# =========================================================

STOCK_SYMBOLS = {
    "tcs": "TCS.NS",
    "infosys": "INFY.NS",
    "infy": "INFY.NS",
    "reliance": "RELIANCE.NS",
    "hdfc bank": "HDFCBANK.NS",
    "hdfcbank": "HDFCBANK.NS",
    "icici bank": "ICICIBANK.NS",
    "icicibank": "ICICIBANK.NS",
    "sbi": "SBIN.NS",
    "sbin": "SBIN.NS",
    "itc": "ITC.NS",
    "wipro": "WIPRO.NS",
}


# =========================================================
# COMPANY NAMES
# =========================================================

COMPANIES = {
    "tcs": "TCS",
    "infosys": "Infosys",
    "infy": "Infosys",
    "reliance": "Reliance Industries",
    "hdfc bank": "HDFC Bank",
    "hdfcbank": "HDFC Bank",
    "icici bank": "ICICI Bank",
    "icicibank": "ICICI Bank",
    "sbi": "State Bank of India",
    "itc": "ITC",
    "wipro": "Wipro",
}


# =========================================================
# FUNCTIONS
# =========================================================

def find_stock_symbol(question):

    question_lower = question.lower()

    for company, symbol in STOCK_SYMBOLS.items():

        if company in question_lower:
            return symbol

    return None


def find_company_name(question):

    question_lower = question.lower()

    for name, company in COMPANIES.items():

        if name in question_lower:
            return company

    return None


def format_market_data(data):

    if not data:
        return ""

    return f"""
Stock: {data['symbol']}

Current Price: ₹{data['price']:.2f}

Open: ₹{data['open']:.2f}

Day High: ₹{data['high']:.2f}

Day Low: ₹{data['low']:.2f}

Previous Close: ₹{data['previous_close']:.2f}

Change: ₹{data['change']:.2f}

Change Percentage: {data['change_percent']:.2f}%

Volume: {data['volume']}
"""


# =========================================================
# SESSION STATE
# =========================================================

if "messages" not in st.session_state:

    st.session_state.messages = []


if "selected_stock" not in st.session_state:

    st.session_state.selected_stock = None


if "stock_data" not in st.session_state:

    st.session_state.stock_data = None


# =========================================================
# DISPLAY CHAT HISTORY
# =========================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# =========================================================
# CHAT INPUT
# =========================================================

question = st.chat_input(
    "Ask about NSE or a stock..."
)


# =========================================================
# PROCESS QUESTION
# =========================================================

if question:

    # =====================================================
    # DISPLAY USER QUESTION
    # =====================================================

    with st.chat_message("user"):

        st.markdown(question)


    st.session_state.messages.append(
        {
            "role": "user",
            "content": question,
        }
    )


    # =====================================================
    # FIND STOCK
    # =====================================================

    stock_symbol = find_stock_symbol(
        question
    )


    if stock_symbol:

        st.session_state.selected_stock = (
            stock_symbol
        )


    market_context = ""

    stock_data = None

    news_context = ""

    company_name = find_company_name(
        question
    )

    rag_context = ""


    # =====================================================
    # RAG
    # =====================================================

    with st.spinner(
        "Searching NSE knowledge base..."
    ):

        rag_results = search_documents(
            question,
            n_results=3
        )


    if rag_results:

        rag_context = "\n\n".join(
            rag_results
        )


    # =====================================================
    # MARKET DATA
    # =====================================================

    if stock_symbol:

        with st.spinner(
            "Fetching market data..."
        ):

            stock_data = get_stock_data(
                stock_symbol
            )


        if stock_data:

            st.session_state.stock_data = (
                stock_data
            )

            market_context = (
                format_market_data(
                    stock_data
                )
            )


    # =====================================================
    # NEWS
    # =====================================================

    if company_name:

        with st.spinner(
            "Fetching latest news..."
        ):

            news_items = get_company_news(
                company_name,
                5
            )


        if news_items:

            for index, item in enumerate(
                news_items,
                start=1
            ):

                news_context += f"""
News {index}:

Title: {item['title']}

Published: {item['published']}

Link: {item['link']}
"""


    # =====================================================
    # COHERE
    # =====================================================

    with st.chat_message("assistant"):

        with st.spinner(
            "NSE AI Agent is thinking..."
        ):

            try:

                answer = ask_cohere(
                    question,
                    market_context,
                    news_context,
                    rag_context
                )


                st.markdown(answer)


                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer,
                    }
                )


            except Exception as e:

                st.error(
                    f"Error: {e}"
                )


# =========================================================
# STOCK DASHBOARD
# OUTSIDE `if question`
# =========================================================

if st.session_state.selected_stock:

    stock_symbol = (
        st.session_state.selected_stock
    )

    stock_data = (
        st.session_state.stock_data
    )


    if stock_data:

        st.divider()


        st.subheader(
            f"📊 {stock_data['symbol']} Market Data"
        )


        # =================================================
        # MARKET METRICS
        # =================================================

        col1, col2, col3, col4 = st.columns(4)


        col1.metric(
            "Current Price",
            f"₹{stock_data['price']:.2f}"
        )


        col2.metric(
            "Change",
            f"₹{stock_data['change']:.2f}"
        )


        col3.metric(
            "Day High",
            f"₹{stock_data['high']:.2f}"
        )


        col4.metric(
            "Day Low",
            f"₹{stock_data['low']:.2f}"
        )


        # =================================================
        # PRICE HISTORY
        # =================================================

        st.subheader(
            "📈 Price History"
        )


        # =================================================
        # TIME FRAME
        # =================================================

        time_frame = st.selectbox(

            "📅 Select Time Frame",

            [
                "1 Week",
                "1 Month",
                "3 Months",
                "6 Months",
                "1 Year",
                "5 Years"
            ],

            index=1,

            key="time_frame_selector"
        )


        # =================================================
        # PERIOD MAP
        # =================================================

        period_map = {

            "1 Week": "5d",

            "1 Month": "1mo",

            "3 Months": "3mo",

            "6 Months": "6mo",

            "1 Year": "1y",

            "5 Years": "5y",

        }


        selected_period = (
            period_map[time_frame]
        )


        # =================================================
        # GET HISTORICAL DATA
        # =================================================

        with st.spinner(
            f"Loading {time_frame} data..."
        ):

            history = get_stock_history(
                stock_symbol,
                selected_period
            )


        if (
            history is not None
            and not history.empty
        ):

            # =================================================
            # LINE CHART
            # =================================================

            st.markdown(
                "### 📈 Closing Price"
            )


            line_fig = go.Figure()


            line_fig.add_trace(

                go.Scatter(

                    x=history.index,

                    y=history["Close"],

                    mode="lines",

                    name="Close Price"

                )

            )


            line_fig.update_layout(

                title=(
                    f"{stock_data['symbol']} - "
                    f"{time_frame} Closing Price"
                ),

                xaxis_title="Date",

                yaxis_title="Price (₹)",

                hovermode="x unified",

                height=500

            )


            st.plotly_chart(

                line_fig,

                use_container_width=True,

                key="line_chart"

            )


            # =================================================
            # CANDLESTICK
            # =================================================

            st.markdown(
                "### 🕯️ Candlestick Chart"
            )


            candle_fig = go.Figure()


            candle_fig.add_trace(

                go.Candlestick(

                    x=history.index,

                    open=history["Open"],

                    high=history["High"],

                    low=history["Low"],

                    close=history["Close"],

                    name=stock_data["symbol"]

                )

            )


            candle_fig.update_layout(

                title=(
                    f"{stock_data['symbol']} - "
                    f"{time_frame} Candlestick"
                ),

                xaxis_title="Date",

                yaxis_title="Price (₹)",

                xaxis_rangeslider_visible=False,

                hovermode="x unified",

                height=600

            )


            st.plotly_chart(

                candle_fig,

                use_container_width=True,

                key="candlestick_chart"

            )


        else:

            st.warning(
                f"No historical data available "
                f"for {time_frame}."
            )