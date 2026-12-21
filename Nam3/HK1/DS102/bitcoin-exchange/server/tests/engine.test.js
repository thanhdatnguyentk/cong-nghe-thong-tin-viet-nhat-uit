const { MarketEngine } = require('../engine');

describe('MarketEngine', () => {
    let engine;

    beforeEach(() => {
        engine = new MarketEngine();
    });

    test('should initialize with default values', () => {
        const state = engine.getMarketState();
        expect(state.price).toBe(50000);
        expect(state.orderBook.bids).toEqual([]);
        expect(state.orderBook.asks).toEqual([]);
        expect(state.history).toEqual([]);
    });

    test('tick() should update price and history', () => {
        const initialPrice = engine.price;
        engine.tick();
        
        const state = engine.getMarketState();
        expect(state.price).not.toBe(initialPrice); // Price should change (random walk)
        expect(state.history.length).toBe(1);
        expect(state.orderBook.bids.length).toBeGreaterThan(0);
        expect(state.orderBook.asks.length).toBeGreaterThan(0);
    });

    test('placeOrder() should return order confirmation', () => {
        const order = { type: 'buy', price: 50000, amount: 1 };
        const result = engine.placeOrder(order);
        
        expect(result.status).toBe('placed');
        expect(result.order).toEqual(order);
    });

    test('history should not exceed 100 items', () => {
        for (let i = 0; i < 105; i++) {
            engine.tick();
        }
        expect(engine.history.length).toBe(100);
    });
});
