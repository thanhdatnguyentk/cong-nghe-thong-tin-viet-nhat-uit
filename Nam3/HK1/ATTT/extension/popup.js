document.addEventListener('DOMContentLoaded', function () {
    const scanBtn = document.getElementById('scanBtn');
    const resultDiv = document.getElementById('result');
    const strategySelect = document.getElementById('strategy');
    const statusMsg = document.getElementById('status-msg');

    // 1. Initial Config Check (optional, to see active model)
    fetch('http://127.0.0.1:8000/config')
        .then(res => res.json())
        .then(data => {
            statusMsg.textContent = `Active: ${shortModelName(data.current_model)}`;
        })
        .catch(err => {
            statusMsg.textContent = "Server offline?";
        });

    // 2. Handle Strategy Change
    strategySelect.addEventListener('change', async () => {
        const strategy = strategySelect.value;
        statusMsg.textContent = "Switching model...";
        scanBtn.disabled = true;
        strategySelect.disabled = true;

        try {
            const response = await fetch('http://127.0.0.1:8000/switch-model', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ criteria: strategy })
            });

            if (!response.ok) throw new Error('Switch failed');

            const data = await response.json();
            statusMsg.textContent = `Active: ${shortModelName(data.model)}`;
            statusMsg.classList.add('text-success');
            setTimeout(() => statusMsg.classList.remove('text-success'), 2000);

        } catch (err) {
            statusMsg.textContent = "Error switching model";
            statusMsg.classList.add('text-error');
        } finally {
            scanBtn.disabled = false;
            strategySelect.disabled = false;
        }
    });

    // 3. Scan Logic
    scanBtn.addEventListener('click', async () => {
        resultDiv.style.display = 'block';
        resultDiv.className = 'result-card';
        resultDiv.innerHTML = '<div style="color:var(--text-muted); font-size:13px;">Analyzing target...</div>';
        scanBtn.disabled = true;

        try {
            const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });

            chrome.tabs.captureVisibleTab(null, { format: 'jpeg', quality: 80 }, async (dataUrl) => {
                if (chrome.runtime.lastError) {
                    showError("Capture error: " + chrome.runtime.lastError.message);
                    return;
                }

                try {
                    const blob = await dataURItoBlob(dataUrl);
                    const formData = new FormData();
                    formData.append('file', blob, 'screenshot.jpg');

                    const response = await fetch('http://127.0.0.1:8000/predict', {
                        method: 'POST',
                        body: formData
                    });

                    if (!response.ok) throw new Error('Server error');
                    const data = await response.json();
                    showResult(data);

                } catch (err) {
                    showError("Analysis failed: " + err.message);
                }
            });

        } catch (err) {
            showError("Error: " + err.message);
        }
    });

    function showResult(data) {
        scanBtn.disabled = false;
        resultDiv.style.display = 'block';

        const isDefaced = data.is_defaced;
        const stateClass = isDefaced ? 'defaced' : 'safe';

        resultDiv.className = `result-card ${stateClass}`;
        resultDiv.innerHTML = `
            <h3>${data.result}</h3>
            <div class="confidence">Confidence: ${(data.confidence * 100).toFixed(1)}%</div>
            <div class="model-badge">${shortModelName(data.model_used)}</div>
        `;
    }

    function showError(msg) {
        scanBtn.disabled = false;
        resultDiv.style.display = 'block';
        resultDiv.className = 'result-card error';
        resultDiv.textContent = msg;
    }

    async function dataURItoBlob(dataURI) {
        const response = await fetch(dataURI);
        return await response.blob();
    }

    function shortModelName(name) {
        if (!name) return "Unknown";
        // Cut simple common prefixes/suffixes for display
        return name.replace('.pth', '').replace('_best', '').substring(0, 20);
    }
});
