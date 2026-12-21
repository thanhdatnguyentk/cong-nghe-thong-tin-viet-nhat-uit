import { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, useNavigate } from 'react-router-dom';
import io from 'socket.io-client';
import Header from './components/Header';
import Chart from './components/Chart';
import OrderBook from './components/OrderBook';
import TradeForm from './components/TradeForm';
import TradeHistory from './components/TradeHistory';
import Toast from './components/Toast';
import Login from './components/Login';
import Register from './components/Register';
import FuturesPanel from './components/FuturesPanel';
import './App.css';

const socket = io('http://localhost:3001');

const Exchange = () => {
  const [marketState, setMarketState] = useState(null);
  const [wallet, setWallet] = useState({ usd: 100000, btc: 0.5 });
  const [trades, setTrades] = useState([]);
  const [toast, setToast] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) navigate('/login');

    socket.on('market_update', (data) => {
      setMarketState(data);
    });

    return () => {
      socket.off('market_update');
    };
  }, [navigate]);

  const showToast = (message, type = 'success') => {
    setToast({ message, type });
  };

  const handleTrade = (type, amount, price) => {
    // ... (existing trade logic) ...
    // For brevity, keeping the core logic same but ensuring it uses the token
    const token = localStorage.getItem('token');
    fetch('http://localhost:3001/api/order', {
      method: 'POST',
      headers: { 
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({ type, price, amount })
    });
    
    // Optimistic UI update
    const total = amount * price;
    if (type === 'buy') {
        setWallet(prev => ({ ...prev, usd: prev.usd - total, btc: prev.btc + parseFloat(amount) }));
        showToast(`Bought ${amount} BTC`);
    } else {
        setWallet(prev => ({ ...prev, usd: prev.usd + total, btc: prev.btc - parseFloat(amount) }));
        showToast(`Sold ${amount} BTC`);
    }
    setTrades(prev => [{ type, amount, price, time: Date.now() }, ...prev]);
  };

  const handleFuturesOrder = ({ type, amount, leverage, price }) => {
    showToast(`${type.toUpperCase()} ${amount} BTC x${leverage} placed!`);
    // In real app, send to API
  };

  if (!marketState) return <div className="loading">Loading Exchange...</div>;

  return (
    <div className="app-container">
      <Header price={marketState.price} wallet={wallet} />
      
      <div className="sidebar left-sidebar">
        <OrderBook bids={marketState.orderBook.bids} asks={marketState.orderBook.asks} />
      </div>

      <div className="main-content">
        <div className="chart-container">
          <Chart history={marketState.history} />
        </div>
        <div className="trading-panel">
          <TradeForm price={marketState.price} onTrade={handleTrade} />
          <FuturesPanel price={marketState.price} onOrder={handleFuturesOrder} />
        </div>
      </div>

      <div className="sidebar right-sidebar">
        <div className="wallet">
          <h2>Your Assets</h2>
          <div className="asset-row">
            <span>USD</span>
            <span>${wallet.usd.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</span>
          </div>
          <div className="asset-row">
            <span>BTC</span>
            <span>{wallet.btc.toFixed(4)} ₿</span>
          </div>
        </div>
        <TradeHistory trades={trades} />
      </div>

      {toast && (
        <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />
      )}
    </div>
  );
};

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/exchange" element={<Exchange />} />
        <Route path="/" element={<Navigate to="/login" />} />
      </Routes>
    </Router>
  );
}

export default App;
