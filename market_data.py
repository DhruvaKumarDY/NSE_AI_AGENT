import yfinance as yf


def get_stock_data(symbol):
    """
    Get latest market data for an NSE stock.
    """

    try:
        ticker = yf.Ticker(symbol)

        data = ticker.history(period="5d")

        if data.empty:
            return None

        latest = data.iloc[-1]

        previous_close = None

        if len(data) >= 2:
            previous_close = float(data.iloc[-2]["Close"])

        current_price = float(latest["Close"])

        change = None
        change_percent = None

        if previous_close:
            change = current_price - previous_close
            change_percent = (change / previous_close) * 100

        return {
            "symbol": symbol,
            "price": current_price,
            "open": float(latest["Open"]),
            "high": float(latest["High"]),
            "low": float(latest["Low"]),
            "volume": int(latest["Volume"]),
            "previous_close": previous_close,
            "change": change,
            "change_percent": change_percent,
        }

    except Exception as e:
        print(f"Stock data error: {e}")
        return None


def get_stock_history(symbol, period="1mo"):
    """
    Get historical stock price data.

    Supported periods:
    1mo
    3mo
    6mo
    1y
    5y
    """

    try:

        ticker = yf.Ticker(symbol)

        data = ticker.history(period=period)

        if data.empty:
            return None

        return data

    except Exception as e:

        print(f"Historical data error: {e}")

        return None