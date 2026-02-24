import streamlit as st
import yfinance as yf
import requests
import anthropic
import plotly.graph_objects as go
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.units import inch
import io
import time

# ─────────────────────────────
# API KEYS — works locally AND on Streamlit Cloud
# ─────────────────────────────
try:
    NEWS_API_KEY  = st.secrets["NEWS_API_KEY"]
    ANTHROPIC_KEY = st.secrets["ANTHROPIC_KEY"]
except:
    NEWS_API_KEY  = "2058f32852ae4f73a093d9cbacaa0146"
    ANTHROPIC_KEY = "paste_your_anthropic_key_here"

# ─────────────────────────────
# PAGE SETUP
# ─────────────────────────────
st.set_page_config(
    page_title = "Stock Intelligence Platform",
    page_icon  = "📊",
    layout     = "wide"
)

# ─────────────────────────────
# PASSWORD PROTECTION
# ─────────────────────────────
def check_password():
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if not st.session_state.authenticated:
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.markdown("""
            <div style="
                text-align: center;
                padding: 60px 0 20px 0;
            ">
                <h1 style="color: #58a6ff; font-size: 40px;">📊</h1>
                <h2 style="color: #58a6ff;">Stock Intelligence Platform</h2>
                <p style="color: #8b949e;">
                    Your personal AI-powered investment advisor
                </p>
            </div>
            """, unsafe_allow_html=True)

            password = st.text_input(
                "Password",
                type        = "password",
                placeholder = "Enter your password"
            )

            if st.button("🔓 Login", use_container_width=True):
                try:
                    correct = st.secrets["APP_PASSWORD"]
                except:
                    correct = "stockadvisor2026"

                if password == correct:
                    st.session_state.authenticated = True
                    st.rerun()
                else:
                    st.error("Incorrect password. Please try again.")

            st.markdown("""
            <p style="
                text-align: center;
                color: #8b949e;
                font-size: 12px;
                margin-top: 20px;
            ">
                ⚠️ For personal research only. Not financial advice.
            </p>
            """, unsafe_allow_html=True)

        st.stop()

check_password()

# ─────────────────────────────
# CUSTOM STYLING
# ─────────────────────────────
st.markdown("""
    <style>
        .stApp {
            background-color: #0e1117;
            color: #ffffff;
        }
        [data-testid="stSidebar"] {
            background-color: #161b22;
            border-right: 1px solid #30363d;
        }
        [data-testid="stSidebar"] * {
            color: #ffffff !important;
        }
        [data-testid="stSidebar"] label {
            color: #ffffff !important;
            font-size: 15px !important;
            font-weight: 500 !important;
        }
        [data-testid="stSidebar"] h2 {
            color: #58a6ff !important;
            font-size: 20px !important;
            font-weight: 700 !important;
        }
        [data-testid="stSidebar"] .stCaption p {
            color: #aaaaaa !important;
        }
        label {
            color: #ffffff !important;
            font-size: 14px !important;
            font-weight: 600 !important;
        }
        input {
            color: #ffffff !important;
            background-color: #161b22 !important;
            border: 1px solid #30363d !important;
            border-radius: 6px !important;
        }
        input::placeholder {
            color: #8b949e !important;
        }
        [data-testid="metric-container"] {
            background-color: #161b22;
            border: 1px solid #30363d;
            border-radius: 8px;
            padding: 15px;
        }
        [data-testid="metric-container"] label {
            color: #8b949e !important;
            font-size: 13px !important;
        }
        [data-testid="metric-container"] [data-testid="stMetricValue"] {
            color: #ffffff !important;
            font-size: 20px !important;
            font-weight: 700 !important;
        }
        .stButton > button {
            background-color: #238636 !important;
            color: #ffffff !important;
            border: none !important;
            border-radius: 6px !important;
            padding: 10px 20px !important;
            font-weight: bold !important;
            font-size: 15px !important;
        }
        .stButton > button:hover {
            background-color: #2ea043 !important;
        }
        h1, h2, h3 {
            color: #58a6ff !important;
        }
        p, span, div {
            color: #e6edf3;
        }
        .streamlit-expanderHeader {
            background-color: #161b22 !important;
            border: 1px solid #30363d !important;
            border-radius: 6px !important;
            color: #ffffff !important;
            font-weight: 600 !important;
        }
        hr {
            border-color: #30363d !important;
        }
        .stSelectbox > div > div {
            background-color: #161b22 !important;
            color: #ffffff !important;
            border: 1px solid #30363d !important;
        }
        .stMultiSelect > div > div {
            background-color: #161b22 !important;
            color: #ffffff !important;
            border: 1px solid #30363d !important;
        }
        .stAlert {
            background-color: #161b22 !important;
            border: 1px solid #30363d !important;
            color: #ffffff !important;
        }
        div[data-baseweb="popover"] * {
            background-color: #161b22 !important;
            color: #ffffff !important;
        }
        div[data-baseweb="popover"] {
            background-color: #161b22 !important;
        }
        div[role="option"] {
            background-color: #161b22 !important;
            color: #ffffff !important;
        }
        div[role="option"]:hover {
            background-color: #1f6feb !important;
            color: #ffffff !important;
        }
        div[aria-selected="true"] {
            background-color: #238636 !important;
            color: #ffffff !important;
        }
        [class*="menu"] {
            background-color: #161b22 !important;
            color: #ffffff !important;
        }
        [class*="option"] {
            background-color: #161b22 !important;
            color: #ffffff !important;
        }
        [class*="option"]:hover {
            background-color: #1f6feb !important;
        }
        ul[role="listbox"] {
            background-color: #161b22 !important;
            border: 1px solid #30363d !important;
        }
        ul[role="listbox"] li {
            background-color: #161b22 !important;
            color: #ffffff !important;
        }
        ul[role="listbox"] li:hover {
            background-color: #1f6feb !important;
            color: #ffffff !important;
        }
        .stDataFrame {
            background-color: #161b22 !important;
        }
        .stNumberInput > div > div > input {
            background-color: #161b22 !important;
            color: #ffffff !important;
            border: 1px solid #30363d !important;
        }
    </style>
""", unsafe_allow_html=True)

st.markdown("""
    <script>
    const observer = new MutationObserver(() => {
        document.querySelectorAll('[data-baseweb="popover"]').forEach(el => {
            el.style.backgroundColor = '#161b22';
            el.style.color = '#ffffff';
        });
        document.querySelectorAll('[role="option"]').forEach(el => {
            el.style.backgroundColor = '#161b22';
            el.style.color = '#ffffff';
        });
    });
    observer.observe(document.body, { childList: true, subtree: true });
    </script>
""", unsafe_allow_html=True)

# ─────────────────────────────
# SESSION STATE INIT
# ─────────────────────────────
if "portfolio" not in st.session_state:
    st.session_state.portfolio = []
if "alerts" not in st.session_state:
    st.session_state.alerts = []

# ─────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────
def format_billions(n):
    if n is None:
        return "N/A"
    return f"${n / 1_000_000_000:.2f}B"

def format_percent(n):
    if n is None:
        return "N/A"
    return f"{n * 100:.1f}%"

def get_news(company_name, ticker):
    url = (
        f"https://newsapi.org/v2/everything"
        f"?q={company_name} stock OR {ticker} shares"
        f"&sortBy=publishedAt"
        f"&pageSize=8"
        f"&language=en"
        f"&apiKey={NEWS_API_KEY}"
    )
    try:
        response = requests.get(url)
        return response.json().get("articles", [])
    except:
        return []

def get_topic_news(topic):
    url = (
        f"https://newsapi.org/v2/everything"
        f"?q={topic}"
        f"&sortBy=publishedAt"
        f"&pageSize=10"
        f"&language=en"
        f"&apiKey={NEWS_API_KEY}"
    )
    try:
        response = requests.get(url)
        return response.json().get("articles", [])
    except:
        return []

