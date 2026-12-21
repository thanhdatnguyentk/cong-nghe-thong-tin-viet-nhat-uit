import React from 'react';

const OrderBook = ({ bids, asks }) => {
  return (
    <div className="order-book-container">
      <h2>Order Book</h2>
      
      <div className="order-list asks">
        <div className="order-header">
          <span>Price</span>
          <span>Amount</span>
          <span>Total</span>
        </div>
        {asks.slice(0, 10).reverse().map((ask, i) => (
          <div key={i} className="order-row">
            <span className="price-down">{ask.price.toFixed(2)}</span>
            <span>{ask.amount.toFixed(4)}</span>
            <span>{(ask.price * ask.amount).toFixed(2)}</span>
          </div>
        ))}
      </div>

      <div className="spread" style={{ margin: '10px 0', textAlign: 'center', color: '#94a3b8', fontSize: '0.9rem' }}>
        Spread: {(asks[0]?.price - bids[0]?.price).toFixed(2)}
      </div>

      <div className="order-list bids">
        {bids.slice(0, 10).map((bid, i) => (
          <div key={i} className="order-row">
            <span className="price-up">{bid.price.toFixed(2)}</span>
            <span>{bid.amount.toFixed(4)}</span>
            <span>{(bid.price * bid.amount).toFixed(2)}</span>
          </div>
        ))}
      </div>
    </div>
  );
};

export default OrderBook;
