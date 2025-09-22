from agents import function_tool
from pydantic import BaseModel
import yfinance as yf
import asyncio
import requests
from decouple import config
from textblob import TextBlob

news_api_key = config("NEWS_API_KEY")


class SentimentResult(BaseModel):
    sentiment: str  # "Positive 📈", "Negative 📉", "Neutral ⚖️"

class NewsArticle(BaseModel):
    title: str
    url: str

class HistoricalDay(BaseModel):
    Open: float
    High: float
    Low: float
    Close: float
    Volume: int

class HistoricalData(BaseModel):
    data: dict[str, HistoricalDay]

class PriceResult(BaseModel):
    price: float

@function_tool
async def fetch_stock_sentiment(text: str) -> SentimentResult:
    """
    Analyze the sentiment of a given stock-related text. Analyze all headlines in one go.

    Args:
        text (str): The text or headline to analyze.

    Returns:
        str: "Positive", "Neutral", or "Negative" based on sentiment polarity.
    """
    def analyze():
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity
        if polarity > 0.05:
            return "Positive 📈"
        elif polarity < -0.05:
            return "Negative 📉"
        else:
            return "Neutral ⚖️"

    return await asyncio.to_thread(analyze)

@function_tool
async def fetch_stock_news(topic: str = "stock market", page_size: int = 5) -> NewsArticle:
    """
    Fetch the latest news headlines for a specific stock or general stock market topic.

    Args:
        topic (str): The stock symbol or topic (e.g., "AAPL", "TSLA", or "stock market").
        page_size (int): Number of articles to return (default 5).

    Returns:
        str: Formatted string with numbered headlines and URLs.
    """
    def get_news():
        query = topic.replace(" ", "%20")  # URL encode
        url = (
            f"https://newsapi.org/v2/everything?"
            f"q={query}&sortBy=publishedAt&pageSize={page_size}&apiKey={news_api_key}"
        )
        response = requests.get(url)
        data = response.json()
        if data.get("status") != "ok":
            raise ValueError(f"Failed to fetch news: {data.get('message')}")
        
        articles = data.get("articles", [])
        if not articles:
            return f"No recent news found for '{topic}'."
        
        formatted = ""
        for i, article in enumerate(articles, start=1):
            formatted += f"{i}. {article['title']} - {article['url']}\n"
        return formatted.strip()

    return await asyncio.to_thread(get_news)


@function_tool
async def fetch_historical_stock_data(ticker: str, start_date: str, end_date: str) -> HistoricalData:
    """
    Fetch historical stock data for a given ticker symbol within a date range.

    Args:
        ticker (str): The stock ticker symbol (e.g., "AAPL").
        start_date (str): The start date in YYYY-MM-DD format.
        end_date (str): The end date in YYYY-MM-DD format.

    Returns:5
        dict: A dictionary where keys are dates (YYYY-MM-DD) and values are dicts with Open, High, Low, Close, and Volume.
    """
    def get_historical_data():
        stock = yf.Ticker(ticker)
        data = stock.history(start=start_date, end=end_date)
        if not data.empty:
            return {
                str(idx.date()): {
                    "Open": float(row["Open"]),
                    "High": float(row["High"]),
                    "Low": float(row["Low"]),
                    "Close": float(row["Close"]),
                    "Volume": int(row["Volume"])
                }
                for idx, row in data.iterrows()
            }
        else:
            raise ValueError(f"No historical data found for {ticker} from {start_date} to {end_date}")

    return await asyncio.to_thread(get_historical_data)


@function_tool
async def fetch_stock_price(ticker: str) -> PriceResult:
    """
    Fetch the current stock price for a given ticker symbol using yfinance.
    
    Args:
        ticker (str): The stock ticker symbol (e.g., "AAPL" for Apple Inc.).
        
    Returns:
        float: The current stock price.
    """
    def get_price():
        stock = yf.Ticker(ticker)
        data = stock.history(period="1d")
        if not data.empty:
            return data['Close'].iloc[-1]
        else:
            raise ValueError(f"No data found for ticker symbol: {ticker}")

    return await asyncio.to_thread(get_price)