def get_ai_analysis(prompt):
    client  = anthropic.Anthropic(api_key=ANTHROPIC_KEY)
    message = client.messages.create(
        model      = "claude-sonnet-4-6",
        max_tokens = 2000,
        messages   = [{"role": "user", "content": prompt}]
    )
    return message.content[0].text

def score_news_sentiment(articles):
    if not articles:
        return [], 0, ""

    headlines = "\n".join([
        f"{i+1}. {a.get('title', '')} — {a.get('description', '')[:100]}"
        for i, a in enumerate(articles)
    ])

    prompt = f"""
    You are a financial sentiment analyst.
    Score each headline from a stock investment perspective.

    For EACH headline provide exactly:
    ARTICLE [number]: [POSITIVE/NEGATIVE/NEUTRAL] [score -10 to +10]

    Then at the end:
    OVERALL: [score -10 to +10] [one sentence summary]

    Headlines:
    {headlines}

    Only respond in the exact format above. Nothing else.
    """

    try:
        client   = anthropic.Anthropic(api_key=ANTHROPIC_KEY)
        message  = client.messages.create(
            model      = "claude-sonnet-4-6",
            max_tokens = 500,
            messages   = [{"role": "user", "content": prompt}]
        )
        response     = message.content[0].text
        lines        = response.strip().split("\n")
        scores       = []
        overall      = 0
        overall_text = ""

        for line in lines:
            line = line.strip()
            if line.startswith("ARTICLE"):
                try:
                    parts     = line.split(":")
                    sentiment = parts[1].strip().split()[0]
                    score     = int(parts[1].strip().split()[1])
                    scores.append({"sentiment": sentiment, "score": score})
                except:
                    scores.append({"sentiment": "NEUTRAL", "score": 0})
            elif line.startswith("OVERALL"):
                try:
                    parts        = line.split(":")
                    overall      = int(parts[1].strip().split()[0])
                    overall_text = " ".join(parts[1].strip().split()[1:])
                except:
                    overall      = 0
                    overall_text = ""

        return scores, overall, overall_text
    except:
        return [], 0, ""

def make_pdf(title, content):
    buffer = io.BytesIO()
    doc    = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story  = []
    story.append(Paragraph(title, styles["Title"]))
    story.append(Spacer(1, 0.3 * inch))
    for line in content.split("\n"):
        if line.strip():
            try:
                story.append(Paragraph(line, styles["Normal"]))
                story.append(Spacer(1, 0.1 * inch))
            except:
                continue
    doc.build(story)
    buffer.seek(0)
    return buffer

def advanced_chart(history, ticker):
    close  = history["Close"]
    volume = history["Volume"]
    ma20   = close.rolling(window=20).mean()
    ma50   = close.rolling(window=50).mean()

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=history.index, y=close,
        name="Price", line=dict(color="#58a6ff", width=2)
    ))
    fig.add_trace(go.Scatter(
        x=history.index, y=ma20,
        name="20 Day MA", line=dict(color="#f78166", width=1, dash="dash")
    ))
    fig.add_trace(go.Scatter(
        x=history.index, y=ma50,
        name="50 Day MA", line=dict(color="#ffa657", width=1, dash="dash")
    ))
    fig.add_trace(go.Bar(
        x=history.index, y=volume,
        name="Volume", yaxis="y2",
        marker_color="rgba(88, 166, 255, 0.2)"
    ))
    fig.update_layout(
        title         = f"{ticker} — Price & Volume",
        paper_bgcolor = "#0e1117",
        plot_bgcolor  = "#161b22",
        font_color    = "#ffffff",
        xaxis_color   = "#8b949e",
        yaxis_color   = "#8b949e",
        legend        = dict(bgcolor="#161b22", bordercolor="#30363d"),
        yaxis2        = dict(overlaying="y", side="right", showgrid=False),
        hovermode     = "x unified",
        height        = 500
    )
    return fig

def show_news_with_sentiment(articles):
    news_for_ai = []
    with st.spinner("🤖 Scoring news sentiment..."):
        scores, overall, overall_text = score_news_sentiment(articles)

    if overall >= 3:
        sentiment_color = "🟢"
        sentiment_label = "BULLISH"
    elif overall <= -3:
        sentiment_color = "🔴"
        sentiment_label = "BEARISH"
    else:
        sentiment_color = "🟡"
        sentiment_label = "NEUTRAL"

    positive_count = sum(1 for s in scores if s["sentiment"] == "POSITIVE")
    negative_count = sum(1 for s in scores if s["sentiment"] == "NEGATIVE")
    neutral_count  = sum(1 for s in scores if s["sentiment"] == "NEUTRAL")

    st.markdown(f"""
    <div style="
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 8px;
        padding: 15px;
        margin-bottom: 20px;
    ">
        <h4 style="color: #58a6ff; margin: 0 0 10px 0;">Overall News Sentiment</h4>
        <p style="margin: 5px 0;">
            🟢 Positive: <strong>{positive_count}</strong> &nbsp;&nbsp;
            🟡 Neutral: <strong>{neutral_count}</strong> &nbsp;&nbsp;
            🔴 Negative: <strong>{negative_count}</strong>
        </p>
        <p style="margin: 5px 0;">
            {sentiment_color} Score: <strong>{overall}/10 — {sentiment_label}</strong>
        </p>
        <p style="color: #8b949e; margin: 5px 0;">{overall_text}</p>
    </div>
    """, unsafe_allow_html=True)

    for i, article in enumerate(articles):
        score_data = scores[i] if i < len(scores) else {"sentiment": "NEUTRAL", "score": 0}

        if score_data["sentiment"] == "POSITIVE":
            badge_icon = "🟢"
        elif score_data["sentiment"] == "NEGATIVE":
            badge_icon = "🔴"
        else:
            badge_icon = "🟡"

        st.markdown(f"**{article.get('title')}**")
        st.caption(
            f"📰 {article.get('source', {}).get('name')}  |  "
            f"🗓️ {article.get('publishedAt', '')[:10]}  |  "
            f"{badge_icon} {score_data['sentiment']} "
            f"({score_data['score']:+d}/10)"
        )
        st.write(article.get("description", "No summary available"))
        st.markdown(f"[Read Full Article]({article.get('url')})")
        st.divider()

        news_for_ai.append({
            "title"    : article.get("title"),
            "source"   : article.get("source", {}).get("name"),
            "date"     : article.get("publishedAt", "")[:10],
            "summary"  : article.get("description", ""),
            "sentiment": score_data["sentiment"],
            "score"    : score_data["score"]
        })

    return news_for_ai

def scan_stocks(ticker_list, label):
    results  = []
    progress = st.progress(0)
    status   = st.empty()

    for i, ticker in enumerate(ticker_list):
        status.write(f"⏳ Scanning {ticker}... ({i+1}/{len(ticker_list)})")
        progress.progress((i + 1) / len(ticker_list))

        try:
            stock   = yf.Ticker(ticker)
            info    = stock.info
            history = stock.history(period="3mo")

            if len(history) < 5:
                continue

            current   = history["Close"].iloc[-1]
            start     = history["Close"].iloc[0]
            change_3m = ((current - start) / start) * 100

            month_ago = history["Close"].iloc[-21] if len(history) >= 21 else history["Close"].iloc[0]
            change_1m = ((current - month_ago) / month_ago) * 100

            ma20 = history["Close"].rolling(20).mean().iloc[-1] if len(history) >= 20 else current
            ma50 = history["Close"].rolling(50).mean().iloc[-1] if len(history) >= 50 else current

            results.append({
                "type"          : label,
                "ticker"        : ticker,
                "name"          : info.get("longName", ticker),
                "price"         : round(current, 2),
                "change_1m"     : round(change_1m, 2),
                "change_3m"     : round(change_3m, 2),
                "pe_ratio"      : info.get("trailingPE", "N/A"),
                "profit_margin" : info.get("profitMargins", 0),
                "sector"        : info.get("sector", "N/A"),
                "volume"        : int(history["Volume"].iloc[-1]),
                "above_ma20"    : bool(current > ma20),
                "above_ma50"    : bool(current > ma50),
            })
        except:
            continue

    status.empty()
    progress.empty()
    return results

