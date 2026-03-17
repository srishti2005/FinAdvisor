"""
QuantumAdvisor - Complete Backend Server
Integrates all 9 AI agents with real financial data APIs
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import real data fetchers
try:
    from real_data_fetchers import QuantumAdvisorDataPipeline
    REAL_DATA_AVAILABLE = True
except:
    REAL_DATA_AVAILABLE = False
    print("⚠️ Real data fetchers not available, will use mock data")

# Create Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Initialize data pipeline
if REAL_DATA_AVAILABLE:
    data_pipeline = QuantumAdvisorDataPipeline()
    print("✅ Real data pipeline initialized")
else:
    data_pipeline = None

# ============================================================================
# AGENT IMPLEMENTATIONS
# ============================================================================

class Agent1_UserProfiling:
    """Agent 1: User Profiling"""
    
    def analyze(self, user_data):
        """Profile user based on inputs"""
        age = user_data.get('age', 30)
        risk_appetite = user_data.get('riskAppetite', 'Moderate')
        experience = user_data.get('experience', 'Beginner')
        time_horizon = user_data.get('timeHorizon', 'Medium-term')
        
        # Classify user type
        user_type = 'Experienced Investor' if experience == 'Experienced' else 'Beginner Investor'
        
        # Map risk profile
        risk_profile = risk_appetite
        
        # Adjust for age
        if age < 25:
            risk_capacity = 'High'
        elif age < 45:
            risk_capacity = 'Moderate to High'
        elif age < 60:
            risk_capacity = 'Moderate'
        else:
            risk_capacity = 'Conservative'
        
        return {
            'user_type': user_type,
            'risk_profile': risk_profile,
            'risk_capacity': risk_capacity,
            'time_horizon': time_horizon,
            'age_group': 'Young' if age < 35 else 'Middle-aged' if age < 55 else 'Senior'
        }


class Agent2_MarketResolver:
    """Agent 2: Market Resolution"""
    
    def analyze(self, ticker, real_data=None):
        """Resolve market, exchange, currency"""
        
        # Try to get from real data
        if real_data and 'company_info' in real_data:
            info = real_data['company_info']
            return {
                'exchange': info.get('exchange', 'Unknown'),
                'country': info.get('country', 'Unknown'),
                'currency': info.get('currency', 'USD'),
                'sector': info.get('sector', 'Unknown'),
                'industry': info.get('industry', 'Unknown'),
                'market_maturity': 'Developed' if info.get('country') in ['United States', 'UK', 'Canada'] else 'Emerging'
            }
        
        # Fallback to ticker-based resolution
        ticker = ticker.upper()
        
        # Indian stocks
        if any(ticker.endswith(suffix) for suffix in ['.NS', '.BO']) or ticker in ['RELIANCE', 'TCS', 'INFY', 'HDFCBANK']:
            return {
                'exchange': 'NSE/BSE',
                'country': 'India',
                'currency': 'INR',
                'sector': 'Technology' if ticker in ['TCS', 'INFY'] else 'Diversified',
                'market_maturity': 'Emerging'
            }
        
        # US stocks (default)
        return {
            'exchange': 'NASDAQ/NYSE',
            'country': 'United States',
            'currency': 'USD',
            'sector': 'Technology',
            'market_maturity': 'Developed'
        }


class Agent3_DataNormalization:
    """Agent 3: Data Normalization"""
    
    def analyze(self, market_resolution, real_data=None):
        """Normalize data across markets and currencies"""
        
        currency = market_resolution.get('currency', 'USD')
        
        # Currency conversion rates (to USD)
        fx_rates = {
            'USD': 1.0,
            'INR': 0.012,
            'GBP': 1.27,
            'EUR': 1.09,
            'JPY': 0.0067
        }
        
        conversion_rate = fx_rates.get(currency, 1.0)
        
        # Get volatility from real data if available
        if real_data and 'price_history' in real_data:
            try:
                volatility = real_data['price_history']['volatility'].iloc[-1]
            except:
                volatility = 0.25  # Default 25%
        else:
            volatility = 0.25
        
        return {
            'base_currency': currency,
            'usd_conversion_rate': conversion_rate,
            'volatility_score': round(volatility, 4),
            'normalized': True
        }


class Agent4_MarketDataAnalysis:
    """Agent 4: Market Data Analysis"""
    
    def analyze(self, ticker, real_data=None):
        """Analyze price trends and technical indicators"""

        df = None

        if real_data and 'price_history' in real_data:
            df = real_data['price_history']

        # fallback if no data
        if df is None or len(df) == 0:
            print("⚠️ No real price data, using fallback")
            return {
                'trend': 'Sideways',
                'trend_strength': 'Moderate',
                'momentum': 'Neutral',
                'volatility': 'Moderate',
                'current_price': 100,
                'ma_20': 98,
                'ma_50': 95,
                'rsi': 50,
                'analysis': 'Fallback market data'
            }

        latest = df.iloc[-1]

        # Determine trend
        if latest['ma_20'] > latest['ma_50']:
            trend = 'Uptrend'
            trend_strength = 'Strong' if latest['close'] > latest['ma_20'] else 'Moderate'
        elif latest['ma_20'] < latest['ma_50']:
            trend = 'Downtrend'
            trend_strength = 'Weak'
        else:
            trend = 'Sideways'
            trend_strength = 'Neutral'

        # Momentum from RSI
        rsi = latest['rsi']

        if rsi > 70:
            momentum = 'Overbought'
        elif rsi > 50:
            momentum = 'Bullish'
        elif rsi > 30:
            momentum = 'Neutral'
        else:
            momentum = 'Oversold'

        # Volatility
        vol = latest['volatility']

        if vol < 0.20:
            volatility_level = 'Low'
        elif vol < 0.35:
            volatility_level = 'Moderate'
        else:
            volatility_level = 'High'

        return {
            'trend': trend,
            'trend_strength': trend_strength,
            'momentum': momentum,
            'volatility': volatility_level,
            'current_price': float(latest['close']),
            'ma_20': float(latest['ma_20']),
            'ma_50': float(latest['ma_50']),
            'rsi': float(rsi),
            'analysis': f"{trend} market with {momentum.lower()} momentum and {volatility_level.lower()} volatility"
        }


class Agent5_FundamentalAnalysis:
    """Agent 5: Fundamental Analysis"""
    
    def analyze(self, ticker, real_data=None):
        """Analyze financial health and fundamentals"""
        
        if real_data and 'financial_ratios' in real_data:
            ratios = real_data['financial_ratios']
            
            # Financial health score
            health_score = 0
            
            # ROE assessment
            roe = ratios.get('roe', 0)
            if roe > 20:
                health_score += 30
                roe_assessment = 'Excellent'
            elif roe > 15:
                health_score += 20
                roe_assessment = 'Good'
            else:
                health_score += 10
                roe_assessment = 'Moderate'
            
            # Debt assessment
            de_ratio = ratios.get('debt_to_equity', 0)
            if de_ratio < 0.5:
                health_score += 30
                debt_level = 'Low'
            elif de_ratio < 1.5:
                health_score += 20
                debt_level = 'Moderate'
            else:
                health_score += 10
                debt_level = 'High'
            
            # Profitability
            profit_margin = ratios.get('profit_margin', 0)
            if profit_margin > 20:
                health_score += 25
                profitability = 'Strong'
            elif profit_margin > 10:
                health_score += 15
                profitability = 'Good'
            else:
                health_score += 5
                profitability = 'Weak'
            
            # Liquidity
            current_ratio = ratios.get('current_ratio', 0)
            if current_ratio > 1.5:
                health_score += 15
                liquidity = 'Strong'
            elif current_ratio > 1.0:
                health_score += 10
                liquidity = 'Adequate'
            else:
                health_score += 0
                liquidity = 'Weak'
            
            # Overall assessment
            if health_score >= 80:
                financial_health = 'Excellent'
            elif health_score >= 60:
                financial_health = 'Good'
            elif health_score >= 40:
                financial_health = 'Fair'
            else:
                financial_health = 'Poor'
            
            return {
                'financial_health': financial_health,
                'health_score': health_score,
                'roe': roe,
                'roe_assessment': roe_assessment,
                'debt_to_equity': de_ratio,
                'debt_level': debt_level,
                'profit_margin': profit_margin,
                'profitability': profitability,
                'current_ratio': current_ratio,
                'liquidity': liquidity,
                'pe_ratio': ratios.get('pe_ratio', 0)
            }
        
        # Fallback
        return {
            'financial_health': 'Good',
            'health_score': 70,
            'roe': 22.5,
            'debt_level': 'Moderate',
            'profitability': 'Strong',
            'liquidity': 'Adequate'
        }


class Agent6_NewsContextAnalysis:
    """Agent 6: News & Sentiment Analysis"""
    
    def analyze(self, ticker, real_data=None):
        """Analyze news sentiment"""
        
        if real_data and 'sentiment_summary' in real_data:
            summary = real_data['sentiment_summary']
            
            return {
                'sentiment': summary.get('overall_sentiment', 'Neutral'),
                'sentiment_score': summary.get('average_score', 0),
                'positive_articles': summary.get('positive', 0),
                'negative_articles': summary.get('negative', 0),
                'total_articles': summary.get('total_articles', 0),
                'news_impact': 'Positive' if summary.get('average_score', 0) > 0.2 else 'Negative' if summary.get('average_score', 0) < -0.2 else 'Neutral'
            }
        
        # Fallback
        return {
            'sentiment': 'Positive',
            'sentiment_score': 0.35,
            'positive_articles': 12,
            'negative_articles': 3,
            'total_articles': 20,
            'news_impact': 'Positive'
        }


class Agent7_RiskAnalysis:
    """Agent 7: Risk Analysis (Devil's Advocate)"""
    
    def analyze(self, user_profile, market_data, fundamental_data, sentiment_data):
        """Comprehensive risk analysis"""
        
        risk_factors = []
        risk_score = 0
        
        # Volatility risk
        volatility = market_data.get('volatility', 'Moderate')
        if volatility == 'High':
            risk_score += 30
            risk_factors.append('High market volatility may lead to significant price swings')
        elif volatility == 'Moderate':
            risk_score += 15
            risk_factors.append('Moderate volatility expected in normal market conditions')
        
        # User mismatch risk
        user_risk = user_profile.get('risk_profile', 'Moderate')
        if user_risk == 'Conservative' and volatility == 'High':
            risk_score += 25
            risk_factors.append('Stock volatility exceeds your conservative risk tolerance')
        
        # Fundamental risks
        health = fundamental_data.get('financial_health', 'Good')
        if health in ['Poor', 'Fair']:
            risk_score += 20
            risk_factors.append('Financial health concerns require careful monitoring')
        
        # Debt risk
        debt_level = fundamental_data.get('debt_level', 'Moderate')
        if debt_level == 'High':
            risk_score += 15
            risk_factors.append('High debt levels could impact financial flexibility')
        
        # Sentiment risk
        sentiment = sentiment_data.get('sentiment', 'Neutral')
        if sentiment == 'Negative':
            risk_score += 20
            risk_factors.append('Negative news sentiment may indicate near-term headwinds')
        
        # Market trend risk
        trend = market_data.get('trend', 'Uptrend')
        if trend == 'Downtrend':
            risk_score += 15
            risk_factors.append('Downward price trend suggests caution')
        
        # Determine risk level
        if risk_score >= 70:
            risk_level = 'High'
            risk_class = 'high'
        elif risk_score >= 40:
            risk_level = 'Medium'
            risk_class = 'medium'
        else:
            risk_level = 'Low'
            risk_class = 'low'
        
        # User compatibility
        if user_risk == 'Conservative' and risk_level == 'High':
            compatibility = 'Not Compatible'
        elif user_risk == 'Aggressive' and risk_level == 'Low':
            compatibility = 'Conservative for your profile'
        else:
            compatibility = 'Compatible with your risk tolerance'
        
        return {
            'risk_level': risk_level,
            'risk_class': risk_class,
            'risk_score': risk_score,
            'risk_factors': risk_factors if risk_factors else ['Standard market risks apply'],
            'compatibility': compatibility
        }


class Agent8_AdviceGeneration:
    """Agent 8: Investment Advice Generation"""
    
    def analyze(self, user_profile, market_data, fundamental_data, risk_data):
        """Generate personalized investment advice"""
        
        user_type = user_profile.get('user_type', 'Beginner Investor')
        
        # Beginners always get MF/SIP recommendation
        if 'Beginner' in user_type:
            return {
                'recommendation': 'Consider Mutual Funds/SIP',
                'recommendation_class': 'mf-sip',
                'confidence': 'High',
                'reasoning': [
                    'As a beginner investor, mutual funds offer professional management',
                    'SIP (Systematic Investment Plan) helps average out market volatility',
                    'Diversification reduces risk compared to individual stocks',
                    'Professional fund managers handle research and decision-making'
                ],
                'expected_range': 'SIPs typically aim for 10-15% annual returns over long term'
            }
        
        # Experienced investors get BUY/SELL/HOLD
        # Scoring system
        buy_score = 0
        
        # Trend factor
        if market_data.get('trend') == 'Uptrend':
            buy_score += 25
        elif market_data.get('trend') == 'Downtrend':
            buy_score -= 25
        
        # Momentum factor
        momentum = market_data.get('momentum', 'Neutral')
        if momentum in ['Bullish', 'Oversold']:
            buy_score += 20
        elif momentum == 'Overbought':
            buy_score -= 20
        
        # Fundamental factor
        health_score = fundamental_data.get('health_score', 50)
        buy_score += (health_score - 50) // 2
        
        # Sentiment factor
        sentiment_score = sentiment_data.get('sentiment_score', 0)
        buy_score += sentiment_score * 15
        
        # Risk factor
        risk_level = risk_data.get('risk_level', 'Medium')
        if risk_level == 'Low':
            buy_score += 15
        elif risk_level == 'High':
            buy_score -= 15
        
        # Determine recommendation
        if buy_score >= 35:
            recommendation = 'BUY'
            rec_class = 'buy'
            confidence = 'High' if buy_score >= 50 else 'Moderate'
        elif buy_score <= -20:
            recommendation = 'SELL/AVOID'
            rec_class = 'sell'
            confidence = 'Moderate'
        else:
            recommendation = 'HOLD/WAIT'
            rec_class = 'hold'
            confidence = 'Moderate'
        
        # Generate reasoning
        reasoning = []
        if market_data.get('trend') == 'Uptrend':
            reasoning.append(f"Stock is in an {market_data.get('trend', 'uptrend').lower()} with {market_data.get('momentum', 'positive').lower()} momentum")
        
        if fundamental_data.get('financial_health') in ['Excellent', 'Good']:
            reasoning.append(f"{fundamental_data.get('financial_health')} financial health with ROE of {fundamental_data.get('roe', 0):.1f}%")
        
        if sentiment_data.get('sentiment') == 'Positive':
            reasoning.append("Positive news sentiment suggests market confidence")
        
        if risk_data.get('risk_level') == 'Low':
            reasoning.append("Risk level is compatible with your profile")
        
        # Expected range
        volatility = market_data.get('volatility', 'Moderate')
        if volatility == 'Low':
            range_text = "Expected volatility: ±15-20% over 12 months"
        elif volatility == 'Moderate':
            range_text = "Expected volatility: ±20-30% over 12 months"
        else:
            range_text = "Expected volatility: ±30-50% over 12 months"
        
        return {
            'recommendation': recommendation,
            'recommendation_class': rec_class,
            'confidence': confidence,
            'reasoning': reasoning if reasoning else ['Based on comprehensive analysis of market conditions'],
            'expected_range': range_text
        }


class Agent9_ReportGeneration:
    """Agent 9: Report Generation"""
    
    def generate(self, all_analyses):
        """Generate final report"""
        
        # Combine all analyses
        report = {
            'ticker': all_analyses.get('ticker', ''),
            'timestamp': all_analyses.get('timestamp', ''),
            
            # User profile
            'userType': all_analyses['user_profile']['user_type'],
            'riskProfile': all_analyses['user_profile']['risk_profile'],
            'timeHorizon': all_analyses['user_profile']['time_horizon'],
            
            # Market analysis
            'trend': all_analyses['market_data']['trend'],
            'momentum': all_analyses['market_data'].get('momentum', 'N/A'),
            'volatility': all_analyses['market_data']['volatility'],
            
            # Fundamental analysis
            'financialHealth': all_analyses['fundamental_data']['financial_health'],
            
            # Risk analysis
            'riskLevel': all_analyses['risk_data']['risk_level'],
            'riskClass': all_analyses['risk_data']['risk_class'],
            'riskScore': all_analyses['risk_data']['risk_score'],
            'compatibility': all_analyses['risk_data']['compatibility'],
            
            # Recommendation
            'recommendation': all_analyses['advice']['recommendation'],
            'recommendationClass': all_analyses['advice']['recommendation_class'],
            'confidence': all_analyses['advice']['confidence'],
            'reasoning': all_analyses['advice']['reasoning'],
            'expectedRange': all_analyses['advice']['expected_range'],
            
            # Summary
            'summary': f"Based on analysis of {all_analyses.get('ticker', 'the stock')}, " +
                      f"our recommendation for {all_analyses['user_profile']['user_type'].lower()}s is to " +
                      f"{all_analyses['advice']['recommendation'].lower()}."
        }
        
        return report


# ============================================================================
# ORCHESTRATOR
# ============================================================================

class QuantumAdvisorOrchestrator:
    """Main orchestrator for all 9 agents"""
    
    def __init__(self):
        self.agent1 = Agent1_UserProfiling()
        self.agent2 = Agent2_MarketResolver()
        self.agent3 = Agent3_DataNormalization()
        self.agent4 = Agent4_MarketDataAnalysis()
        self.agent5 = Agent5_FundamentalAnalysis()
        self.agent6 = Agent6_NewsContextAnalysis()
        self.agent7 = Agent7_RiskAnalysis()
        self.agent8 = Agent8_AdviceGeneration()
        self.agent9 = Agent9_ReportGeneration()
    
    def analyze(self, user_data, ticker):
        """Run complete analysis through all 9 agents"""
        
        print(f"\n{'='*70}")
        print(f"🤖 RUNNING 9-AGENT ANALYSIS FOR {ticker}")
        print(f"{'='*70}\n")
        
        # Fetch real data if available
        real_data = None
        if REAL_DATA_AVAILABLE and data_pipeline:
            try:
                print("📡 Fetching real market data...")
                real_data = data_pipeline.fetch_complete_data(ticker)
                print("✅ Real data fetched successfully\n")
            except Exception as e:
                print(f"⚠️ Could not fetch real data: {e}")
                print("📊 Continuing with analysis...\n")
        
        # Agent 1: User Profiling
        print("1️⃣ Agent 1: User Profiling...")
        user_profile = self.agent1.analyze(user_data)
        print(f"   ✅ User type: {user_profile['user_type']}\n")
        
        # Agent 2: Market Resolution
        print("2️⃣ Agent 2: Market Resolution...")
        market_resolution = self.agent2.analyze(ticker, real_data)
        print(f"   ✅ Market: {market_resolution['exchange']}, {market_resolution['country']}\n")
        
        # Agent 3: Data Normalization
        print("3️⃣ Agent 3: Data Normalization...")
        normalized_data = self.agent3.analyze(market_resolution, real_data)
        print(f"   ✅ Currency: {normalized_data['base_currency']}\n")
        
        # Agent 4: Market Data Analysis
        print("4️⃣ Agent 4: Market Data Analysis...")
        market_data = self.agent4.analyze(ticker, real_data)
        print("REAL DATA:", real_data)
        print(f"   ✅ Trend: {market_data['trend']}\n")
        
        # Agent 5: Fundamental Analysis
        print("5️⃣ Agent 5: Fundamental Analysis...")
        fundamental_data = self.agent5.analyze(ticker, real_data)
        print(f"   ✅ Financial Health: {fundamental_data['financial_health']}\n")
        
        # Agent 6: News & Sentiment
        print("6️⃣ Agent 6: News & Sentiment Analysis...")
        sentiment_data = self.agent6.analyze(ticker, real_data)
        print(f"   ✅ Sentiment: {sentiment_data['sentiment']}\n")
        
        # Agent 7: Risk Analysis
        print("7️⃣ Agent 7: Risk Analysis...")
        risk_data = self.agent7.analyze(user_profile, market_data, fundamental_data, sentiment_data)
        print(f"   ✅ Risk Level: {risk_data['risk_level']}\n")
        
        # Agent 8: Advice Generation
        print("8️⃣ Agent 8: Advice Generation...")
        advice = self.agent8.analyze(user_profile, market_data, fundamental_data, risk_data)
        print(f"   ✅ Recommendation: {advice['recommendation']}\n")
        
        # Agent 9: Report Generation
        print("9️⃣ Agent 9: Report Generation...")
        all_analyses = {
            'ticker': ticker,
            'timestamp': __import__('datetime').datetime.now().isoformat(),
            'user_profile': user_profile,
            'market_resolution': market_resolution,
            'normalized_data': normalized_data,
            'market_data': market_data,
            'fundamental_data': fundamental_data,
            'sentiment_data': sentiment_data,
            'risk_data': risk_data,
            'advice': advice
        }
        
        report = self.agent9.generate(all_analyses)
        print(f"   ✅ Final report generated\n")
        
        print(f"{'='*70}")
        print(f"✅ ANALYSIS COMPLETE")
        print(f"{'='*70}\n")
        
        return report


# Initialize orchestrator
orchestrator = QuantumAdvisorOrchestrator()


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'ready': True,
        'agents': 9,
        'real_data_available': REAL_DATA_AVAILABLE
    })


