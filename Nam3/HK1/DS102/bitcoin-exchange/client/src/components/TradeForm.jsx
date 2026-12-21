import React, { useState } from 'react';

const TradeForm = ({ price, onTrade }) => {
  const [type, setType] = useState('buy');
  const [amount, setAmount] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!amount || parseFloat(amount) <= 0) return;
    onTrade(type, amount, price);
    setAmount('');
  };

  return (
    <div style={{ width: '100%' }}>
      <div className="trade-tabs" style={{ display: 'flex', marginBottom: '20px', background: 'rgba(0,0,0,0.2)', borderRadius: '8px', padding: '4px' }}>
        <button 
          style={{ 
            flex: 1, 
            padding: '10px', 
            background: type === 'buy' ? '#10b981' : 'transparent',
            color: type === 'buy' ? 'white' : '#94a3b8',
            border: 'none',
            borderRadius: '6px',
            cursor: 'pointer',
            fontWeight: '600'
          }}
          onClick={() => setType('buy')}
        >
          Buy
        </button>
        <button 
          style={{ 
            flex: 1, 
            padding: '10px', 
            background: type === 'sell' ? '#ef4444' : 'transparent',
            color: type === 'sell' ? 'white' : '#94a3b8',
            border: 'none',
            borderRadius: '6px',
            cursor: 'pointer',
            fontWeight: '600'
          }}
          onClick={() => setType('sell')}
        >
          Sell
        </button>
      </div>

      <form onSubmit={handleSubmit}>
        <div className="input-group">
          <label htmlFor="price-input">Price (USD)</label>
          <input id="price-input" type="text" value={price.toFixed(2)} disabled style={{ opacity: 0.7 }} />
        </div>

        <div className="input-group">
          <label htmlFor="amount-input">Amount (BTC)</label>
          <input 
            id="amount-input"
            type="number" 
            step="0.0001" 
            value={amount} 
            onChange={(e) => setAmount(e.target.value)}
            placeholder="0.0000"
          />
        </div>

        <div className="input-group">
          <label htmlFor="total-input">Total (USD)</label>
          <input 
            id="total-input"
            type="text" 
            value={amount ? (parseFloat(amount) * price).toFixed(2) : '0.00'} 
            disabled 
            style={{ opacity: 0.7 }} 
          />
        </div>

        <button type="submit" className={`btn ${type === 'buy' ? 'btn-buy' : 'btn-sell'}`}>
          {type === 'buy' ? 'Buy BTC' : 'Sell BTC'}
        </button>
      </form>
    </div>
  );
};

export default TradeForm;
