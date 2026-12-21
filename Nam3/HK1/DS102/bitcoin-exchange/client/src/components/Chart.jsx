import React, { useMemo } from 'react';

const Chart = ({ history }) => {
  const { path, areaPath, min, max } = useMemo(() => {
    if (!history || history.length < 2) return { path: '', areaPath: '', min: 0, max: 0 };

    const prices = history.map(h => h.price);
    const minPrice = Math.min(...prices);
    const maxPrice = Math.max(...prices);
    const range = maxPrice - minPrice || 1;

    const width = 800; // SVG internal width
    const height = 400; // SVG internal height

    const points = history.map((h, i) => {
      const x = (i / (history.length - 1)) * width;
      const y = height - ((h.price - minPrice) / range) * height;
      return `${x},${y}`;
    }).join(' ');

    return {
      path: `M ${points}`,
      areaPath: `M ${points} L ${width},${height} L 0,${height} Z`,
      min: minPrice,
      max: maxPrice
    };
  }, [history]);

  if (!history || history.length === 0) return <div>Waiting for data...</div>;

  return (
    <div style={{ width: '100%', height: '100%', display: 'flex', flexDirection: 'column' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '10px' }}>
        <h2>Price History</h2>
        <div style={{ display: 'flex', gap: '10px' }}>
          <span style={{ color: '#ef4444' }}>Low: ${min.toFixed(2)}</span>
          <span style={{ color: '#10b981' }}>High: ${max.toFixed(2)}</span>
        </div>
      </div>
      <div style={{ flex: 1, position: 'relative' }}>
        <svg viewBox="0 0 800 400" style={{ width: '100%', height: '100%', overflow: 'visible' }}>
          <defs>
            <linearGradient id="chartGradient" x1="0" x2="0" y1="0" y2="1">
              <stop offset="0%" stopColor="#3b82f6" stopOpacity="0.5" />
              <stop offset="100%" stopColor="#3b82f6" stopOpacity="0" />
            </linearGradient>
          </defs>
          <path d={areaPath} fill="url(#chartGradient)" />
          <path d={path} fill="none" stroke="#3b82f6" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </div>
    </div>
  );
};

export default Chart;
