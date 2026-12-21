import React from 'react';

const Header = ({ price, wallet }) => {
  return (
    <header>
      <div className="logo">BitSim <span style={{fontSize: '0.8em', color: '#64748b'}}>PRO</span></div>
      <div className="price-ticker">
        <span style={{color: '#64748b', marginRight: '10px'}}>BTC/USD</span>
        <span style={{fontSize: '1.2rem', fontWeight: 'bold', color: '#f8fafc'}}>
          ${price.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
        </span>
      </div>
      <div className="user-menu">
        <div className="avatar" style={{
          width: '32px', height: '32px', borderRadius: '50%', 
          background: 'linear-gradient(135deg, #3b82f6, #8b5cf6)'
        }}></div>
      </div>
    </header>
  );
};

export default Header;
