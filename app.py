import streamlit as st
import plotly.graph_objects as go

from cohere_client import ask_cohere
from market_data import get_stock_data, get_stock_history
from news import get_company_news
from rag import search_documents
from voice import speech_to_text


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="NSE AI Agent",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown(
    """
    <style>

    /* ==============================
       GLOBAL
       ============================== */

    .stApp {
        background:
            radial-gradient(
                circle at top right,
                rgba(30, 90, 160, 0.20),
                transparent 35%
            ),
            radial-gradient(
                circle at bottom left,
                rgba(0, 180, 140, 0.10),
                transparent 30%
            ),
            #07111f;
    }

    .main {
        padding-top: 1rem;
    }

    /* ==============================
       HEADER
       ============================== */

    .hero {
        padding: 25px 30px;
        border-radius: 20px;
        margin-bottom: 25px;

        background:
            linear-gradient(
                135deg,
                rgba(15, 35, 60, 0.95),
                rgba(9, 24, 42, 0.90)
            );

        border: 1px solid rgba(255,255,255,0.08);

        box-shadow:
            0 15px 40px rgba(0,0,0,0.30);
    }

    .hero-title {
        font-size: 42px;
        font-weight: 800;
        color: #ffffff;
        margin-bottom: 5px;
    }

    .hero-subtitle {
        font-size: 18px;
        color: #aab9cc;
    }

    .market-status {
        display: inline-block;
        padding: 6px 14px;
        border-radius: 20px;

        background: rgba(0, 200, 140, 0.12);
        border: 1px solid rgba(0, 200, 140, 0.30);

        color: #39e6ad;
        font-size: 13px;
        font-weight: 600;
    }

    /* ==============================
       AI CARD
       ============================== */

    .ai-card {
        padding: 25px;
        border-radius: 18px;

        background:
            linear-gradient(
                135deg,
                rgba(20, 42, 70, 0.90),
                rgba(11, 28, 48, 0.90)
            );

        border: 1px solid rgba(100,170,255,0.15);

        margin-bottom: 20px;
    }

    .ai-title {
        font-size: 23px;
        font-weight: 700;
        color: white;
    }

    .ai-description {
        color: #9fb0c5;
        margin-top: 5px;
    }

    /* ==============================
       STOCK CARDS
       ============================== */

    .stock-header {
        padding: 22px;
        border-radius: 18px;

        background:
            linear-gradient(
                135deg,
                #102944,
                #0b1b2d
            );

        border: 1px solid rgba(255,255,255,0.08);

        margin-top: 20px;
        margin-bottom: 15px;
    }

    .stock-symbol {
        font-size: 14px;
        color: #8fa4bd;
        font-weight: 600;
        letter-spacing: 1px;
    }

    .stock-price {
        font-size: 38px;
        font-weight: 800;
        color: white;
    }

    .stock-positive {
        color: #35df9b;
        font-weight: 700;
    }

    /* ==============================
       NEWS CARDS
       ============================== */

    .news-card {
        padding: 16px;
        margin-bottom: 12px;

        border-radius: 14px;

        background: rgba(18, 38, 62, 0.75);

        border: 1px solid rgba(255,255,255,0.07);
    }

    .news-title {
        color: #ffffff;
        font-weight: 600;
        font-size: 15px;
    }

    .news-date {
        color: #7f93aa;
        font-size: 12px;
        margin-top: 5px;
    }

    /* ==============================
       SIDEBAR
       ============================== */

    section[data-testid="stSidebar"] {
        background:
            linear-gradient(
                180deg,
                #081625,
                #06111e
            );
    }

    /* ==============================
       CHAT
       ============================== */

    [data-testid="stChatMessage"] {
        border-radius: 16px;
        margin-bottom: 10px;
    }

    /* ==============================
       BUTTONS
       ============================== */

    .stButton > button {
        border-radius: 10px;
        border: 1px solid rgba(255,255,255,0.10);
    }

    /* ==============================
       FOOTER
       ============================== */

    .footer {
        text-align: center;
        color: #647890;
        padding: 30px;
        font-size: 12px;
    }

    </style>
    """,
    unsafe_allow_html=True,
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
# SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown("## 📈 NSE AI Agent")

    st.caption(
        "AI-powered Indian stock market assistant"
    )

    st.divider()

    st.markdown("### ⚡ Quick Questions")

    if st.button(
        "📊 What is NSE?",
        use_container_width=True
    ):
        st.session_state.quick_question = (
            "What is NSE?"
        )

    if st.button(
        "📈 TCS current price",
        use_container_width=True
    ):
        st.session_state.quick_question = (
            "What is the current price of TCS?"
        )

    if st.button(
        "🏦 Infosys analysis",
        use_container_width=True
    ):
        st.session_state.quick_question = (
            "Give me an analysis of Infosys"
        )

    if st.button(
        "📰 Latest Reliance news",
        use_container_width=True
    ):
        st.session_state.quick_question = (
            "What is the latest news about Reliance?"
        )

    st.divider()

    st.markdown("### 🧠 AI Components")

    st.markdown(
        """
        🟢 **Cohere LLM**

        🟢 **RAG Knowledge Base**

        🟢 **Live Market Data**

        🟢 **Company News**

        🟢 **Technical Charts**

        🟢 **Voice Input**
        """
    )

    st.divider()

    st.caption(
        "NSE AI Agent • Academic Project"
    )


# =========================================================
# HERO HEADER
# =========================================================

st.markdown(
    """
    <div class="hero">

        <div class="hero-title">
            📈 NSE AI Agent
        </div>

        <div class="hero-subtitle">
            Intelligent National Stock Exchange Assistant
        </div>

        <br>

        <span class="market-status">
            ● AI MARKET ASSISTANT
        </span>

    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# AI ASSISTANT CARD
# =========================================================

st.markdown(
    """
    <div class="ai-card">

        <div class="ai-title">
            🤖 Ask the NSE AI Assistant
        </div>

        <div class="ai-description">
            Ask about NSE, stocks, companies, NIFTY,
            market data and financial news.
        </div>

    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# DISPLAY CHAT HISTORY
# =========================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# =========================================================
# QUICK QUESTION
# =========================================================

question = None

if "quick_question" in st.session_state:

    question = st.session_state.quick_question

    del st.session_state.quick_question


# =========================================================
# CHAT INPUT
# =========================================================

prompt = st.chat_input(
    "Type or speak your question...",
    accept_audio=True,
    audio_sample_rate=16000,
    key="nse_chat_input",
)


# =========================================================
# TEXT / VOICE
# =========================================================

if prompt:

    if prompt.text:

        question = prompt.text.strip()

    elif prompt.audio:

        with st.spinner(
            "🎤 Converting voice to text..."
        ):

            try:

                question = speech_to_text(
                    prompt.audio
                )

                if question:
                    question = question.strip()

            except Exception as e:

                st.error(
                    f"Voice processing error: {e}"
                )

                question = None

        if question:

            st.success(
                f"🎤 You said: {question}"
            )

        else:

            st.error(
                "❌ Could not understand the voice."
            )


# =========================================================
# PROCESS QUESTION
# =========================================================

if question:

    with st.chat_message("user"):

        st.markdown(question)

    st.session_state.messages.append(
        {
            "role": "user",
            "content": question,
        }
    )


    # =====================================================
    # STOCK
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
        "🔎 Searching knowledge base..."
    ):

        try:

            rag_results = search_documents(
                question,
                n_results=3
            )

        except Exception:

            rag_results = []


    if rag_results:

        rag_context = "\n\n".join(
            rag_results
        )


    # =====================================================
    # MARKET DATA
    # =====================================================

    if stock_symbol:

        with st.spinner(
            "📊 Fetching market data..."
        ):

            try:

                stock_data = get_stock_data(
                    stock_symbol
                )

            except Exception as e:

                stock_data = None

                st.warning(
                    f"Market data error: {e}"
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
            "📰 Fetching latest news..."
        ):

            try:

                news_items = get_company_news(
                    company_name,
                    5
                )

            except Exception:

                news_items = []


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
            "🤖 NSE AI Agent is thinking..."
        ):

            try:

                answer = ask_cohere(
                    question,
                    market_context,
                    news_context,
                    rag_context,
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
                    f"LLM error: {e}"
                )


