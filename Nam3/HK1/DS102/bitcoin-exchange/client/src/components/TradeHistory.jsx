import React from 'react';

const TradeHistory = ({ trades }) => {
  return (
    <div className="trade-history-container" style={{ 
      background: 'var(--card-bg)', 
      backdropFilter: 'blur(10px)',
      borderRadius: '16px',
      border: 'var(--glass-border)',
      padding: '20px',
      flex: 1,
      display: 'flex',
      flexDirection: 'column',
      overflow: 'hidden'
    }}>
      <h2>Trade History</h2>
      <div style={{ overflowY: 'auto', flex: 1 }}>
        {trades.length === 0 ? (
          <div style={{ color: 'var(--text-secondary)', textAlign: 'center', marginTop: '20px' }}>
            No trades yet
          </div>
        ) : (
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.9rem' }}>
            <thead>
              <tr style={{ color: 'var(--text-secondary)', textAlign: 'left' }}>
                <th style={{ paddingBottom: '10px' }}>Type</th>
                <th style={{ paddingBottom: '10px' }}>Price</th>
                <th style={{ paddingBottom: '10px' }}>Amount</th>
                <th style={{ paddingBottom: '10px' }}>Time</th>
              </tr>
            </thead>
            <tbody>
              {trades.slice().reverse().map((trade, index) => (
                <tr key={index} style={{ borderTop: '1px solid var(--border-color)' }}>
                  <td style={{ 
                    padding: '10px 0', 
                    color: trade.type === 'buy' ? 'var(--accent-green)' : 'var(--accent-red)',
                    fontWeight: '600',
                    textTransform: 'capitalize'
                  }}>
                    {trade.type}
                  </td>
                  <td style={{ padding: '10px 0' }}>${trade.price.toLocaleString()}</td>
                  <td style={{ padding: '10px 0' }}>{trade.amount}</td>
                  <td style={{ padding: '10px 0', color: 'var(--text-secondary)', fontSize: '0.8em' }}>
                    {new Date(trade.time).toLocaleTimeString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
};

export default TradeHistory;