# ─────────────────────────────
# SIDEBAR NAVIGATION
# ─────────────────────────────
with st.sidebar:
    st.markdown("## 📊 Stock Intelligence")
    st.markdown("---")
    page = st.radio(
        "Navigation",
        options = [
            "💰 Investment Advisor",
            "🔍 Single Stock Analysis",
            "📋 Watchlist",
            "🤖 Auto Scanner",
            "📈 ETF Analyzer",
            "🎯 Options Overview",
            "💼 Portfolio Tracker",
            "🔔 Price Alerts",
        ],
        label_visibility = "collapsed"
    )
    st.markdown("---")
    st.caption("⚠️ For research only. Not financial advice.")

    if st.button("🔒 Logout", use_container_width=True):
        st.session_state.authenticated = False
        st.rerun()

# ═══════════════════════════════════════════
# PAGE 0 — INVESTMENT ADVISOR
# ═══════════════════════════════════════════
if page == "💰 Investment Advisor":
    st.title("💰 Investment Advisor")
    st.write("Tell the agent how much you want to invest and it will search the entire market and build your personalized plan.")

    st.markdown("""
    <div style="
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 8px;
        padding: 20px;
        margin-bottom: 20px;
    ">
        <h4 style="color: #58a6ff; margin: 0 0 10px 0;">🤖 How This Works</h4>
        <p style="margin: 5px 0;">1. You tell the agent your budget and risk tolerance</p>
        <p style="margin: 5px 0;">2. Agent scrapes the internet for current market news</p>
        <p style="margin: 5px 0;">3. Agent scans stocks, penny stocks, ETFs and options</p>
        <p style="margin: 5px 0;">4. AI builds you a personalized plan with exact dollar amounts</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Step 1 — Tell Us About Your Investment")

    col1, col2 = st.columns(2)
    with col1:
        budget = st.number_input(
            "How much do you want to invest? ($)",
            min_value = 1.0,
            max_value = 10000000.0,
            value     = 1000.0,
            step      = 100.0
        )
    with col2:
        risk = st.selectbox(
            "Risk Tolerance",
            options = [
                "Conservative — Safety first, slow steady growth",
                "Moderate — Balance of growth and safety",
                "Aggressive — Maximum growth, higher risk",
                "Speculative — High risk, penny stocks and options"
            ]
        )

    goal = st.selectbox(
        "Investment Goal",
        options = [
            "Long Term Growth (1+ years)",
            "Medium Term (3-12 months)",
            "Short Term Trading (weeks)",
            "Income / Dividends",
            "Quick Gains (days to weeks)"
        ]
    )

    sectors_of_interest = st.multiselect(
        "Any sectors you prefer? (optional)",
        options = [
            "Technology", "Healthcare", "Finance",
            "Energy", "Consumer", "Real Estate",
            "Industrials", "Utilities", "Materials",
            "AI & Robotics", "Clean Energy", "Crypto Related"
        ]
    )

    st.markdown("---")
    st.subheader("Step 2 — Budget Breakdown Preview")

    if budget < 500:
        st.info(f"💡 With ${budget:.0f} the agent will focus on penny stocks (under $5) and low-cost ETFs.")
    elif budget < 2000:
        st.info(f"💡 With ${budget:.0f} the agent will mix penny stocks, regular stocks and ETFs.")
    elif budget < 10000:
        st.info(f"💡 With ${budget:.0f} the agent will recommend a diversified portfolio of stocks, ETFs and potentially options.")
    else:
        st.info(f"💡 With ${budget:,.0f} the agent will build a full investment plan across stocks, ETFs, options and sectors.")

    st.markdown("---")

    if st.button("🚀 Build My Investment Plan", use_container_width=True):

        st.subheader("📰 Phase 1 — Scraping Market Intelligence")
        with st.spinner("Searching the internet for current market conditions..."):
            market_news  = get_topic_news("stock market today best investments")
            sector_news  = get_topic_news("best stocks to buy now 2026")
            penny_news   = get_topic_news("penny stocks to watch 2026")
            etf_news     = get_topic_news("best ETF to buy now 2026")
            options_news = get_topic_news("options trading opportunities 2026")

            all_news_text = []
            for article in (market_news + sector_news + penny_news + etf_news + options_news):
                all_news_text.append({
                    "title"  : article.get("title", ""),
                    "summary": article.get("description", ""),
                    "source" : article.get("source", {}).get("name", ""),
                    "date"   : article.get("publishedAt", "")[:10]
                })

        st.success(f"✅ Scraped {len(all_news_text)} articles from across the internet")

        with st.expander("📰 View Scraped News Articles", expanded=False):
            for article in all_news_text[:15]:
                st.markdown(f"**{article['title']}**")
                st.caption(f"📰 {article['source']} | 🗓️ {article['date']}")
                st.write(article['summary'])
                st.divider()

        st.subheader("📈 Phase 2 — Scanning Stocks")
        regular_stocks = [
            "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA", "JPM", "V",    "JNJ",
            "WMT",  "PG",   "MA",    "HD",   "BAC",  "XOM",  "PFE",  "COST","DIS",  "AMD",
            "NFLX", "ADBE", "CRM",   "PYPL", "INTC", "CSCO", "ORCL", "IBM", "QCOM", "TXN",
            "SBUX", "MCD",  "NKE",   "TGT",  "LOW",  "GS",   "MS",   "BLK", "AMGN", "CVX",
        ]
        penny_stocks = [
            "SNDL", "CLOV", "BB",   "NOK",  "PLTR", "CTRM", "IDEX",
            "SHIP", "GFAI", "MULN", "SOLO", "NKLA", "WKHS", "GOEV",
            "PHUN", "BNGO", "GNUS", "ILUS", "TAOP", "AQMS", "GOVX",
        ]
        top_etfs = [
            "SPY",  "QQQ",  "DIA",  "IWM",  "VTI",  "GLD",  "TLT",  "XLF",  "XLE",  "ARKK",
            "VGT",  "XLK",  "XLV",  "XLI",  "XLY",  "SOXX", "SMH",  "HACK", "BOTZ", "ICLN",
        ]

        st.write("⏳ Scanning regular stocks...")
        stock_results = scan_stocks(regular_stocks, "STOCK")
        st.success(f"✅ Regular stocks scanned: {len(stock_results)}")

        st.write("⏳ Scanning penny stocks...")
        all_penny     = scan_stocks(penny_stocks, "PENNY STOCK")
        penny_results = [p for p in all_penny if p["price"] < 10]
        st.success(f"✅ Penny stocks scanned: {len(penny_results)}")

        st.subheader("📊 Phase 3 — Scanning ETFs")
        etf_results = scan_stocks(top_etfs, "ETF")
        st.success(f"✅ ETFs scanned: {len(etf_results)}")

        st.subheader("🎯 Phase 4 — Scanning Options")
        options_results  = []
        options_progress = st.progress(0)
        options_status   = st.empty()
        top5_stocks      = sorted(stock_results, key=lambda x: x["change_1m"], reverse=True)[:5]

        for i, stock_data in enumerate(top5_stocks):
            ticker = stock_data["ticker"]
            options_status.write(f"⏳ Checking options for {ticker}... ({i+1}/5)")
            options_progress.progress((i + 1) / 5)

            try:
                stock = yf.Ticker(ticker)
                dates = stock.options
                if not dates:
                    continue

                chain         = stock.option_chain(dates[0])
                calls         = chain.calls
                current_price = stock_data["price"]

                affordable_calls = calls[
                    (calls["strike"] >= current_price * 0.95) &
                    (calls["strike"] <= current_price * 1.10) &
                    (calls["lastPrice"] <= budget * 0.1)
                ].head(2)

                for _, row in affordable_calls.iterrows():
                    options_results.append({
                        "type"             : "CALL OPTION",
                        "ticker"           : ticker,
                        "name"             : stock_data["name"],
                        "expiry"           : dates[0],
                        "strike"           : row["strike"],
                        "cost_per_contract": round(row["lastPrice"] * 100, 2),
                        "last_price"       : row["lastPrice"],
                        "volume"           : row["volume"],
                        "iv"               : round(row["impliedVolatility"] * 100, 1),
                        "stock_1m"         : stock_data["change_1m"],
                    })
            except:
                continue

        options_status.empty()
        options_progress.empty()
        st.success(f"✅ Options scan complete: {len(options_results)} opportunities found")

        st.subheader("🤖 Phase 5 — Building Your Personalized Investment Plan")

        with st.spinner("🤖 AI is reading all the data and building your plan... (30-60 seconds)"):
            sectors_text = ", ".join(sectors_of_interest) if sectors_of_interest else "No preference"

            prompt = f"""
            You are a world-class investment advisor with 30 years of experience.
            A client wants to invest money and needs a complete personalized plan.

            === CLIENT PROFILE ===
            Budget           : ${budget:,.2f}
            Risk Tolerance   : {risk}
            Investment Goal  : {goal}
            Preferred Sectors: {sectors_text}

            === CURRENT MARKET NEWS (scraped from internet) ===
            {all_news_text[:20]}

            === REGULAR STOCKS SCAN DATA ===
            Top performers: {sorted(stock_results, key=lambda x: x["change_1m"], reverse=True)[:15]}

            === PENNY STOCKS SCAN DATA ===
            {penny_results[:15]}

            === ETF SCAN DATA ===
            {etf_results}

            === OPTIONS OPPORTUNITIES ===
            {options_results}

            Create a COMPLETE PERSONALIZED INVESTMENT PLAN structured EXACTLY as:

            ════════════════════════════════════
            📊 MARKET CONDITIONS RIGHT NOW
            ════════════════════════════════════
            Summarize what the market is doing based on scraped news
            and scan data. Is it a good time to invest?

            ════════════════════════════════════
            💰 YOUR PERSONALIZED INVESTMENT PLAN
            Budget: ${budget:,.2f}
            ════════════════════════════════════
            Break down EXACTLY how to allocate ${budget:,.2f}.
            Format each recommendation as:

            🟢 INVESTMENT #1: [TICKER] — [TYPE]
               Buy: X shares at $XX = $XXX total
               Why: [reason based on current data]
               Target: [expected outcome]

            ════════════════════════════════════
            📈 STOCK RECOMMENDATIONS
            ════════════════════════════════════
            3 specific stocks with budget allocation.

            ════════════════════════════════════
            🏦 ETF RECOMMENDATIONS
            ════════════════════════════════════
            2 specific ETFs suitable for this budget and risk level.

            ════════════════════════════════════
            💎 PENNY STOCK PICKS (if applicable)
            ════════════════════════════════════
            If budget or risk allows, list 2-3 penny stocks
            with high potential. Be very clear about the high risk.

            ════════════════════════════════════
            🎯 OPTIONS OPPORTUNITY (if applicable)
            ════════════════════════════════════
            If budget and risk tolerance allow, suggest one options
            play in plain English. If not suitable, explain why.

            ════════════════════════════════════
            ⚠️ RISK WARNINGS
            ════════════════════════════════════
            Top 3 risks specific to this investment plan.

            ════════════════════════════════════
            📅 ACTION PLAN
            ════════════════════════════════════
            Week 1: Do this...
            Month 1: Monitor this...
            Month 3: Reassess if...

            Be specific with dollar amounts. Reference actual scan
            data and news to justify recommendations.
            Note: For research purposes only, not financial advice.
            """
            investment_plan = get_ai_analysis(prompt)

        st.success("✅ Your Investment Plan Is Ready!")
        st.markdown("---")

        st.markdown(f"""
        <div style="
            background-color: #161b22;
            border: 1px solid #238636;
            border-radius: 8px;
            padding: 25px;
            margin-bottom: 20px;
        ">
            <h3 style="color: #58a6ff; margin: 0 0 10px 0;">
                🤖 Your Personalized Investment Plan
            </h3>
            <p style="color: #8b949e;">
                Budget: ${budget:,.2f} &nbsp;|&nbsp;
                Risk: {risk.split('—')[0].strip()} &nbsp;|&nbsp;
                Goal: {goal}
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(investment_plan)
        st.markdown("---")

        with st.expander("📊 View Raw Stock Scan Data"):
            for r in sorted(stock_results, key=lambda x: x["change_1m"], reverse=True):
                color = "🟢" if r["change_1m"] > 0 else "🔴"
                st.write(f"{color} **{r['ticker']}** — {r['name']} | Price: ${r['price']} | 1M: {r['change_1m']}% | 3M: {r['change_3m']}%")

        with st.expander("💎 View Penny Stocks Scanned"):
            for r in sorted(penny_results, key=lambda x: x["change_1m"], reverse=True):
                color = "🟢" if r["change_1m"] > 0 else "🔴"
                st.write(f"{color} **{r['ticker']}** — {r['name']} | Price: ${r['price']} | 1M: {r['change_1m']}% | Volume: {r['volume']:,}")

        with st.expander("📊 View ETF Scan Data"):
            for r in sorted(etf_results, key=lambda x: x["change_1m"], reverse=True):
                color = "🟢" if r["change_1m"] > 0 else "🔴"
                st.write(f"{color} **{r['ticker']}** — {r['name']} | Price: ${r['price']} | 1M: {r['change_1m']}%")

        with st.expander("🎯 View Options Data"):
            if options_results:
                for r in options_results:
                    st.write(f"🎯 **{r['ticker']} CALL** | Strike: ${r['strike']} | Cost: ${r['cost_per_contract']}/contract | Expiry: {r['expiry']} | IV: {r['iv']}%")
            else:
                st.write("No affordable options found for this budget.")

        report_content = (
            f"PERSONALIZED INVESTMENT PLAN\n"
            f"Budget         : ${budget:,.2f}\n"
            f"Risk Tolerance : {risk}\n"
            f"Investment Goal: {goal}\n"
            f"{'='*50}\n\n"
            f"{investment_plan}"
        )

        col1, col2 = st.columns(2)
        with col1:
            st.download_button(
                label     = "💾 Download TXT Plan",
                data      = report_content,
                file_name = "investment_plan.txt",
                mime      = "text/plain",
                use_container_width = True
            )
        with col2:
            pdf = make_pdf("Personalized Investment Plan", report_content)
            st.download_button(
                label     = "📄 Download PDF Plan",
                data      = pdf,
                file_name = "investment_plan.pdf",
                mime      = "application/pdf",
                use_container_width = True
            )

# ═══════════════════════════════════════════
# PAGE 1 — SINGLE STOCK ANALYSIS
# ═══════════════════════════════════════════
elif page == "🔍 Single Stock Analysis":
    st.title("🔍 Single Stock Analysis")
    st.write("Enter a company to get a full AI powered analysis.")

    col1, col2 = st.columns(2)
    with col1:
        company_name  = st.text_input("Company Name",  placeholder="e.g. Apple Inc")
    with col2:
        ticker_symbol = st.text_input("Ticker Symbol", placeholder="e.g. AAPL")

    if company_name and ticker_symbol:
        if st.button("🚀 Run Analysis", use_container_width=True):

            stock = yf.Ticker(ticker_symbol)
            info  = stock.info

            with st.expander("✅ Step 1 — Company Overview", expanded=True):
                col1, col2, col3 = st.columns(3)
                col1.metric("Company",       info.get("longName", "N/A"))
                col2.metric("Sector",        info.get("sector",   "N/A"))
                col3.metric("Current Price", f"${info.get('currentPrice', 'N/A')}")
                col4, col5, col6 = st.columns(3)
                col4.metric("52W High",  f"${info.get('fiftyTwoWeekHigh', 'N/A')}")
                col5.metric("52W Low",   f"${info.get('fiftyTwoWeekLow',  'N/A')}")
                col6.metric("P/E Ratio",  info.get("trailingPE", "N/A"))

            with st.expander("✅ Step 2 — Price Performance", expanded=True):
                with st.spinner("Fetching price data..."):
                    history       = stock.history(period="1y")
                    current_price = history["Close"].iloc[-1]
                    price_1m_ago  = history["Close"].iloc[-21]
                    price_1yr_ago = history["Close"].iloc[0]
                    change_1m     = ((current_price - price_1m_ago) / price_1m_ago) * 100
                    change_1y     = ((current_price - price_1yr_ago) / price_1yr_ago) * 100

                col1, col2, col3 = st.columns(3)
                col1.metric("Current Price",  f"${current_price:.2f}")
                col2.metric("1 Month Change", f"{change_1m:.1f}%", delta=f"{change_1m:.1f}%")
                col3.metric("1 Year Change",  f"{change_1y:.1f}%", delta=f"{change_1y:.1f}%")
                st.plotly_chart(advanced_chart(history, ticker_symbol), use_container_width=True)

            with st.expander("✅ Step 3 — Financial Health", expanded=True):
                revenue       = info.get("totalRevenue")
                profit_margin = info.get("profitMargins")
                debt_equity   = info.get("debtToEquity")
                return_equity = info.get("returnOnEquity")
                free_cashflow = info.get("freeCashflow")

                col1, col2, col3 = st.columns(3)
                col1.metric("Total Revenue",  format_billions(revenue))
                col2.metric("Profit Margin",  format_percent(profit_margin))
                col3.metric("Free Cash Flow", format_billions(free_cashflow))
                col4, col5 = st.columns(2)
                col4.metric("Debt / Equity",    debt_equity)
                col5.metric("Return on Equity", format_percent(return_equity))

            with st.expander("✅ Step 4 — Latest News + Sentiment", expanded=True):
                with st.spinner("Searching news..."):
                    articles = get_news(company_name, ticker_symbol)
                news_for_ai = show_news_with_sentiment(articles)

            with st.expander("✅ Step 5 — AI Prediction", expanded=True):
                with st.spinner("🤖 AI is analyzing everything..."):
                    prompt = f"""
                    You are a senior equity research analyst.
                    Analyze the following data about {company_name} and provide:

                    1. SENTIMENT SCORE: Rate -10 (very bearish) to +10 (very bullish)
                    2. KEY SIGNALS: Top 3 things that could move the stock
                    3. SHORT TERM OUTLOOK (1-4 weeks): UP / DOWN / SIDEWAYS with reasoning
                    4. MEDIUM TERM OUTLOOK (1-3 months): UP / DOWN / SIDEWAYS with reasoning
                    5. RISK FACTORS: What could make your prediction wrong
                    6. CONFIDENCE LEVEL: Low / Medium / High and why

                    === STOCK DATA ===
                    Current Price  : ${current_price:.2f}
                    1 Month Change : {change_1m:.1f}%
                    1 Year Change  : {change_1y:.1f}%
                    P/E Ratio      : {info.get("trailingPE")}
                    52 Week High   : {info.get("fiftyTwoWeekHigh")}
                    52 Week Low    : {info.get("fiftyTwoWeekLow")}

                    === FINANCIAL HEALTH ===
                    Total Revenue   : {format_billions(revenue)}
                    Profit Margin   : {format_percent(profit_margin)}
                    Debt/Equity     : {debt_equity}
                    Return on Equity: {format_percent(return_equity)}
                    Free Cash Flow  : {format_billions(free_cashflow)}

                    === RECENT NEWS WITH SENTIMENT ===
                    {news_for_ai}

                    Be direct and clear. For research purposes only.
                    """
                    prediction = get_ai_analysis(prompt)

                st.write(prediction)

                report_content = (
                    f"STOCK INTELLIGENCE REPORT\n"
                    f"Company : {company_name}\n"
                    f"Ticker  : {ticker_symbol}\n"
                    f"{'='*50}\n\n"
                    f"{prediction}"
                )

                col1, col2 = st.columns(2)
                with col1:
                    st.download_button(
                        label     = "💾 Download TXT",
                        data      = report_content,
                        file_name = f"{ticker_symbol}_report.txt",
                        mime      = "text/plain",
                        use_container_width = True
                    )
                with col2:
                    pdf = make_pdf(f"Stock Report — {company_name} ({ticker_symbol})", report_content)
                    st.download_button(
                        label     = "📄 Download PDF",
                        data      = pdf,
                        file_name = f"{ticker_symbol}_report.pdf",
                        mime      = "application/pdf",
                        use_container_width = True
                    )

# ═══════════════════════════════════════════
# PAGE 2 — WATCHLIST
# ═══════════════════════════════════════════
elif page == "📋 Watchlist":
    st.title("📋 Watchlist")
    st.write("Enter multiple tickers separated by commas to get a quick summary of each.")

    tickers_input = st.text_input("Enter Tickers", placeholder="e.g. AAPL, MSFT, GOOGL, TSLA, AMZN")

    if tickers_input:
        if st.button("🚀 Analyze Watchlist", use_container_width=True):
            tickers = [t.strip().upper() for t in tickers_input.split(",")]

            for ticker in tickers:
                with st.expander(f"📈 {ticker}", expanded=True):
                    with st.spinner(f"Fetching {ticker}..."):
                        try:
                            stock   = yf.Ticker(ticker)
                            info    = stock.info
                            history = stock.history(period="1mo")

                            current = history["Close"].iloc[-1]
                            prev    = history["Close"].iloc[0]
                            change  = ((current - prev) / prev) * 100

                            col1, col2, col3, col4, col5 = st.columns(5)
                            col1.metric("Company",   info.get("longName", ticker))
                            col2.metric("Price",     f"${current:.2f}")
                            col3.metric("1M Change", f"{change:.1f}%", delta=f"{change:.1f}%")
                            col4.metric("P/E Ratio", info.get("trailingPE", "N/A"))
                            col5.metric("Sector",    info.get("sector", "N/A"))

                            st.line_chart(history["Close"], use_container_width=True)

                        except Exception as e:
                            st.error(f"Could not fetch data for {ticker}: {e}")

# ═══════════════════════════════════════════
# PAGE 3 — AUTO SCANNER
# ═══════════════════════════════════════════
elif page == "🤖 Auto Scanner":
    st.title("🤖 Auto Scanner")
    st.write("The agent scans 100+ stocks, ETFs and options and tells you exactly what to invest in right now.")

    top_stocks = [
        "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA", "JPM", "V",    "JNJ",
        "WMT",  "PG",   "MA",    "HD",   "BAC",  "XOM",  "PFE",  "COST","DIS",  "AMD",
        "NFLX", "ADBE", "CRM",   "PYPL", "INTC", "CSCO", "ORCL", "IBM", "QCOM", "TXN",
        "UNH",  "CVX",  "ABT",   "TMO",  "MRK",  "LLY",  "DHR",  "MDT", "BMY",  "AMGN",
        "GS",   "MS",   "BLK",   "AXP",  "SCHW", "USB",  "PNC",  "TFC", "COF",  "BK",
        "SBUX", "MCD",  "NKE",   "TGT",  "LOW",  "CMG",  "YUM",  "DG",  "DLTR", "KR",
        "BA",   "CAT",  "GE",    "MMM",  "HON",  "UPS",  "FDX",  "LMT", "RTX",  "NOC",
        "NEE",  "DUK",  "SO",    "D",    "AEP",  "EXC",  "SRE",  "PCG", "ED",   "XEL",
        "AMT",  "PLD",  "CCI",   "EQIX", "SPG",  "O",    "DLR",  "PSA", "EQR",  "AVB",
        "T",    "VZ",   "TMUS",  "CHTR", "CMCSA","DISH", "FOXA", "WBD", "PARA", "OMC",
    ]
    top_etfs = [
        "SPY",  "QQQ",  "DIA",  "IWM",  "VTI",  "GLD",  "TLT",  "XLF",  "XLE",  "ARKK",
        "VGT",  "XLK",  "XLV",  "XLI",  "XLY",  "SOXX", "SMH",  "HACK", "BOTZ", "ICLN",
    ]

    col1, col2, col3 = st.columns(3)
    col1.info(f"📈 **{len(top_stocks)} Stocks** will be scanned")
    col2.info(f"📊 **{len(top_etfs)} ETFs** will be scanned")
    col3.info(f"🎯 **Top 5 stocks** options will be checked")
    st.warning("⏱️ This scan takes 4-6 minutes. Please be patient.")

    if st.button("🤖 Start Full Market Scan", use_container_width=True):

        st.subheader("📈 Phase 1 of 3 — Scanning Stocks")
        stock_results = scan_stocks(top_stocks, "STOCK")
        st.success(f"✅ Stocks scanned: {len(stock_results)}")

        st.subheader("📊 Phase 2 of 3 — Scanning ETFs")
        etf_results = scan_stocks(top_etfs, "ETF")
        st.success(f"✅ ETFs scanned: {len(etf_results)}")

        st.subheader("🎯 Phase 3 of 3 — Scanning Options")
        options_results  = []
        options_progress = st.progress(0)
        options_status   = st.empty()
        top5 = sorted(stock_results, key=lambda x: x["change_1m"], reverse=True)[:5]

        for i, stock_data in enumerate(top5):
            ticker = stock_data["ticker"]
            options_status.write(f"⏳ Checking options for {ticker}... ({i+1}/5)")
            options_progress.progress((i + 1) / 5)
            try:
                stock = yf.Ticker(ticker)
                dates = stock.options
                if not dates:
                    continue
                chain         = stock.option_chain(dates[0])
                calls         = chain.calls
                current_price = stock_data["price"]
                calls_near = calls[
                    (calls["strike"] >= current_price * 0.95) &
                    (calls["strike"] <= current_price * 1.10)
                ].head(3)
                for _, row in calls_near.iterrows():
                    options_results.append({
                        "type"      : "CALL OPTION",
                        "ticker"    : ticker,
                        "name"      : stock_data["name"],
                        "expiry"    : dates[0],
                        "strike"    : row["strike"],
                        "last_price": row["lastPrice"],
                        "volume"    : row["volume"],
                        "iv"        : round(row["impliedVolatility"] * 100, 1),
                        "stock_1m"  : stock_data["change_1m"],
                    })
            except:
                continue

        options_status.empty()
        options_progress.empty()
        st.success("✅ Options scan complete")

        st.subheader("🤖 AI Master Analysis")
        with st.spinner("AI is building your ranked buy list... (30-60 seconds)"):
            prompt = f"""
            You are a senior portfolio manager with 30 years experience.

            ═══════════════════════════════
            SECTION 1 — MASTER BUY LIST
            ═══════════════════════════════
            Rank TOP 5 best investments right now:
            🥇 #1 [TICKER] — [TYPE] — [ONE LINE REASON]
            🥈 #2 ...
            🥉 #3 ...
            4️⃣  #4 ...
            5️⃣  #5 ...

            ═══════════════════════════════
            SECTION 2 — BEST STOCK TO BUY
            ═══════════════════════════════
            Single best stock. Entry price, target, time horizon.

            ═══════════════════════════════
            SECTION 3 — BEST ETF TO BUY
            ═══════════════════════════════
            Single best ETF and why.

            ═══════════════════════════════
            SECTION 4 — BEST OPTIONS PLAY
            ═══════════════════════════════
            Best options opportunity in plain English.
            Strike, expiry, max risk.

            ═══════════════════════════════
            SECTION 5 — STOCKS TO AVOID
            ═══════════════════════════════
            3 stocks to avoid and why.

            ═══════════════════════════════
            SECTION 6 — MARKET MOOD
            ═══════════════════════════════
            Bullish / Neutral / Bearish?
            Strongest sector? Advice for cautious investor?

            === STOCK DATA ===
            {sorted(stock_results, key=lambda x: x["change_1m"], reverse=True)[:20]}
            === ETF DATA ===
            {etf_results}
            === OPTIONS DATA ===
            {options_results}

            For research purposes only.
            """
            ai_verdict = get_ai_analysis(prompt)

        st.success("✅ Full Market Scan Complete!")
        st.markdown("---")
        st.markdown(ai_verdict)
        st.markdown("---")

        with st.expander("📊 View All Stock Scan Data"):
            for r in sorted(stock_results, key=lambda x: x["change_1m"], reverse=True):
                color = "🟢" if r["change_1m"] > 0 else "🔴"
                st.write(f"{color} **{r['ticker']}** — {r['name']} | Price: ${r['price']} | 1M: {r['change_1m']}% | 3M: {r['change_3m']}%")

        with st.expander("📊 View ETF Scan Data"):
            for r in sorted(etf_results, key=lambda x: x["change_1m"], reverse=True):
                color = "🟢" if r["change_1m"] > 0 else "🔴"
                st.write(f"{color} **{r['ticker']}** — {r['name']} | Price: ${r['price']} | 1M: {r['change_1m']}%")

        with st.expander("📊 View Options Data"):
            for r in options_results:
                st.write(f"🎯 **{r['ticker']} {r['type']}** | Strike: ${r['strike']} | Price: ${r['last_price']} | Expiry: {r['expiry']} | IV: {r['iv']}%")

        report_content = f"FULL MARKET SCAN REPORT\n{'='*50}\n\n{ai_verdict}"
        col1, col2 = st.columns(2)
        with col1:
            st.download_button(label="💾 Download TXT", data=report_content, file_name="market_scan_report.txt", mime="text/plain", use_container_width=True)
        with col2:
            pdf = make_pdf("Full Market Scan Report", report_content)
            st.download_button(label="📄 Download PDF", data=pdf, file_name="market_scan_report.pdf", mime="application/pdf", use_container_width=True)

# ═══════════════════════════════════════════
# PAGE 4 — ETF ANALYZER
# ═══════════════════════════════════════════
elif page == "📈 ETF Analyzer":
    st.title("📈 ETF Analyzer")
    st.write("Analyze and compare the most popular ETFs or enter your own.")

    popular_etfs = {
        "SPY  — S&P 500"       : "SPY",
        "QQQ  — NASDAQ 100"    : "QQQ",
        "DIA  — Dow Jones"     : "DIA",
        "IWM  — Russell 2000"  : "IWM",
        "VTI  — Total Market"  : "VTI",
        "GLD  — Gold"          : "GLD",
        "TLT  — 20yr Bonds"    : "TLT",
        "XLF  — Financials"    : "XLF",
        "XLE  — Energy"        : "XLE",
        "ARKK — Innovation"    : "ARKK",
        "VGT  — Tech"          : "VGT",
        "XLV  — Healthcare"    : "XLV",
        "SOXX — Semiconductors": "SOXX",
        "ICLN — Clean Energy"  : "ICLN",
        "BOTZ — Robotics/AI"   : "BOTZ",
    }

    selected    = st.multiselect("Select ETFs to compare", options=list(popular_etfs.keys()), default=["SPY  — S&P 500", "QQQ  — NASDAQ 100"])
    custom      = st.text_input("Or enter custom ETF tickers (comma separated)", placeholder="e.g. VGT, SOXX")
    etf_tickers = [popular_etfs[s] for s in selected]
    if custom:
        etf_tickers += [t.strip().upper() for t in custom.split(",")]

    if etf_tickers:
        if st.button("📈 Analyze ETFs", use_container_width=True):
            etf_data   = []
            chart_data = {}

            for ticker in etf_tickers:
                with st.spinner(f"Fetching {ticker}..."):
                    try:
                        etf       = yf.Ticker(ticker)
                        info      = etf.info
                        history   = etf.history(period="1y")
                        current   = history["Close"].iloc[-1]
                        month_ago = history["Close"].iloc[-21]
                        year_ago  = history["Close"].iloc[0]
                        change_1m = ((current - month_ago) / month_ago) * 100
                        change_1y = ((current - year_ago) / year_ago) * 100
                        chart_data[ticker] = history["Close"]
                        etf_data.append({
                            "ticker"    : ticker,
                            "name"      : info.get("longName", ticker),
                            "price"     : round(current, 2),
                            "change_1m" : round(change_1m, 2),
                            "change_1y" : round(change_1y, 2),
                            "expense"   : info.get("annualReportExpenseRatio", "N/A"),
                            "category"  : info.get("category", "N/A"),
                        })
                    except Exception as e:
                        st.error(f"Could not fetch {ticker}: {e}")

            if chart_data:
                st.subheader("📊 Performance Comparison")
                fig = go.Figure()
                for ticker, prices in chart_data.items():
                    normalized = (prices / prices.iloc[0]) * 100
                    fig.add_trace(go.Scatter(x=prices.index, y=normalized, name=ticker, mode="lines"))
                fig.update_layout(title="Normalized Performance (Base 100)", paper_bgcolor="#0e1117", plot_bgcolor="#161b22", font_color="#ffffff", height=400, yaxis_title="Performance", hovermode="x unified")
                st.plotly_chart(fig, use_container_width=True)

            st.subheader("📋 ETF Metrics")
            for etf in etf_data:
                col1, col2, col3, col4, col5 = st.columns(5)
                col1.metric("ETF",       etf["ticker"])
                col2.metric("Price",     f"${etf['price']}")
                col3.metric("1M Change", f"{etf['change_1m']}%", delta=f"{etf['change_1m']}%")
                col4.metric("1Y Change", f"{etf['change_1y']}%", delta=f"{etf['change_1y']}%")
                col5.metric("Expense",   str(etf["expense"]))
                st.divider()

            with st.spinner("🤖 AI is analyzing ETFs..."):
                prompt = f"""
                Senior ETF analyst. Based on ETF data provide:
                1. BEST ETF TO BUY NOW and why
                2. WORST PERFORMER — avoid or wait?
                3. SECTOR ROTATION: Where is money flowing?
                4. RECOMMENDATION for conservative investor
                5. RECOMMENDATION for aggressive investor
                ETF DATA: {etf_data}
                For research purposes only.
                """
                ai_verdict = get_ai_analysis(prompt)

            st.subheader("🤖 AI ETF Analysis")
            st.write(ai_verdict)

# ═══════════════════════════════════════════
# PAGE 5 — OPTIONS OVERVIEW
# ═══════════════════════════════════════════
elif page == "🎯 Options Overview":
    st.title("🎯 Options Overview")
    st.write("See available options for any stock with AI plain English explanations.")

    col1, col2 = st.columns(2)
    with col1:
        ticker_symbol = st.text_input("Ticker Symbol", placeholder="e.g. AAPL")
    with col2:
        option_type = st.selectbox("Option Type", ["Calls", "Puts", "Both"])

    if ticker_symbol:
        if st.button("🎯 Fetch Options", use_container_width=True):
            with st.spinner("Fetching options data..."):
                try:
                    stock = yf.Ticker(ticker_symbol)
                    info  = stock.info
                    dates = stock.options

                    if not dates:
                        st.error("No options data available for this ticker.")
                    else:
                        st.success(f"Found options for {len(dates)} expiration dates")
                        current_price  = info.get("currentPrice", "N/A")
                        st.metric("Current Stock Price", f"${current_price}")

                        nearest_date   = dates[0]
                        chain          = stock.option_chain(nearest_date)
                        calls          = chain.calls
                        puts           = chain.puts
                        options_for_ai = []

                        if option_type in ["Calls", "Both"]:
                            st.subheader(f"📈 Call Options — Expiry: {nearest_date}")
                            st.caption("Call options profit when the stock goes UP")
                            top_calls = calls.nsmallest(10, "strike")[["strike", "lastPrice", "volume", "openInterest", "impliedVolatility"]]
                            st.dataframe(top_calls, use_container_width=True)
                            options_for_ai.append(f"CALLS: {top_calls.to_string()}")

                        if option_type in ["Puts", "Both"]:
                            st.subheader(f"📉 Put Options — Expiry: {nearest_date}")
                            st.caption("Put options profit when the stock goes DOWN")
                            top_puts = puts.nsmallest(10, "strike")[["strike", "lastPrice", "volume", "openInterest", "impliedVolatility"]]
                            st.dataframe(top_puts, use_container_width=True)
                            options_for_ai.append(f"PUTS: {top_puts.to_string()}")

                        with st.spinner("🤖 AI is analyzing options..."):
                            prompt = f"""
                            Options expert explaining to a beginner.
                            Analyze options for {ticker_symbol} (price: ${current_price}):
                            1. PLAIN ENGLISH explanation
                            2. MOST INTERESTING OPPORTUNITY
                            3. RISK WARNING
                            4. BEGINNER ADVICE: Should they trade options?
                            OPTIONS DATA: Expiration: {nearest_date} {options_for_ai}
                            Simple language. For research purposes only.
                            """
                            ai_verdict = get_ai_analysis(prompt)

                        st.subheader("🤖 AI Options Analysis")
                        st.write(ai_verdict)

                except Exception as e:
                    st.error(f"Error fetching options: {e}")

# ═══════════════════════════════════════════
# PAGE 6 — PORTFOLIO TRACKER
# ═══════════════════════════════════════════
elif page == "💼 Portfolio Tracker":
    st.title("💼 Portfolio Tracker")
    st.write("Track your holdings and see your total portfolio value and performance.")

    st.subheader("➕ Add a Holding")
    col1, col2, col3 = st.columns(3)
    with col1:
        new_ticker = st.text_input("Ticker Symbol", placeholder="e.g. AAPL", key="port_ticker")
    with col2:
        new_shares = st.number_input("Number of Shares", min_value=0.0, step=1.0, key="port_shares")
    with col3:
        new_cost = st.number_input("Average Cost Per Share ($)", min_value=0.0, step=0.01, key="port_cost")

    if st.button("➕ Add to Portfolio", use_container_width=True):
        if new_ticker and new_shares > 0 and new_cost > 0:
            st.session_state.portfolio.append({"ticker": new_ticker.upper(), "shares": new_shares, "cost": new_cost})
            st.success(f"✅ Added {new_shares} shares of {new_ticker.upper()} at ${new_cost}")
        else:
            st.error("Please fill in all three fields.")

    if st.session_state.portfolio:
        st.subheader("📊 Your Portfolio")
        total_invested = 0
        total_value    = 0
        portfolio_data = []

        for holding in st.session_state.portfolio:
            try:
                stock   = yf.Ticker(holding["ticker"])
                history = stock.history(period="1d")
                current = history["Close"].iloc[-1]

                invested       = holding["shares"] * holding["cost"]
                value          = holding["shares"] * current
                gain_loss      = value - invested
                gain_loss_pct  = ((current - holding["cost"]) / holding["cost"]) * 100

                total_invested += invested
                total_value    += value

                portfolio_data.append({
                    "ticker"       : holding["ticker"],
                    "shares"       : holding["shares"],
                    "cost"         : holding["cost"],
                    "current"      : round(current, 2),
                    "invested"     : round(invested, 2),
                    "value"        : round(value, 2),
                    "gain_loss"    : round(gain_loss, 2),
                    "gain_loss_pct": round(gain_loss_pct, 2),
                })
            except:
                st.error(f"Could not fetch price for {holding['ticker']}")

        total_gain_loss     = total_value - total_invested
        total_gain_loss_pct = ((total_value - total_invested) / total_invested * 100) if total_invested > 0 else 0

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Invested", f"${total_invested:,.2f}")
        col2.metric("Current Value",  f"${total_value:,.2f}")
        col3.metric("Total Gain/Loss", f"${total_gain_loss:,.2f}", delta=f"{total_gain_loss_pct:.1f}%")
        col4.metric("Holdings", len(portfolio_data))

        st.divider()

        for h in portfolio_data:
            color = "🟢" if h["gain_loss"] >= 0 else "🔴"
            with st.expander(f"{color} {h['ticker']} — Current: ${h['current']} | Gain/Loss: ${h['gain_loss']:+,.2f} ({h['gain_loss_pct']:+.1f}%)", expanded=False):
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("Shares",         h["shares"])
                col2.metric("Avg Cost",        f"${h['cost']}")
                col3.metric("Amount Invested", f"${h['invested']:,.2f}")
                col4.metric("Current Value",   f"${h['value']:,.2f}")

        st.divider()

        if st.button("🤖 Analyze My Portfolio", use_container_width=True):
            with st.spinner("AI is analyzing your portfolio..."):
                prompt = f"""
                Personal financial advisor. Analyze portfolio:
                1. PORTFOLIO HEALTH: Overall assessment
                2. CONCENTRATION RISK: Too focused in one sector?
                3. BEST PERFORMING HOLDING: Why it's doing well
                4. WORST PERFORMING HOLDING: Sell or hold?
                5. DIVERSIFICATION ADVICE: What sectors are missing?
                6. OVERALL RECOMMENDATION: Buy more / Hold / Reduce risk

                PORTFOLIO DATA:
                Total Invested : ${total_invested:,.2f}
                Current Value  : ${total_value:,.2f}
                Total Gain/Loss: ${total_gain_loss:,.2f} ({total_gain_loss_pct:.1f}%)
                Holdings: {portfolio_data}

                For research purposes only.
                """
                ai_verdict = get_ai_analysis(prompt)
            st.subheader("🤖 AI Portfolio Analysis")
            st.write(ai_verdict)

        st.subheader("🗑️ Remove a Holding")
        tickers_in_portfolio = [h["ticker"] for h in st.session_state.portfolio]
        to_remove = st.selectbox("Select ticker to remove", tickers_in_portfolio)
        if st.button("🗑️ Remove", use_container_width=True):
            st.session_state.portfolio = [h for h in st.session_state.portfolio if h["ticker"] != to_remove]
            st.success(f"Removed {to_remove} from portfolio.")
            st.rerun()
    else:
        st.info("Your portfolio is empty. Add your first holding above!")

# ═══════════════════════════════════════════
# PAGE 7 — PRICE ALERTS
# ═══════════════════════════════════════════
elif page == "🔔 Price Alerts":
    st.title("🔔 Price Alerts")
    st.write("Set price targets and the agent will tell you when they are hit.")

    st.subheader("➕ Add a Price Alert")
    col1, col2, col3 = st.columns(3)
    with col1:
        alert_ticker = st.text_input("Ticker Symbol", placeholder="e.g. AAPL", key="alert_ticker")
    with col2:
        alert_price  = st.number_input("Target Price ($)", min_value=0.0, step=0.01, key="alert_price")
    with col3:
        alert_type   = st.selectbox("Alert Type", ["Above", "Below"], key="alert_type")

    if st.button("➕ Add Alert", use_container_width=True):
        if alert_ticker and alert_price > 0:
            st.session_state.alerts.append({"ticker": alert_ticker.upper(), "target": alert_price, "type": alert_type, "triggered": False})
            st.success(f"✅ Alert set: {alert_ticker.upper()} {alert_type} ${alert_price}")
        else:
            st.error("Please fill in all fields.")

    if st.session_state.alerts:
        st.subheader("🔔 Your Alerts")

        if st.button("🔄 Check All Alerts Now", use_container_width=True):
            with st.spinner("Checking all alerts..."):
                for alert in st.session_state.alerts:
                    try:
                        stock   = yf.Ticker(alert["ticker"])
                        history = stock.history(period="1d")
                        current = history["Close"].iloc[-1]
                        alert["current_price"] = round(current, 2)
                        if alert["type"] == "Above" and current >= alert["target"]:
                            alert["triggered"] = True
                        elif alert["type"] == "Below" and current <= alert["target"]:
                            alert["triggered"] = True
                        else:
                            alert["triggered"] = False
                    except:
                        alert["current_price"] = "N/A"

        for i, alert in enumerate(st.session_state.alerts):
            current_display = alert.get("current_price", "Not checked yet")
            triggered       = alert.get("triggered", False)
            status_icon     = "🚨" if triggered else "⏳"
            status_text     = "TRIGGERED" if triggered else "WATCHING"
            border_color    = "#da3633" if triggered else "#238636"

            st.markdown(f"""
            <div style="
                background-color: #161b22;
                border-left: 4px solid {border_color};
                border-radius: 4px;
                padding: 15px;
                margin-bottom: 10px;
            ">
                <strong style="color: #58a6ff; font-size: 18px;">{status_icon} {alert['ticker']}</strong>
                &nbsp;&nbsp;
                <span style="color: #ffffff;">Alert: Price {alert['type']} ${alert['target']}</span>
                &nbsp;&nbsp;
                <span style="color: #8b949e;">Current: ${current_display}</span>
                &nbsp;&nbsp;
                <strong style="color: {'#da3633' if triggered else '#238636'};">{status_text}</strong>
            </div>
            """, unsafe_allow_html=True)

        st.divider()
        st.subheader("🗑️ Remove an Alert")
        alert_labels = [f"{a['ticker']} {a['type']} ${a['target']}" for a in st.session_state.alerts]
        to_remove    = st.selectbox("Select alert to remove", alert_labels)
        if st.button("🗑️ Remove Alert", use_container_width=True):
            idx = alert_labels.index(to_remove)
            st.session_state.alerts.pop(idx)
            st.success("Alert removed.")
            st.rerun()

        triggered_alerts = [a for a in st.session_state.alerts if a.get("triggered")]
        if triggered_alerts:
            st.subheader("🚨 Triggered Alerts — AI Advice")
            with st.spinner("AI analyzing triggered alerts..."):
                prompt = f"""
                These price alerts have triggered. For each:
                - What this price movement means
                - BUY / SELL / HOLD right now
                - One key risk

                Triggered Alerts: {triggered_alerts}
                For research purposes only.
                """
                ai_verdict = get_ai_analysis(prompt)
            st.write(ai_verdict)

    else:
        st.info("No alerts set yet. Add your first alert above!")
