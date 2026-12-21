import React, { useState } from 'react';

const FuturesPanel = ({ price, onOrder }) => {
  const [leverage, setLeverage] = useState(1);
  const [amount, setAmount] = useState(0.1);

  const handleOrder = (type) => {
    onOrder({ type, amount, leverage, price });
  };

  return (
    <div className="futures-panel" style={{ 
      background: 'var(--card-bg)', 
      backdropFilter: 'blur(10px)',
      borderRadius: '16px',
      border: 'var(--glass-border)',
      padding: '20px',
      marginTop: '20px'
    }}>
      <h3>Futures Trading</h3>
      
      <div style={{ marginBottom: '15px' }}>
        <label style={{ display: 'block', marginBottom: '5px', color: 'var(--text-secondary)' }}>Leverage: {leverage}x</label>
        <input 
          type="range" 
          min="1" 
          max="50" 
          value={leverage} 
          onChange={(e) => setLeverage(parseInt(e.target.value))}
          style={{ width: '100%' }}
        />
      </div>

      <div style={{ marginBottom: '15px' }}>
        <label style={{ display: 'block', marginBottom: '5px', color: 'var(--text-secondary)' }}>Amount (BTC)</label>
        <input 
          type="number" 
          value={amount} 
          onChange={(e) => setAmount(e.target.value)}
          style={{ 
            width: '100%', 
            padding: '10px', 
            borderRadius: '8px', 
            border: '1px solid var(--border-color)',
            background: 'rgba(255,255,255,0.05)',
            color: 'white'
          }}
        />
      </div>

      <div style={{ display: 'flex', gap: '10px' }}>
        <button 
          onClick={() => handleOrder('long')}
          style={{ 
            flex: 1, 
            padding: '12px', 
            background: 'var(--accent-green)', 
            border: 'none', 
            borderRadius: '8px', 
            color: 'white', 
            fontWeight: 'bold',
            cursor: 'pointer'
          }}
        >
          Long
        </button>
        <button 
          onClick={() => handleOrder('short')}
          style={{ 
            flex: 1, 
            padding: '12px', 
            background: 'var(--accent-red)', 
            border: 'none', 
            borderRadius: '8px', 
            color: 'white', 
            fontWeight: 'bold',
            cursor: 'pointer'
          }}
        >
          Short
        </button>
      </div>
    </div>
  );
};

export default FuturesPanel;
