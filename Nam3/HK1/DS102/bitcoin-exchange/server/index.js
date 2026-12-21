const express = require('express');
const http = require('http');
const { Server } = require('socket.io');
const cors = require('cors');
const bcrypt = require('bcrypt');
const jwt = require('jsonwebtoken');
const { MarketEngine } = require('./engine');
const { initDB, User, Position } = require('./database');

const app = express();
app.use(cors());
app.use(express.json()); // Enable JSON body parsing

const server = http.createServer(app);
const io = new Server(server, {
    cors: {
        origin: "http://localhost:5173",
        methods: ["GET", "POST"]
    }
});

const engine = new MarketEngine();
const SECRET_KEY = 'super_secret_key_for_demo'; // In production, use env var

// Initialize DB
initDB();

// Auth Middleware
const authenticateToken = (req, res, next) => {
    const authHeader = req.headers['authorization'];
    const token = authHeader && authHeader.split(' ')[1];
    if (!token) return res.sendStatus(401);

    jwt.verify(token, SECRET_KEY, (err, user) => {
        if (err) return res.sendStatus(403);
        req.user = user;
        next();
    });
};

// Routes
app.post('/api/register', async (req, res) => {
    try {
        const { username, password } = req.body;
        const hashedPassword = await bcrypt.hash(password, 10);
        const user = await User.create({ username, password: hashedPassword });
        res.status(201).json({ message: 'User created' });
    } catch (error) {
        res.status(400).json({ error: 'Username already exists' });
    }
});

app.post('/api/login', async (req, res) => {
    try {
        const { username, password } = req.body;
        const user = await User.findOne({ where: { username } });
        if (!user) return res.status(400).json({ error: 'User not found' });

        if (await bcrypt.compare(password, user.password)) {
            const token = jwt.sign({ id: user.id, username: user.username }, SECRET_KEY);
            res.json({ token, username: user.username, balance: { usd: user.usdBalance, btc: user.btcBalance } });
        } else {
            res.status(403).json({ error: 'Invalid password' });
        }
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

app.get('/api/market', (req, res) => {
    res.json(engine.getMarketState());
});

app.post('/api/order', authenticateToken, async (req, res) => {
    const { type, price, amount } = req.body;
    const order = { type, price, amount, userId: req.user.id };
    
    // In a real app, we would update DB balance here transactionally
    // For this demo, we just acknowledge
    const result = engine.placeOrder(order);
    console.log(`Order received from ${req.user.username}:`, result);
    res.json(result);
});

// Socket.io
io.on('connection', (socket) => {
    console.log('User connected:', socket.id);
    
    // Send initial state
    socket.emit('market_update', engine.getMarketState());

    socket.on('disconnect', () => {
        console.log('User disconnected:', socket.id);
    });
});

// Market Loop
setInterval(async () => {
    await engine.tick();
    io.emit('market_update', engine.getMarketState());
}, 1000);

const PORT = 3001;
server.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
});
