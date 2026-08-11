document.addEventListener('DOMContentLoaded', () => {
    const inputField = document.getElementById('text-input');
    const resultContainer = document.getElementById('result-container');
    const sentimentBadge = document.getElementById('sentiment-badge');
    const confidenceBar = document.getElementById('confidence-bar');
    const confidenceValue = document.getElementById('confidence-value');
    const loader = document.getElementById('loader');

    inputField.addEventListener('keypress', async (e) => {
        if (e.key === 'Enter') {
            const text = inputField.value.trim();
            if (!text) return;

            // Show loader, hide result
            resultContainer.classList.remove('active');
            loader.classList.add('active');
            inputField.disabled = true;

            try {
                const response = await fetch('/analyze', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ text: text })
                });

                const data = await response.json();
                
                // Hide loader
                loader.classList.remove('active');
                inputField.disabled = false;
                inputField.focus();

                if (data.error) {
                    alert('Hata: ' + data.error);
                    return;
                }

                // Update UI with results
                // Reset classes
                resultContainer.className = 'result-container';
                sentimentBadge.className = 'sentiment-badge';
                
                const label = data.label.toLowerCase();
                const score = (data.confidence * 100).toFixed(0);

                let sentimentClass = 'neutral';
                let sentimentText = 'Nötr';

                if (label.includes('positive') || label.includes('pozitif')) {
                    sentimentClass = 'positive';
                    sentimentText = 'Pozitif';
                } else if (label.includes('negative') || label.includes('negatif')) {
                    sentimentClass = 'negative';
                    sentimentText = 'Negatif';
                }

                sentimentBadge.classList.add(sentimentClass);
                resultContainer.classList.add(sentimentClass);
                if (data.is_cached) {
                    sentimentBadge.textContent = sentimentText + ' (⚡ Önbellek)';
                } else {
                    sentimentBadge.textContent = sentimentText;
                }

                setTimeout(() => {
                    resultContainer.classList.add('active');
                    confidenceBar.style.width = `${score}%`;
                    confidenceValue.textContent = `%${score}`;
                }, 50);

            } catch (error) {
                console.error('Error:', error);
                loader.classList.remove('active');
                inputField.disabled = false;
                alert('Bir hata oluştu. Lütfen tekrar deneyin.');
            }
        }
    });
});
