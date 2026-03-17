import React, { useState, useEffect } from 'react';
import './App.css';

function App() {
  // Authentication state
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [showAuthModal, setShowAuthModal] = useState(false);
  const [authMode, setAuthMode] = useState('login');
  const [currentUser, setCurrentUser] = useState(null);

  const [authData, setAuthData] = useState({
    email: '',
    password: '',
    name: '',
    confirmPassword: ''
  });

  // Form state
  const [formData, setFormData] = useState({
    ticker: '',
    investmentAmount: '',
    timeHorizon: '',
    primaryGoal: '',
    riskTolerance: '',
    investmentExperience: '',
    age: '',
    hasEmergencyFund: 'yes'
  });

  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [apiHealthy, setApiHealthy] = useState(false);
  const [agentProgress, setAgentProgress] = useState(0);

  // Check if user is logged in
  useEffect(() => {
    const storedUser = localStorage.getItem('quantumAdvisorUser');
    if (storedUser) {
      const user = JSON.parse(storedUser);
      setCurrentUser(user);
      setIsAuthenticated(true);
    }
    checkAPIHealth();
  }, []);

  const checkAPIHealth = async () => {
    try {
      const response = await fetch('http://localhost:5000/api/health');
      const data = await response.json();
      setApiHealthy(data.ready);
      console.log('✅ API Status:', data);
    } catch (error) {
      console.warn('⚠️ API not available');
      setApiHealthy(false);
    }
  };

  // Auth handlers
  const handleAuthInputChange = (e) => {
    setAuthData({
      ...authData,
      [e.target.name]: e.target.value
    });
  };

  const handleSignup = (e) => {
    e.preventDefault();
    
    if (authData.password !== authData.confirmPassword) {
      alert('Passwords do not match!');
      return;
    }

    if (authData.password.length < 6) {
      alert('Password must be at least 6 characters!');
      return;
    }

    const existingUsers = JSON.parse(localStorage.getItem('quantumAdvisorUsers') || '[]');
    const userExists = existingUsers.find(u => u.email === authData.email);

    if (userExists) {
      alert('User already exists! Please login.');
      setAuthMode('login');
      return;
    }

    const newUser = {
      id: Date.now(),
      name: authData.name,
      email: authData.email,
      password: authData.password,
      createdAt: new Date().toISOString(),
      analysisHistory: []
    };

    existingUsers.push(newUser);
    localStorage.setItem('quantumAdvisorUsers', JSON.stringify(existingUsers));
    localStorage.setItem('quantumAdvisorUser', JSON.stringify(newUser));

    setCurrentUser(newUser);
    setIsAuthenticated(true);
    setShowAuthModal(false);

    setAuthData({
      email: '',
      password: '',
      name: '',
      confirmPassword: ''
    });

    alert(`Welcome ${newUser.name}! Your account has been created.`);
  };

  const handleLogin = (e) => {
    e.preventDefault();

    const existingUsers = JSON.parse(localStorage.getItem('quantumAdvisorUsers') || '[]');
    const user = existingUsers.find(u => 
      u.email === authData.email && u.password === authData.password
    );

    if (!user) {
      alert('Invalid email or password!');
      return;
    }

    localStorage.setItem('quantumAdvisorUser', JSON.stringify(user));
    setCurrentUser(user);
    setIsAuthenticated(true);
    setShowAuthModal(false);

    setAuthData({
      email: '',
      password: '',
      name: '',
      confirmPassword: ''
    });

    alert(`Welcome back, ${user.name}!`);
  };

  const handleLogout = () => {
    localStorage.removeItem('quantumAdvisorUser');
    setCurrentUser(null);
    setIsAuthenticated(false);
    setResults(null);
    alert('You have been logged out.');
  };

  // Form handlers
  const handleInputChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const simulateAgentProgress = () => {
    setAgentProgress(0);
    const interval = setInterval(() => {
      setAgentProgress(prev => {
        if (prev >= 9) {
          clearInterval(interval);
          return 9;
        }
        return prev + 1;
      });
    }, 800);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!isAuthenticated) {
      setShowAuthModal(true);
      setAuthMode('login');
      alert('Please login or sign up to run analysis!');
      return;
    }

    setLoading(true);
    setResults(null);
    simulateAgentProgress();

    try {
      const backendData = {
        ticker: formData.ticker.toUpperCase(),
        age: parseInt(formData.age),
        income: formData.investmentAmount * 12,
        riskAppetite: formData.riskTolerance,
        timeHorizon: formData.timeHorizon,
        portfolioValue: parseFloat(formData.investmentAmount),
        experience: formData.investmentExperience
      };

      const response = await fetch('http://localhost:5000/api/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(backendData)
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || 'Analysis failed');
      }

      const result = await response.json();
      
      // Save to user's analysis history
      const updatedUser = {
        ...currentUser,
        analysisHistory: [
          ...(currentUser.analysisHistory || []),
          {
            id: Date.now(),
            timestamp: new Date().toISOString(),
            ticker: formData.ticker.toUpperCase(),
            result: result
          }
        ]
      };

      const allUsers = JSON.parse(localStorage.getItem('quantumAdvisorUsers') || '[]');
      const userIndex = allUsers.findIndex(u => u.id === currentUser.id);
      if (userIndex !== -1) {
        allUsers[userIndex] = updatedUser;
        localStorage.setItem('quantumAdvisorUsers', JSON.stringify(allUsers));
        localStorage.setItem('quantumAdvisorUser', JSON.stringify(updatedUser));
        setCurrentUser(updatedUser);
      }

      setResults(result);
    } catch (error) {
      alert(`Error: ${error.message}\n\nMake sure backend is running: python complete_backend_server.py`);
    } finally {
      setLoading(false);
    }
  };

  const getRecommendationColor = (recClass) => {
    const colors = {
      'buy': '#00ff9f',
      'sell': '#ff4757',
      'hold': '#ffa502',
      'mf-sip': '#00d4ff'
    };
    return colors[recClass] || '#00d4ff';
  };

  const getRiskColor = (riskClass) => {
    const colors = {
      'low': '#00ff9f',
      'medium': '#ffa502',
      'high': '#ff4757'
    };
    return colors[riskClass] || '#00ff9f';
  };

  const getAgentSteps = () => {
    const steps = [
      '✓ User Profiling',
      '✓ Market Resolution',
      '✓ Data Normalization',
      '⚡ Market Analysis',
      '⏳ Fundamental Analysis',
      '⏳ News Context',
      '⏳ Risk Analysis',
      '⏳ Advice Generation',
      '⏳ Report Generation'
    ];

    return steps.map((step, idx) => {
      if (idx < agentProgress - 1) {
        return step.replace('⚡', '✓').replace('⏳', '✓');
      } else if (idx === agentProgress - 1) {
        return step.replace('✓', '⚡').replace('⏳', '⚡');
      }
      return step;
    });
  };

  return (
    <div className="app">
      {/* Background Effects */}
      <div className="bg-grid"></div>
      <div className="orb orb-1"></div>
      <div className="orb orb-2"></div>

      {/* Auth Modal */}
      {showAuthModal && (
        <div className="auth-modal-overlay" onClick={() => setShowAuthModal(false)}>
          <div className="auth-modal" onClick={(e) => e.stopPropagation()}>
            <button className="modal-close" onClick={() => setShowAuthModal(false)}>×</button>
            
            <div className="auth-header">
              <h2>{authMode === 'login' ? 'Welcome Back' : 'Create Account'}</h2>
              <p>{authMode === 'login' ? 'Login to continue your analysis' : 'Sign up to get started'}</p>
            </div>

            <div className="auth-tabs">
              <button 
                className={`auth-tab ${authMode === 'login' ? 'active' : ''}`}
                onClick={() => setAuthMode('login')}
              >
                Login
              </button>
              <button 
                className={`auth-tab ${authMode === 'signup' ? 'active' : ''}`}
                onClick={() => setAuthMode('signup')}
              >
                Sign Up
              </button>
            </div>

            {authMode === 'login' ? (
              <form onSubmit={handleLogin} className="auth-form">
                <div className="auth-form-group">
                  <label>Email</label>
                  <input
                    type="email"
                    name="email"
                    value={authData.email}
                    onChange={handleAuthInputChange}
                    placeholder="your@email.com"
                    required
                  />
                </div>

                <div className="auth-form-group">
                  <label>Password</label>
                  <input
                    type="password"
                    name="password"
                    value={authData.password}
                    onChange={handleAuthInputChange}
                    placeholder="••••••••"
                    required
                  />
                </div>

                <button type="submit" className="auth-submit">
                  Login
                </button>

                <p className="auth-switch">
                  Don't have an account? 
                  <button type="button" onClick={() => setAuthMode('signup')}>
                    Sign up
                  </button>
                </p>
              </form>
            ) : (
              <form onSubmit={handleSignup} className="auth-form">
                <div className="auth-form-group">
                  <label>Full Name</label>
                  <input
                    type="text"
                    name="name"
                    value={authData.name}
                    onChange={handleAuthInputChange}
                    placeholder="John Doe"
                    required
                  />
                </div>

                <div className="auth-form-group">
                  <label>Email</label>
                  <input
                    type="email"
                    name="email"
                    value={authData.email}
                    onChange={handleAuthInputChange}
                    placeholder="your@email.com"
                    required
                  />
                </div>

                <div className="auth-form-group">
                  <label>Password</label>
                  <input
                    type="password"
                    name="password"
                    value={authData.password}
                    onChange={handleAuthInputChange}
                    placeholder="At least 6 characters"
                    required
                    minLength="6"
                  />
                </div>

                <div className="auth-form-group">
                  <label>Confirm Password</label>
                  <input
                    type="password"
                    name="confirmPassword"
                    value={authData.confirmPassword}
                    onChange={handleAuthInputChange}
                    placeholder="Re-enter password"
                    required
                  />
                </div>

                <button type="submit" className="auth-submit">
                  Create Account
                </button>

                <p className="auth-switch">
                  Already have an account? 
                  <button type="button" onClick={() => setAuthMode('login')}>
                    Login
                  </button>
                </p>
              </form>
            )}
          </div>
        </div>
      )}

      {/* Header */}
      <header className="header">
        <div className="container">
          <div className="header-content">
            <div className="logo">
              <div className="logo-icon">Q</div>
              <span className="logo-text">QuantumAdvisor</span>
            </div>
            
            <div className="header-right">
              {apiHealthy && (
                <div className="status-badge">
                  <span className="status-dot"></span>
                  API Connected
                </div>
              )}
              
              {isAuthenticated ? (
                <div className="user-menu">
                  <div className="user-info">
                    <span className="user-icon">👤</span>
                    <span className="user-name">{currentUser?.name}</span>
                  </div>
                  <button onClick={handleLogout} className="logout-btn">
                    Logout
                  </button>
                </div>
              ) : (
                <button onClick={() => setShowAuthModal(true)} className="login-btn">
                  Login
                </button>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="main">
        {/* Hero */}
        <section className="hero">
          <div className="container">
            <h1 className="hero-title">
              Smarter Investment<br />
              <span className="gradient-text">Decisions with AI</span>
            </h1>
            <p className="hero-subtitle">
              {isAuthenticated 
                ? `Welcome ${currentUser?.name}! Get institutional-grade analysis from 9 specialized AI agents.`
                : 'Login or sign up to access AI-powered investment analysis from 9 specialized agents.'
              }
            </p>
          </div>
        </section>

        {/* Analysis Section */}
        <section className="analysis-section">
          <div className="container">
            <div className="analysis-grid">
              {/* Form Panel */}
              <div className="panel form-panel">
                <h2 className="panel-title">Investment Analysis</h2>
                <p className="panel-subtitle">
                  {isAuthenticated 
                    ? 'Fill in the details below to get started'
                    : '🔒 Login required to access analysis'
                  }
                </p>

                <form onSubmit={handleSubmit} className="analysis-form">
                  {/* Stock Symbol */}
                  <div className="form-group">
                    <label className="form-label">
                      <span className="label-icon">📊</span>
                      What stock are you considering?
                    </label>
                    <input
                      type="text"
                      name="ticker"
                      value={formData.ticker}
                      onChange={handleInputChange}
                      placeholder="e.g., AAPL, MSFT, GOOGL"
                      className="form-input"
                      required
                      disabled={!isAuthenticated}
                    />
                    <small className="form-hint">Enter the stock ticker symbol</small>
                  </div>

                  {/* Investment Amount */}
                  <div className="form-group">
                    <label className="form-label">
                      <span className="label-icon">💰</span>
                      How much do you plan to invest?
                    </label>
                    <input
                      type="number"
                      name="investmentAmount"
                      value={formData.investmentAmount}
                      onChange={handleInputChange}
                      placeholder="e.g., 10000"
                      className="form-input"
                      min="100"
                      required
                      disabled={!isAuthenticated}
                    />
                    <small className="form-hint">Enter amount in your currency</small>
                  </div>

                  {/* Time Horizon */}
                  <div className="form-group">
                    <label className="form-label">
                      <span className="label-icon">⏰</span>
                      How long do you plan to hold this investment?
                    </label>
                    <select
                      name="timeHorizon"
                      value={formData.timeHorizon}
                      onChange={handleInputChange}
                      className="form-select"
                      required
                      disabled={!isAuthenticated}
                    >
                      <option value="">Select timeframe...</option>
                      <option value="Short-term">Less than 3 years</option>
                      <option value="Medium-term">3 to 7 years</option>
                      <option value="Long-term">More than 7 years</option>
                    </select>
                    <small className="form-hint">Longer horizons can handle more risk</small>
                  </div>

                  {/* Investment Goal */}
                  <div className="form-group">
                    <label className="form-label">
                      <span className="label-icon">🎯</span>
                      What's your primary investment goal?
                    </label>
                    <select
                      name="primaryGoal"
                      value={formData.primaryGoal}
                      onChange={handleInputChange}
                      className="form-select"
                      required
                      disabled={!isAuthenticated}
                    >
                      <option value="">Select goal...</option>
                      <option value="Growth">Grow my wealth</option>
                      <option value="Income">Generate regular income</option>
                      <option value="Preservation">Preserve capital</option>
                      <option value="Speculation">High-risk, high-reward</option>
                    </select>
                    <small className="form-hint">This helps tailor recommendations</small>
                  </div>

                  {/* Risk Tolerance */}
                  <div className="form-group">
                    <label className="form-label">
                      <span className="label-icon">📉</span>
                      How would you react to a 20% drop in value?
                    </label>
                    <select
                      name="riskTolerance"
                      value={formData.riskTolerance}
                      onChange={handleInputChange}
                      className="form-select"
                      required
                      disabled={!isAuthenticated}
                    >
                      <option value="">Select response...</option>
                      <option value="Conservative">I'd sell immediately - too stressful</option>
                      <option value="Moderate">I'd hold - it's expected sometimes</option>
                      <option value="Aggressive">I'd buy more - great opportunity!</option>
                    </select>
                    <small className="form-hint">Be honest - this is crucial</small>
                  </div>

                  {/* Experience Level */}
                  <div className="form-group">
                    <label className="form-label">
                      <span className="label-icon">🎓</span>
                      What's your investment experience?
                    </label>
                    <select
                      name="investmentExperience"
                      value={formData.investmentExperience}
                      onChange={handleInputChange}
                      className="form-select"
                      required
                      disabled={!isAuthenticated}
                    >
                      <option value="">Select level...</option>
                      <option value="Beginner">Just starting - need guidance</option>
                      <option value="Experienced">5+ years investing experience</option>
                    </select>
                    <small className="form-hint">Beginners get safer recommendations</small>
                  </div>

                  {/* Age */}
                  <div className="form-group">
                    <label className="form-label">
                      <span className="label-icon">👤</span>
                      What's your age?
                    </label>
                    <input
                      type="number"
                      name="age"
                      value={formData.age}
                      onChange={handleInputChange}
                      placeholder="e.g., 35"
                      className="form-input"
                      min="18"
                      max="100"
                      required
                      disabled={!isAuthenticated}
                    />
                    <small className="form-hint">Affects risk capacity assessment</small>
                  </div>

                  {/* Emergency Fund */}
                  <div className="form-group">
                    <label className="form-label">
                      <span className="label-icon">🏦</span>
                      Do you have an emergency fund (3-6 months expenses)?
                    </label>
                    <select
                      name="hasEmergencyFund"
                      value={formData.hasEmergencyFund}
                      onChange={handleInputChange}
                      className="form-select"
                      required
                      disabled={!isAuthenticated}
                    >
                      <option value="yes">Yes, I'm covered</option>
                      <option value="no">No, not yet</option>
                    </select>
                    <small className="form-hint">Important for overall financial health</small>
                  </div>

                  <button type="submit" className="btn-primary" disabled={loading || !isAuthenticated}>
                    {loading ? (
                      <>
                        <span className="spinner"></span>
                        Analyzing...
                      </>
                    ) : !isAuthenticated ? (
                      <>
                        <span>🔒</span>
                        Login to Run Analysis
                      </>
                    ) : (
                      <>
                        <span>🚀</span>
                        Run AI Analysis
                      </>
                    )}
                  </button>
                </form>
              </div>

              {/* Results Panel */}
              <div className="panel results-panel">
                {loading && (
                  <div className="loading-state">
                    <div className="loading-spinner"></div>
                    <h3>Running 9 AI Agents...</h3>
                    <p>Analyzing market data, fundamentals, risks, and more</p>
                    <div className="agent-steps">
                      {getAgentSteps().map((step, idx) => (
                        <div 
                          key={idx} 
                          className={`step ${idx === agentProgress - 1 ? 'active' : ''}`}
                        >
                          {step}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {!loading && !results && (
                  <div className="empty-state">
                    <div className="empty-icon">📊</div>
                    <h3>{isAuthenticated ? 'Ready to Analyze' : 'Login Required'}</h3>
                    <p>
                      {isAuthenticated 
                        ? 'Fill in the form and click "Run AI Analysis" to see personalized investment insights.'
                        : 'Please login or sign up to access AI-powered investment analysis.'
                      }
                    </p>
                    {!isAuthenticated && (
                      <button onClick={() => setShowAuthModal(true)} className="cta-btn">
                        Get Started
                      </button>
                    )}
                  </div>
                )}

                {!loading && results && (
                  <div className="results-content">
                    {/* Recommendation Badge */}
                    <div 
                      className="recommendation-badge"
                      style={{ 
                        borderColor: getRecommendationColor(results.recommendationClass),
                        color: getRecommendationColor(results.recommendationClass)
                      }}
                    >
                      <div className="badge-label">Recommendation</div>
                      <div className="badge-value">{results.recommendation}</div>
                      <div className="badge-confidence">
                        Confidence: {results.confidence}
                      </div>
                    </div>

                    {/* Key Metrics */}
                    <div className="metrics-grid">
                      <div className="metric-card">
                        <div className="metric-icon">👤</div>
                        <div className="metric-label">Your Profile</div>
                        <div className="metric-value">{results.userType}</div>
                      </div>
                      
                      <div className="metric-card">
                        <div className="metric-icon">⚠️</div>
                        <div className="metric-label">Risk Level</div>
                        <div 
                          className="metric-value"
                          style={{ color: getRiskColor(results.riskClass) }}
                        >
                          {results.riskLevel}
                        </div>
                      </div>
                      
                      <div className="metric-card">
                        <div className="metric-icon">📈</div>
                        <div className="metric-label">Market Trend</div>
                        <div className="metric-value">{results.trend}</div>
                      </div>
                      
                      <div className="metric-card">
                        <div className="metric-icon">💼</div>
                        <div className="metric-label">Financial Health</div>
                        <div className="metric-value">{results.financialHealth}</div>
                      </div>
                    </div>

                    {/* Risk Analysis */}
                    <div className="result-section">
                      <h3 className="section-title">Risk Assessment</h3>
                      <div className="risk-card">
                        <div className="risk-header">
                          <div 
                            className="risk-indicator"
                            style={{ backgroundColor: getRiskColor(results.riskClass) }}
                          ></div>
                          <div>
                            <div className="risk-level">{results.riskLevel} Risk</div>
                            <div className="risk-compat">{results.compatibility}</div>
                          </div>
                        </div>
                        <div className="risk-score">
                          Risk Score: {results.riskScore}/100
                        </div>
                      </div>
                    </div>

                    {/* Key Reasoning */}
                    <div className="result-section">
                      <h3 className="section-title">Key Insights</h3>
                      <ul className="reasoning-list">
                        {results.reasoning && results.reasoning.map((reason, idx) => (
                          <li key={idx}>{reason}</li>
                        ))}
                      </ul>
                    </div>

                    {/* Expected Range */}
                    <div className="result-section">
                      <h3 className="section-title">Expected Range (12 months)</h3>
                      <div className="expected-range">
                        {results.expectedRange}
                      </div>
                      <small className="range-note">
                        This is NOT a prediction. It represents potential volatility based on historical patterns.
                      </small>
                    </div>

                    {/* Disclaimer */}
                    <div className="result-disclaimer">
                      ⚠️ This is educational analysis only. Consult a financial advisor before investing.
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="footer">
        <div className="container">
          <p>© 2026 QuantumAdvisor • 9 AI Agents • No Price Predictions • Risk-First Approach</p>
        </div>
      </footer>
    </div>
  );
}

export default App;
