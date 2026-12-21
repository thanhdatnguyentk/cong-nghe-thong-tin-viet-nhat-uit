const axios = require('axios');

async function testAuth() {
    try {
        console.log('Testing Registration...');
        const regRes = await axios.post('http://localhost:3001/api/register', {
            username: 'testuser_' + Date.now(),
            password: 'password123'
        });
        console.log('Registration Success:', regRes.data);

        console.log('Testing Login...');
        const loginRes = await axios.post('http://localhost:3001/api/login', {
            username: regRes.config.data.username, // Use the same username
            password: 'password123'
        });
        console.log('Login Success:', loginRes.data);

    } catch (error) {
        console.error('Auth Test Failed:', error.response ? error.response.data : error.message);
    }
}

testAuth();
