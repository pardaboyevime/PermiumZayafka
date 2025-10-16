async function loadPrices() {
    try {
        const response = await fetch('/prices');
        const data = await response.json();
        
        if (data.success) {
            document.getElementById('priceUZS').textContent = `${data.star_price_uzs} so'm`;
            document.getElementById('priceUSD').textContent = `$${data.star_price_usd.toFixed(4)}`;
            document.getElementById('priceRUB').textContent = `₽${data.star_price_rub.toFixed(4)}`;
        }
    } catch (error) {
        console.error('Error loading prices:', error);
    }
}

async function calculatePrice() {
    const starsInput = document.getElementById('starsAmount');
    const resultDiv = document.getElementById('result');
    const umumiyDiv = document.getElementById('umumiy');
    const loadingDiv = document.getElementById('loading');
    const errorDiv = document.getElementById('error');
    const starsCount = document.getElementById('starsCount');
    const totalUZS = document.getElementById('totalUZS');
    const totalUSD = document.getElementById('totalUSD');
    const totalRUB = document.getElementById('totalRUB');
    
    errorDiv.textContent = '';
    
    const amount = parseInt(starsInput.value);
    
    if (!amount || amount <= 0) {
        showError('Iltimos, to\'g\'ri Stars miqdorini kiriting!');
        return;
    }
    
    loadingDiv.style.display = 'block';
    
    try {
        const formData = new FormData();
        formData.append('stars_amount', amount);
        
        const response = await fetch('/calculate', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.error) {
            showError(data.error);
            return;
        }
        
        if (data.success) {
            starsCount.textContent = `Stars miqdori: ${data.stars_amount.toLocaleString()}`;
            totalUZS.textContent = `${data.total_uzs.toLocaleString()} so'm`;
            totalUSD.textContent = `$${data.total_usd.toFixed(4)}`;
            totalRUB.textContent = `₽${data.total_rub.toFixed(4)}`;
            
            starsCount.style.display = 'block';
            umumiyDiv.style.display = 'block';
            resultDiv.style.display = 'block';
            resultDiv.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
            
            starsInput.value = '';
            starsInput.focus();
        }
        
    } catch (error) {
        console.error('Error:', error);
        showError('Server bilan bog\'lanishda xatolik yuz berdi!');
    } finally {
        loadingDiv.style.display = 'none';
    }
}

function showError(message) {
    const errorDiv = document.getElementById('error');
    errorDiv.textContent = message;
    errorDiv.style.display = 'block';
    
    setTimeout(() => {
        errorDiv.style.display = 'none';
    }, 5000);
}

document.addEventListener('DOMContentLoaded', function() {
    const starsInput = document.getElementById('starsAmount');
    
    loadPrices();
    
    starsInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            calculatePrice();
        }
    });
    
    starsInput.focus();
    
    starsInput.addEventListener('input', function() {
        const value = this.value;
        if (value && parseInt(value) <= 0) {
            this.setCustomValidity('Musbat son kiriting!');
        } else {
            this.setCustomValidity('');
        }
    });
});

function smoothScrollTo(element) {
    element.scrollIntoView({
        behavior: 'smooth',
        block: 'nearest'
    });
}

function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(function() {
        showNotification('Narx nusxalandi!');
    }).catch(function(err) {
        console.error('Copy failed:', err);
    });
}

function showNotification(message) {
    const notification = document.createElement('div');
    notification.className = 'notification';
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: #667eea;
        color: white;
        padding: 15px 25px;
        border-radius: 10px;
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
        z-index: 1000;
        animation: slideInRight 0.3s ease-out;
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOutRight 0.3s ease-in';
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 2000);
}

const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    @keyframes slideOutRight {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
`;
document.head.appendChild(style); 