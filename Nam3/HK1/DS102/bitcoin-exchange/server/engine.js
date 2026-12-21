const axios = require('axios');
const { Position, User } = require('./database');

class MarketEngine {
    constructor() {
        this.price = 50000; 
        this.orderBook = { bids: [], asks: [] };
        this.history = [];
        this.lastUpdate = Date.now();
    }

    async tick() {
        try {
            const response = await axios.get('https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT', { timeout: 5000 });
            const newPrice = parseFloat(response.data.price);
            
            if (!isNaN(newPrice)) {
                this.price = newPrice;
                // console.log('Updated price:', this.price); // Reduce noise
            }
        } catch (error) {
            console.error('Error fetching price:', error.message);
            const change = this.price * 0.001 * (Math.random() - 0.5);
            this.price += change;
        }

        this.lastUpdate = Date.now();
        this.history.push({ time: this.lastUpdate, price: this.price });
        
        if (this.history.length > 100) this.history.shift();

        this.generateFakeOrders();
        this.checkLiquidations();
    }

    async checkLiquidations() {
        try {
            const positions = await Position.findAll();
            for (const pos of positions) {
                let shouldLiquidate = false;
                if (pos.type === 'long' && this.price <= pos.liquidationPrice) shouldLiquidate = true;
                if (pos.type === 'short' && this.price >= pos.liquidationPrice) shouldLiquidate = true;

                if (shouldLiquidate) {
                    console.log(`Liquidating position ${pos.id} for user ${pos.UserId}`);
                    await pos.destroy();
                    // In real app, notify user via socket
                }
            }
        } catch (err) {
            console.error('Liquidation check error:', err);
        }
    }

    generateFakeOrders() {
        this.orderBook.bids = [];
        this.orderBook.asks = [];

        for (let i = 0; i < 5; i++) {
            const price = this.price * (1 - (Math.random() * 0.005));
            const amount = Math.random() * 2;
            this.orderBook.bids.push({ price, amount });
        }

        for (let i = 0; i < 5; i++) {
            const price = this.price * (1 + (Math.random() * 0.005));
            const amount = Math.random() * 2;
            this.orderBook.asks.push({ price, amount });
        }

        this.orderBook.bids.sort((a, b) => b.price - a.price);
        this.orderBook.asks.sort((a, b) => a.price - b.price);
    }

    placeOrder(order) {
        return { status: 'placed', order };
    }

    getMarketState() {
        return {
            price: this.price,
            orderBook: this.orderBook,
            history: this.history,
            timestamp: this.lastUpdate
        };
    }
}

module.exports = { MarketEngine };