# =========================================================
# STOCK DASHBOARD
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

        # =================================================
        # STOCK HEADER
        # =================================================

        change_percent = stock_data[
            "change_percent"
        ]

        change_class = (
            "stock-positive"
            if change_percent >= 0
            else ""
        )

        st.markdown(
            f"""
            <div class="stock-header">

                <div class="stock-symbol">
                    {stock_data['symbol']}
                </div>

                <div class="stock-price">
                    ₹{stock_data['price']:.2f}
                </div>

                <div class="{change_class}">
                    {'▲' if change_percent >= 0 else '▼'}
                    {stock_data['change']:.2f}
                    ({change_percent:.2f}%)
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )


        # =================================================
        # METRICS
        # =================================================

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "💰 Current Price",
            f"₹{stock_data['price']:.2f}"
        )

        col2.metric(
            "📊 Change",
            f"₹{stock_data['change']:.2f}"
        )

        col3.metric(
            "⬆️ Day High",
            f"₹{stock_data['high']:.2f}"
        )

        col4.metric(
            "⬇️ Day Low",
            f"₹{stock_data['low']:.2f}"
        )


        # =================================================
        # PRICE HISTORY
        # =================================================

        st.markdown("## 📈 Price History")


        time_frame = st.selectbox(

            "Select Time Frame",

            [
                "1 Week",
                "1 Month",
                "3 Months",
                "6 Months",
                "1 Year",
                "5 Years",
            ],

            index=1,

            key="time_frame_selector",
        )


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
        # HISTORICAL DATA
        # =================================================

        with st.spinner(
            f"Loading {time_frame} data..."
        ):

            try:

                history = get_stock_history(
                    stock_symbol,
                    selected_period
                )

            except Exception as e:

                history = None

                st.error(
                    f"Historical data error: {e}"
                )


        if history is not None and not history.empty:

            # =================================================
            # CHART TABS
            # =================================================

            chart_tab1, chart_tab2 = st.tabs(
                [
                    "📈 Closing Price",
                    "🕯️ Candlestick",
                ]
            )


            # =================================================
            # LINE CHART
            # =================================================

            with chart_tab1:

                line_fig = go.Figure()

                line_fig.add_trace(
                    go.Scatter(
                        x=history.index,
                        y=history["Close"],
                        mode="lines",
                        name="Close Price",
                        line=dict(
                            width=3
                        ),
                    )
                )

                line_fig.update_layout(

                    title=(
                        f"{stock_data['symbol']} - "
                        f"{time_frame}"
                    ),

                    xaxis_title="Date",

                    yaxis_title="Price (₹)",

                    hovermode="x unified",

                    height=520,

                    template="plotly_dark",

                    margin=dict(
                        l=20,
                        r=20,
                        t=60,
                        b=20,
                    ),
                )

                st.plotly_chart(
                    line_fig,
                    use_container_width=True,
                    key="line_chart",
                )


            # =================================================
            # CANDLESTICK
            # =================================================

            with chart_tab2:

                candle_fig = go.Figure()

                candle_fig.add_trace(
                    go.Candlestick(

                        x=history.index,

                        open=history["Open"],

                        high=history["High"],

                        low=history["Low"],

                        close=history["Close"],

                        name=stock_data["symbol"],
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

                    height=520,

                    template="plotly_dark",

                    margin=dict(
                        l=20,
                        r=20,
                        t=60,
                        b=20,
                    ),
                )

                st.plotly_chart(
                    candle_fig,
                    use_container_width=True,
                    key="candlestick_chart",
                )


        else:

            st.warning(
                f"No historical data available for {time_frame}."
            )


        # =================================================
        # NEWS SECTION
        # =================================================

        if company_name:

            st.divider()

            st.markdown("## 📰 Latest News")

            try:

                latest_news = get_company_news(
                    company_name,
                    5
                )

            except Exception:

                latest_news = []


            if latest_news:

                news_col1, news_col2 = st.columns(2)

                for index, item in enumerate(
                    latest_news
                ):

                    target_col = (
                        news_col1
                        if index % 2 == 0
                        else news_col2
                    )

                    with target_col:

                        st.markdown(
                            f"""
                            <div class="news-card">

                                <div class="news-title">
                                    📰 {item['title']}
                                </div>

                                <div class="news-date">
                                    {item['published']}
                                </div>

                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

                        if item.get("link"):

                            st.link_button(
                                "Read News",
                                item["link"],
                            )


# =========================================================
# FOOTER
# =========================================================

st.markdown(
    """
    <div class="footer">
        NSE AI Agent • Powered by AI, RAG, Market Data & News
    </div>
    """,
    unsafe_allow_html=True,
)