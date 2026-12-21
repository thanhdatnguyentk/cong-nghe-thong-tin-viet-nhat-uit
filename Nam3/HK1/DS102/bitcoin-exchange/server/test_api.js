const axios = require('axios');

async function testApi() {
    try {
        console.log('Testing Binance API...');
        const response = await axios.get('https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT');
        console.log('Success:', response.data);
    } catch (error) {
        console.error('Binance API Failed:', error.message);
        
        try {
            console.log('Testing CoinGecko API (Backup)...');
            const response2 = await axios.get('https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd');
            console.log('CoinGecko Success:', response2.data);
        } catch (error2) {
            console.error('CoinGecko API Failed:', error2.message);
        }
    }
}

testApi();