@app.route('/api/analyze', methods=['POST'])
def analyze():
    """Main analysis endpoint"""
    try:
        data = request.get_json()

        print("INPUT DATA:", data)

        ticker = data.get('ticker', '').upper()

        user_data = {
            'age': data.get('age', 30),
            'income': data.get('income', 100000),
            'riskAppetite': data.get('riskAppetite', 'Moderate'),
            'timeHorizon': data.get('timeHorizon', 'Medium-term'),
            'portfolioValue': data.get('portfolioValue', 50000),
            'experience': data.get('experience', 'Beginner')
        }

        print("TICKER:", ticker)
        print("USER:", user_data)
        
        # Validate ticker
        if not ticker:
            return jsonify({'error': 'Ticker is required'}), 400
        
        # Run analysis
        result = orchestrator.analyze(user_data, ticker)
        
        return jsonify(result)
        
    except Exception as e:
        print(f"❌ Error in analysis: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/', methods=['GET'])
def index():
    """Root endpoint"""
    return jsonify({
        'service': 'QuantumAdvisor API',
        'version': '1.0.0',
        'agents': 9,
        'status': 'running',
        'endpoints': {
            'health': '/api/health',
            'analyze': '/api/analyze (POST)'
        }
    })


# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    print("\n" + "="*70)
    print("🚀 QUANTUMADVISOR BACKEND SERVER")
    print("="*70)
    print(f"✅ 9 AI Agents loaded")
    print(f"✅ Real data pipeline: {'Enabled' if REAL_DATA_AVAILABLE else 'Disabled (using mock data)'}")
    print(f"✅ CORS enabled for React frontend")
    print(f"✅ Server running on http://localhost:5000")
    print("="*70 + "\n")
    
    app.run(debug=True, port=5000, host='0.0.0.0')