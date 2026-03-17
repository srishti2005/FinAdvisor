"""
Real-World Data Fetchers for QuantumAdvisor
Complete implementation with working code examples
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import numpy as np

# ============================================================================
# 1. STOCK PRICE DATA FETCHER
# ============================================================================

class StockPriceDataFetcher:
    """Fetch real-time and historical stock prices using Yahoo Finance"""
    
    def fetch_historical_data(self, ticker, period='5y'):
        """
        Fetch historical OHLCV data
        
        Args:
            ticker (str): Stock symbol (e.g., 'AAPL', 'MSFT')
            period (str): Time period - '1d','5d','1mo','3mo','6mo','1y','2y','5y','10y'
        
        Returns:
            pandas.DataFrame: Historical price data
        """
        try:
            print(f"📊 Fetching price data for {ticker}...")
            
            # Create ticker object
            stock = yf.Ticker(ticker)
            
            # Download historical data
            df = stock.history(period=period)
            
            # Reset index and clean
            df = df.reset_index()
            df['Ticker'] = ticker
            
            # Rename columns for consistency
            df = df.rename(columns={
                'Date': 'date',
                'Open': 'open',
                'High': 'high',
                'Low': 'low',
                'Close': 'close',
                'Volume': 'volume'
            })
            
            # Select relevant columns
            df = df[['date', 'Ticker', 'open', 'high', 'low', 'close', 'volume']]
            
            print(f"✅ Fetched {len(df)} days of price data")
            return df
            
        except Exception as e:
            print(f"❌ Error fetching price data: {e}")
            return None
    
    def get_current_price(self, ticker):
        """
        Get current/latest price and market data
        
        Returns:
            dict: Current price information
        """
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            
            current_data = {
                'ticker': ticker,
                'current_price': info.get('currentPrice', info.get('regularMarketPrice', 0)),
                'open': info.get('regularMarketOpen', 0),
                'previous_close': info.get('previousClose', 0),
                'day_high': info.get('dayHigh', 0),
                'day_low': info.get('dayLow', 0),
                'volume': info.get('volume', 0),
                'market_cap': info.get('marketCap', 0),
                '52_week_high': info.get('fiftyTwoWeekHigh', 0),
                '52_week_low': info.get('fiftyTwoWeekLow', 0)
            }
            
            return current_data
            
        except Exception as e:
            print(f"❌ Error fetching current price: {e}")
            return None
    
    def calculate_technical_indicators(self, df):
        """
        Calculate technical indicators from price data
        
        Indicators:
        - Moving Averages (20, 50, 200 day)
        - Volatility
        - Daily Returns
        - RSI (Relative Strength Index)
        """
        if df is None or len(df) == 0:
            return df
        
        # Make a copy to avoid warnings
        df = df.copy()
        
        # Moving Averages
        df['ma_20'] = df['close'].rolling(window=20).mean()
        df['ma_50'] = df['close'].rolling(window=50).mean()
        df['ma_200'] = df['close'].rolling(window=200).mean()
        
        # Daily Returns
        df['daily_return'] = df['close'].pct_change()
        
        # Volatility (20-day rolling, annualized)
        df['volatility'] = df['daily_return'].rolling(window=20).std() * np.sqrt(252)
        
        # RSI (14-day)
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # Price change from previous close
        df['price_change'] = df['close'] - df['close'].shift(1)
        df['price_change_pct'] = (df['close'] / df['close'].shift(1) - 1) * 100
        
        return df


# ============================================================================
# 2. FINANCIAL STATEMENTS DATA FETCHER
# ============================================================================

class FinancialStatementsDataFetcher:
    """Fetch company financial statements and calculate ratios"""
    
    def get_financial_ratios(self, ticker):
        """
        Calculate comprehensive financial ratios
        
        Returns:
            dict: Financial metrics and ratios
        """
        try:
            print(f"💼 Fetching financial data for {ticker}...")
            
            stock = yf.Ticker(ticker)
            
            # Get financial statements
            balance_sheet = stock.quarterly_balance_sheet
            income_stmt = stock.quarterly_income_stmt
            cash_flow = stock.quarterly_cashflow
            info = stock.info
            
            ratios = {}
            
            # Check if we have data
            if len(balance_sheet.columns) > 0 and len(income_stmt.columns) > 0:
                # Get latest quarter
                latest_bs = balance_sheet.iloc[:, 0]
                latest_income = income_stmt.iloc[:, 0]
                
                # Extract key values
                total_assets = latest_bs.get('Total Assets', 0)
                total_liabilities = latest_bs.get('Total Liabilities Net Minority Interest', 0)
                current_assets = latest_bs.get('Current Assets', 0)
                current_liabilities = latest_bs.get('Current Liabilities', 0)
                
                total_revenue = latest_income.get('Total Revenue', 0)
                net_income = latest_income.get('Net Income', 0)
                operating_income = latest_income.get('Operating Income', 0)
                
                equity = total_assets - total_liabilities
                
                # Calculate ratios
                ratios = {
                    'ticker': ticker,
                    'revenue': int(total_revenue) if total_revenue else 0,
                    'net_income': int(net_income) if net_income else 0,
                    'operating_income': int(operating_income) if operating_income else 0,
                    'total_assets': int(total_assets) if total_assets else 0,
                    'total_liabilities': int(total_liabilities) if total_liabilities else 0,
                    'equity': int(equity) if equity else 0,
                    
                    # Profitability Ratios
                    'roe': round((net_income / equity * 100), 2) if equity > 0 else 0,
                    'roa': round((net_income / total_assets * 100), 2) if total_assets > 0 else 0,
                    'profit_margin': round((net_income / total_revenue * 100), 2) if total_revenue > 0 else 0,
                    'operating_margin': round((operating_income / total_revenue * 100), 2) if total_revenue > 0 else 0,
                    
                    # Liquidity Ratios
                    'current_ratio': round(current_assets / current_liabilities, 2) if current_liabilities > 0 else 0,
                    'quick_ratio': info.get('quickRatio', 0),
                    
                    # Leverage Ratios
                    'debt_to_equity': round(total_liabilities / equity, 2) if equity > 0 else 0,
                    'debt_to_assets': round(total_liabilities / total_assets, 2) if total_assets > 0 else 0,
                    
                    # Market Ratios
                    'pe_ratio': info.get('trailingPE', 0),
                    'forward_pe': info.get('forwardPE', 0),
                    'price_to_book': info.get('priceToBook', 0),
                    'eps': info.get('trailingEps', 0),
                    'dividend_yield': info.get('dividendYield', 0) * 100 if info.get('dividendYield') else 0
                }
                
                print(f"✅ Financial ratios calculated")
                return ratios
            
            return None
            
        except Exception as e:
            print(f"❌ Error fetching financial data: {e}")
            return None
    
    def get_company_info(self, ticker):
        """
        Get company profile and description
        
        Returns:
            dict: Company information
        """
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            
            company_info = {
                'ticker': ticker,
                'name': info.get('longName', ''),
                'sector': info.get('sector', ''),
                'industry': info.get('industry', ''),
                'country': info.get('country', ''),
                'city': info.get('city', ''),
                'employees': info.get('fullTimeEmployees', 0),
                'website': info.get('website', ''),
                'description': info.get('longBusinessSummary', ''),
                'exchange': info.get('exchange', ''),
                'currency': info.get('currency', 'USD')
            }
            
            return company_info
            
        except Exception as e:
            print(f"❌ Error fetching company info: {e}")
            return None


# ============================================================================
# 3. NEWS & SENTIMENT DATA FETCHER
# ============================================================================

class NewsDataFetcher:
    """Fetch news and analyze sentiment"""
    
    def __init__(self):
        """Initialize without API key - uses yfinance news"""
        pass
    
    def fetch_company_news(self, ticker, max_articles=50):
        """
        Fetch recent news using yfinance
        
        Args:
            ticker (str): Stock symbol
            max_articles (int): Maximum number of articles
        
        Returns:
            pandas.DataFrame: News articles
        """
        try:
            print(f"📰 Fetching news for {ticker}...")
            
            stock = yf.Ticker(ticker)
            news = stock.news
            
            if not news:
                print("⚠️ No news found")
                return None
            
            # Process news articles
            news_list = []
            for article in news[:max_articles]:
                news_list.append({
                    'ticker': ticker,
                    'date': datetime.fromtimestamp(article.get('providerPublishTime', 0)).strftime('%Y-%m-%d'),
                    'title': article.get('title', ''),
                    'publisher': article.get('publisher', ''),
                    'link': article.get('link', ''),
                    'type': article.get('type', '')
                })
            
            df = pd.DataFrame(news_list)
            print(f"✅ Fetched {len(df)} news articles")
            return df
            
        except Exception as e:
            print(f"❌ Error fetching news: {e}")
            return None
    
    def analyze_sentiment(self, text):
        """
        Simple rule-based sentiment analysis
        
        Returns:
            tuple: (sentiment_score, sentiment_label)
        """
        if not text:
            return 0, 'Neutral'
        
        text_lower = text.lower()
        
        # Positive keywords
        positive_words = ['surge', 'gain', 'rise', 'jump', 'soar', 'record', 'high', 
                         'profit', 'growth', 'beat', 'upgrade', 'strong', 'bullish',
                         'positive', 'success', 'wins', 'exceeds', 'outperform']
        
        # Negative keywords
        negative_words = ['fall', 'drop', 'plunge', 'decline', 'loss', 'weak', 'concern',
                         'warning', 'downgrade', 'bearish', 'negative', 'miss', 'fails',
                         'slump', 'crash', 'struggle', 'challenge', 'risk']
        
        # Count occurrences
        positive_count = sum(word in text_lower for word in positive_words)
        negative_count = sum(word in text_lower for word in negative_words)
        
        # Calculate score
        total = positive_count + negative_count
        if total == 0:
            return 0, 'Neutral'
        
        score = (positive_count - negative_count) / (total + 1)
        
        # Determine sentiment
        if score > 0.2:
            sentiment = 'Positive'
        elif score < -0.2:
            sentiment = 'Negative'
        else:
            sentiment = 'Neutral'
        
        return round(score, 2), sentiment
    
    def add_sentiment_analysis(self, news_df):
        """Add sentiment scores to news DataFrame"""
        if news_df is None or len(news_df) == 0:
            return news_df
        
        sentiments = []
        scores = []
        
        for idx, row in news_df.iterrows():
            score, sentiment = self.analyze_sentiment(row['title'])
            scores.append(score)
            sentiments.append(sentiment)
        
        news_df['sentiment_score'] = scores
        news_df['sentiment'] = sentiments
        
        return news_df
    
    def get_sentiment_summary(self, news_df):
        """Get overall sentiment summary"""
        if news_df is None or len(news_df) == 0:
            return None
        
        sentiment_counts = news_df['sentiment'].value_counts().to_dict()
        avg_score = news_df['sentiment_score'].mean()
        
        return {
            'total_articles': len(news_df),
            'positive': sentiment_counts.get('Positive', 0),
            'neutral': sentiment_counts.get('Neutral', 0),
            'negative': sentiment_counts.get('Negative', 0),
            'average_score': round(avg_score, 2),
            'overall_sentiment': 'Positive' if avg_score > 0.1 else 'Negative' if avg_score < -0.1 else 'Neutral'
        }


# ============================================================================
# 4. MARKET DATA FETCHER
# ============================================================================

class MarketDataFetcher:
    """Fetch market indices and economic indicators"""
    
    def get_market_indices(self):
        """Get current values of major market indices"""
        try:
            print("🌍 Fetching market indices...")
            
            indices = {
                'S&P 500': '^GSPC',
                'NASDAQ': '^IXIC',
                'Dow Jones': '^DJI',
                'Russell 2000': '^RUT',
                'VIX (Volatility)': '^VIX'
            }
            
            data = {}
            for name, symbol in indices.items():
                try:
                    index = yf.Ticker(symbol)
                    hist = index.history(period='5d')
                    
                    if len(hist) >= 2:
                        current = hist['Close'].iloc[-1]
                        previous = hist['Close'].iloc[-2]
                        change = current - previous
                        change_pct = (change / previous) * 100
                        
                        data[name] = {
                            'symbol': symbol,
                            'value': round(current, 2),
                            'change': round(change, 2),
                            'change_percent': round(change_pct, 2)
                        }
                except:
                    continue
            
            print(f"✅ Fetched {len(data)} market indices")
            return data
            
        except Exception as e:
            print(f"❌ Error fetching market indices: {e}")
            return {}
    
    def get_sector_performance(self):
        """Get sector ETF performance (1 month)"""
        try:
            print("📊 Fetching sector performance...")
            
            sectors = {
                'Technology': 'XLK',
                'Healthcare': 'XLV',
                'Financials': 'XLF',
                'Energy': 'XLE',
                'Consumer Discretionary': 'XLY',
                'Industrials': 'XLI',
                'Materials': 'XLB',
                'Real Estate': 'XLRE',
                'Utilities': 'XLU',
                'Consumer Staples': 'XLP',
                'Communication': 'XLC'
            }
            
            data = {}
            for sector, etf in sectors.items():
                try:
                    stock = yf.Ticker(etf)
                    hist = stock.history(period='1mo')
                    
                    if len(hist) >= 2:
                        month_return = ((hist['Close'].iloc[-1] / hist['Close'].iloc[0]) - 1) * 100
                        data[sector] = {
                            'etf': etf,
                            'month_return': round(month_return, 2)
                        }
                except:
                    continue
            
            print(f"✅ Fetched {len(data)} sector performances")
            return data
            
        except Exception as e:
            print(f"❌ Error fetching sector performance: {e}")
            return {}


# ============================================================================
# 5. COMPLETE DATA PIPELINE
# ============================================================================

class QuantumAdvisorDataPipeline:
    """Integrated data pipeline for complete stock analysis"""
    
    def __init__(self):
        self.price_fetcher = StockPriceDataFetcher()
        self.financial_fetcher = FinancialStatementsDataFetcher()
        self.news_fetcher = NewsDataFetcher()
        self.market_fetcher = MarketDataFetcher()
    
    def fetch_complete_data(self, ticker, company_name=None):
        """
        Fetch all data sources for a complete analysis
        
        Args:
            ticker (str): Stock symbol
            company_name (str): Company name (optional)
        
        Returns:
            dict: Complete dataset
        """
        print("="*70)
        print(f"🔄 FETCHING COMPLETE DATA FOR {ticker}")
        print("="*70)
        
        data = {
            'ticker': ticker,
            'timestamp': datetime.now().isoformat(),
            'data_sources': []
        }
        
        # 1. Price Data
        print("\n1️⃣ PRICE DATA")
        price_hist = self.price_fetcher.fetch_historical_data(ticker, period='5y')
        current_price = self.price_fetcher.get_current_price(ticker)
        
        if price_hist is not None:
            price_hist = self.price_fetcher.calculate_technical_indicators(price_hist)
            data['price_history'] = price_hist
            data['current_price'] = current_price
            data['data_sources'].append('price_data')
        
        # 2. Financial Data
        print("\n2️⃣ FINANCIAL DATA")
        ratios = self.financial_fetcher.get_financial_ratios(ticker)
        company_info = self.financial_fetcher.get_company_info(ticker)
        
        if ratios:
            data['financial_ratios'] = ratios
            data['data_sources'].append('financial_data')
        
        if company_info:
            data['company_info'] = company_info
            data['data_sources'].append('company_info')
        
        # 3. News & Sentiment
        print("\n3️⃣ NEWS & SENTIMENT")
        news = self.news_fetcher.fetch_company_news(ticker)
        
        if news is not None:
            news = self.news_fetcher.add_sentiment_analysis(news)
            sentiment_summary = self.news_fetcher.get_sentiment_summary(news)
            
            data['news'] = news
            data['sentiment_summary'] = sentiment_summary
            data['data_sources'].append('news_sentiment')
        
        # 4. Market Context
        print("\n4️⃣ MARKET CONTEXT")
        indices = self.market_fetcher.get_market_indices()
        sectors = self.market_fetcher.get_sector_performance()
        
        if indices:
            data['market_indices'] = indices
            data['data_sources'].append('market_indices')
        
        if sectors:
            data['sector_performance'] = sectors
            data['data_sources'].append('sector_performance')
        
        print("\n" + "="*70)
        print(f"✅ DATA FETCH COMPLETE - {len(data['data_sources'])} sources loaded")
        print("="*70)
        
        return data
    
    def print_summary(self, data):
        """Print a formatted summary of fetched data"""
        print("\n" + "="*70)
        print("📊 DATA SUMMARY")
        print("="*70)
        
        # Company Info
        if 'company_info' in data:
            info = data['company_info']
            print(f"\n🏢 COMPANY: {info['name']}")
            print(f"   Sector: {info['sector']}")
            print(f"   Industry: {info['industry']}")
            print(f"   Country: {info['country']}")
        
        # Current Price
        if 'current_price' in data:
            cp = data['current_price']
            print(f"\n💰 CURRENT PRICE: ${cp['current_price']:.2f}")
            print(f"   Day Range: ${cp['day_low']:.2f} - ${cp['day_high']:.2f}")
            print(f"   Volume: {cp['volume']:,}")
            print(f"   Market Cap: ${cp['market_cap']:,}")
        
        # Financial Ratios
        if 'financial_ratios' in data:
            fr = data['financial_ratios']
            print(f"\n📈 FINANCIAL HEALTH:")
            print(f"   Revenue: ${fr['revenue']:,}")
            print(f"   Net Income: ${fr['net_income']:,}")
            print(f"   ROE: {fr['roe']:.2f}%")
            print(f"   Debt/Equity: {fr['debt_to_equity']:.2f}")
            print(f"   P/E Ratio: {fr['pe_ratio']:.2f}")
            print(f"   Profit Margin: {fr['profit_margin']:.2f}%")
        
        # Technical Indicators
        if 'price_history' in data:
            latest = data['price_history'].iloc[-1]
            print(f"\n📊 TECHNICAL INDICATORS:")
            print(f"   MA(20): ${latest['ma_20']:.2f}")
            print(f"   MA(50): ${latest['ma_50']:.2f}")
            print(f"   Volatility: {latest['volatility']*100:.2f}%")
            print(f"   RSI: {latest['rsi']:.2f}")
        
        # News Sentiment
        if 'sentiment_summary' in data:
            ss = data['sentiment_summary']
            print(f"\n📰 NEWS SENTIMENT:")
            print(f"   Total Articles: {ss['total_articles']}")
            print(f"   Positive: {ss['positive']}")
            print(f"   Neutral: {ss['neutral']}")
            print(f"   Negative: {ss['negative']}")
            print(f"   Overall: {ss['overall_sentiment']} ({ss['average_score']:+.2f})")
        
        # Market Context
        if 'market_indices' in data:
            print(f"\n🌍 MARKET INDICES:")
            for name, idx in data['market_indices'].items():
                print(f"   {name}: {idx['value']:,.2f} ({idx['change_percent']:+.2f}%)")


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    # Create pipeline
    pipeline = QuantumAdvisorDataPipeline()
    
    # Fetch complete data for Apple
    ticker = 'AAPL'
    data = pipeline.fetch_complete_data(ticker)
    
    # Print summary
    pipeline.print_summary(data)
    
    # Save to CSV (optional)
    if 'price_history' in data:
        data['price_history'].to_csv(f'{ticker}_price_history.csv', index=False)
        print(f"\n💾 Price history saved to {ticker}_price_history.csv")
    
    if 'news' in data:
        data['news'].to_csv(f'{ticker}_news.csv', index=False)
        print(f"💾 News data saved to {ticker}_news.csv")