/**
 * Akıllı Bahçe Sulama Sistemi - Frontend JavaScript
 * Backend API'leri ile iletişim kurar ve verileri gösterir
 */

// Backend API base URL - Kendi sunucu adresinizi girin
const API_BASE_URL = 'http://localhost:8000';

// Chart.js instance
let moistureChart = null;

// Su maliyeti hesaplama değerleri (raporlama için)
let calculatedWaterCost = {
    unitPrice: null,
    volume: null,
    totalCost: null,
    monthlyEstimate: null
};

// Sayfa yüklendiğinde
document.addEventListener('DOMContentLoaded', () => {
    console.log('Akıllı Bahçe Sulama Sistemi başlatılıyor...');
    
    // Event listener'ları ekle
    document.getElementById('refreshWeather').addEventListener('click', loadWeather);
    document.getElementById('citySelect').addEventListener('change', loadWeather);
    document.getElementById('refreshMoisture').addEventListener('click', () => {
        console.log('Manuel nem verisi yenileme başlatıldı');
        loadSensorHistory();
    });
    document.getElementById('calculateCost').addEventListener('click', calculateWaterCost);
    document.getElementById('sendMessage').addEventListener('click', sendChatMessage);
    document.getElementById('chatInput').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendChatMessage();
        }
    });
    document.getElementById('waterPrice').addEventListener('change', function() {
        handlePriceSelectChange();
        // Dropdown değiştiğinde otomatik hesapla
        setTimeout(() => calculateWaterCost(), 100);
    });
    
    // Raporlama event listener'ları
    document.getElementById('dailyReport').addEventListener('click', () => loadReport('daily'));
    document.getElementById('weeklyReport').addEventListener('click', () => loadReport('weekly'));
    document.getElementById('monthlyReport').addEventListener('click', () => loadReport('monthly'));
    document.getElementById('downloadPDF').addEventListener('click', downloadPDF);
    
    // İlk raporu yükle
    loadReport('daily');
    document.getElementById('irrigationVolume').addEventListener('input', function() {
        // Hacim değiştiğinde otomatik hesapla
        if (this.value && parseFloat(this.value) > 0) {
            setTimeout(() => calculateWaterCost(), 300);
        }
    });
    document.getElementById('customPrice').addEventListener('input', function() {
        // Özel fiyat değiştiğinde otomatik hesapla
        if (document.getElementById('waterPrice').value === 'custom' && this.value && parseFloat(this.value) > 0) {
            setTimeout(() => calculateWaterCost(), 300);
        }
    });
    
    // İlk verileri yükle
    loadWeather();
    loadSensorHistory();
    loadPredictionHistory();
    loadStatistics();
    
    // Grafik başlat
    initChart();
    
    // İlk su maliyeti hesaplamasını yap (varsayılan değerlerle)
    setTimeout(() => {
        calculateWaterCost();
    }, 500);
    
    // Otomatik yenileme (5 saniyede bir - donanımdan gelen verileri yakalamak için)
    setInterval(() => {
        loadSensorHistory();
        loadPredictionHistory();
        loadStatistics();
    }, 5000);
});

/**
 * Hava durumu verisini yükle
 */
async function loadWeather() {
    const city = document.getElementById('citySelect').value;
    
    try {
        console.log(`Hava durumu yükleniyor: ${API_BASE_URL}/api/weather/${city}`);
        const response = await fetch(`${API_BASE_URL}/api/weather/${city}`);
        
        if (!response.ok) {
            const errorText = await response.text();
            console.error('HTTP Hatası:', response.status, errorText);
            throw new Error(`HTTP error! status: ${response.status} - ${errorText}`);
        }
        
        const data = await response.json();
        console.log('Hava durumu verisi:', data);
        
        // Hava durumu bilgilerini göster
        document.getElementById('temperature').textContent = data.temperature.toFixed(1);
        document.getElementById('humidity').textContent = data.humidity.toFixed(1);
        document.getElementById('rainProb').textContent = data.rain_probability.toFixed(1);
        document.getElementById('weatherDesc').textContent = data.description;
        
    } catch (error) {
        console.error('Hava durumu yüklenirken hata:', error);
        const tempEl = document.getElementById('temperature');
        const humidityEl = document.getElementById('humidity');
        const rainProbEl = document.getElementById('rainProb');
        const weatherDescEl = document.getElementById('weatherDesc');
        
        if (tempEl) tempEl.textContent = '--';
        if (humidityEl) humidityEl.textContent = '--';
        if (rainProbEl) rainProbEl.textContent = '--';
        if (weatherDescEl) {
            if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
                weatherDescEl.textContent = 'Backend bağlantı hatası. Lütfen backend\'in çalıştığından emin olun.';
            } else {
                weatherDescEl.textContent = 'Veri yüklenemedi: ' + error.message;
            }
        }
    }
}

/**
 * Sensör geçmişini yükle ve tabloyu doldur
 */
async function loadSensorHistory() {
    try {
        console.log(`Sensör geçmişi yükleniyor: ${API_BASE_URL}/api/sensor/history?limit=50`);
        const response = await fetch(`${API_BASE_URL}/api/sensor/history?limit=50`);
        
        if (!response.ok) {
            const errorText = await response.text();
            console.error('HTTP Hatası:', response.status, errorText);
            throw new Error(`HTTP error! status: ${response.status} - ${errorText}`);
        }
        
        const data = await response.json();
        console.log('Sensör verisi:', data.length, 'kayıt');
        
        // Tabloyu doldur
        const tbody = document.getElementById('sensorTableBody');
        if (!tbody) {
            console.error('sensorTableBody elementi bulunamadı');
            return;
        }
        tbody.innerHTML = '';
        
        if (data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" class="loading">Henüz veri yok</td></tr>';
            // Varsayılan değerleri göster
            const moisturePercentEl = document.getElementById('moisturePercent');
            const rawValueEl = document.getElementById('rawValue');
            const lastUpdateEl = document.getElementById('lastUpdate');
            if (moisturePercentEl) moisturePercentEl.textContent = '--';
            if (rawValueEl) rawValueEl.textContent = '--';
            if (lastUpdateEl) lastUpdateEl.textContent = '--';
            return;
        }
        
        // Son nem değerini göster (güvenli veri işleme)
        if (data.length > 0 && data[0]) {
            const latest = data[0];
            console.log('En son nem verisi:', latest);
            
            const moisturePercentEl = document.getElementById('moisturePercent');
            const rawValueEl = document.getElementById('rawValue');
            const lastUpdateEl = document.getElementById('lastUpdate');
            
            // Nem yüzdesi güvenli işleme
            if (moisturePercentEl) {
                if (latest.moisture_percent !== undefined && latest.moisture_percent !== null) {
                    const moisture = parseFloat(latest.moisture_percent);
                    if (!isNaN(moisture) && moisture >= 0 && moisture <= 100) {
                        moisturePercentEl.textContent = moisture.toFixed(1);
                        console.log('Nem yüzdesi güncellendi:', moisture.toFixed(1) + '%');
                    } else {
                        moisturePercentEl.textContent = '--';
                        console.warn('Geçersiz nem değeri:', moisture);
                    }
                } else {
                    moisturePercentEl.textContent = '--';
                    console.warn('Nem değeri bulunamadı');
                }
            } else {
                console.error('moisturePercent elementi bulunamadı!');
            }
            
            // Raw value güvenli işleme
            if (rawValueEl) {
                if (latest.raw_value !== undefined && latest.raw_value !== null) {
                    const raw = parseInt(latest.raw_value);
                    if (!isNaN(raw) && raw >= 0) {
                        rawValueEl.textContent = raw.toString();
                    } else {
                        rawValueEl.textContent = '--';
                    }
                } else {
                    rawValueEl.textContent = '--';
                }
            }
            
            // Timestamp güvenli işleme
            if (lastUpdateEl) {
                if (latest.timestamp) {
                    try {
                        lastUpdateEl.textContent = formatDateTime(latest.timestamp);
                    } catch (e) {
                        lastUpdateEl.textContent = '--';
                    }
                } else {
                    lastUpdateEl.textContent = '--';
                }
            }
            
            // Grafiği güncelle (sadece geçerli verilerle)
            if (data.length > 0) {
                const validData = data.filter(item => 
                    item && 
                    item.moisture_percent !== undefined && 
                    item.moisture_percent !== null &&
                    !isNaN(parseFloat(item.moisture_percent))
                );
                if (validData.length > 0) {
                    updateChart(validData.slice(0, 10).reverse());
                }
            }
        }
        
        // Tabloyu doldur (güvenli veri işleme)
        data.forEach(item => {
            try {
                // Veri validasyonu
                if (!item || typeof item !== 'object') {
                    console.warn('Geçersiz veri formatı:', item);
                    return; // Bu kaydı atla
                }
                
                const row = tbody.insertRow();
                row.insertCell(0).textContent = (item.id !== undefined && item.id !== null) ? item.id : '--';
                row.insertCell(1).textContent = (item.device_id !== undefined && item.device_id !== null) ? String(item.device_id) : '--';
                
                // Nem yüzdesi kontrolü ve formatlama
                let moistureValue = '--';
                if (item.moisture_percent !== undefined && item.moisture_percent !== null) {
                    const moisture = parseFloat(item.moisture_percent);
                    if (!isNaN(moisture) && moisture >= 0 && moisture <= 100) {
                        moistureValue = moisture.toFixed(1) + '%';
                    }
                }
                row.insertCell(2).textContent = moistureValue;
                
                // Raw value kontrolü
                let rawValue = '--';
                if (item.raw_value !== undefined && item.raw_value !== null) {
                    const raw = parseInt(item.raw_value);
                    if (!isNaN(raw) && raw >= 0) {
                        rawValue = raw.toString();
                    }
                }
                row.insertCell(3).textContent = rawValue;
                
                // Timestamp kontrolü
                row.insertCell(4).textContent = (item.timestamp) ? formatDateTime(item.timestamp) : '--';
            } catch (itemError) {
                console.warn('Kayıt işlenirken hata:', itemError, item);
                // Hatalı kaydı atla ve devam et
            }
        });
        
    } catch (error) {
        console.error('Sensör geçmişi yüklenirken hata:', error);
        const tbody = document.getElementById('sensorTableBody');
        if (tbody) {
            let errorMessage = 'Veri yüklenemedi';
            if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
                errorMessage = 'Backend bağlantı hatası. Backend\'in çalıştığından emin olun.';
            } else {
                errorMessage = 'Veri yüklenemedi: ' + error.message;
            }
            tbody.innerHTML = `<tr><td colspan="5" class="loading">${errorMessage}</td></tr>`;
        }
        
        // Varsayılan değerleri göster
        const moisturePercentEl = document.getElementById('moisturePercent');
        const rawValueEl = document.getElementById('rawValue');
        const lastUpdateEl = document.getElementById('lastUpdate');
        if (moisturePercentEl) moisturePercentEl.textContent = '--';
        if (rawValueEl) rawValueEl.textContent = '--';
        if (lastUpdateEl) lastUpdateEl.textContent = '--';
    }
}

/**
 * Chatbot mesaj gönder
 */
function sendChatMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();
    
    if (!message) return;
    
    // Kullanıcı mesajını göster
    addChatMessage(message, 'user');
    input.value = '';
    
    // Bot yanıtını oluştur
    setTimeout(() => {
        const response = getChatbotResponse(message);
        addChatMessage(response, 'bot');
    }, 500);
}

/**
 * Chat mesajı ekle
 */
function addChatMessage(text, sender) {
    const messagesContainer = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `chat-message ${sender}-message`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    // Çok satırlı mesajları düzgün göster
    contentDiv.innerHTML = text.replace(/\n/g, '<br>');
    
    messageDiv.appendChild(contentDiv);
    messagesContainer.appendChild(messageDiv);
    
    // Scroll to bottom
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

/**
 * Bitki bakım bilgileri veritabanı
 */
const plantDatabase = {
    'menekşe': {
        name: 'Menekşe',
        watering: 'Menekşeler haftada 1-2 kez sulanmalıdır. Toprak üst yüzeyi kuruduğunda sulama yapılmalıdır. Kış aylarında daha az su verilir.',
        soil: 'İyi drene edilmiş, hafif asidik toprak tercih eder. Torf ve perlit karışımı idealdir.',
        light: 'Parlak ancak direkt güneş ışığı almayan bir yerde tutulmalıdır. Sabah güneşi idealdir.',
        temperature: '18-24°C arası sıcaklık idealdir. Soğuktan ve sıcak hava akımlarından korunmalıdır.',
        humidity: 'Yüksek nem seviyesi (%50-60) tercih eder. Yapraklarına su püskürtülebilir.',
        fertilizer: 'İlkbahar ve yaz aylarında 2 haftada bir sıvı gübre verilebilir.',
        tips: 'Yapraklarına su değdirmemeye dikkat edin. Alt yaprakları sararırsa fazla sulama yapıyorsunuz demektir.'
    },
    'domates': {
        name: 'Domates',
        watering: 'Düzenli ve derin sulama gerektirir. Toprak nemli tutulmalı ancak su birikmemelidir. Sabah erken saatlerde sulama yapılmalıdır.',
        soil: 'Zengin, organik madde bakımından zengin, iyi drene edilmiş toprak tercih eder.',
        light: 'Günde en az 6-8 saat direkt güneş ışığı gerektirir.',
        temperature: '18-27°C arası sıcaklık idealdir. Gece sıcaklığı 15°C\'nin altına düşmemelidir.',
        humidity: 'Orta nem seviyesi (%40-60) idealdir.',
        fertilizer: 'Büyüme döneminde azot, çiçeklenme döneminde fosfor ve potasyum ağırlıklı gübre verilmelidir.',
        tips: 'Düzenli budama yapılmalı ve destek çubuğu kullanılmalıdır. Yaprakları ıslak bırakmamaya dikkat edin.'
    },
    'biber': {
        name: 'Biber',
        watering: 'Toprak nemli tutulmalı ancak su birikmemelidir. Haftada 2-3 kez derin sulama yapılmalıdır.',
        soil: 'İyi drene edilmiş, organik madde bakımından zengin toprak tercih eder.',
        light: 'Günde en az 6 saat direkt güneş ışığı gerektirir.',
        temperature: '21-29°C arası sıcaklık idealdir.',
        humidity: 'Orta nem seviyesi (%50-70) idealdir.',
        fertilizer: 'Dengeli gübre kullanılmalı, çiçeklenme döneminde fosfor ağırlıklı gübre verilmelidir.',
        tips: 'Düzenli hasat yapılmalı, olgunlaşan biberler toplanmalıdır.'
    },
    'salatalık': {
        name: 'Salatalık',
        watering: 'Düzenli ve bol su gerektirir. Toprak sürekli nemli tutulmalıdır. Yapraklarına su değdirmemeye dikkat edin.',
        soil: 'Zengin, organik madde bakımından zengin, iyi drene edilmiş toprak tercih eder.',
        light: 'Günde en az 6-8 saat direkt güneş ışığı gerektirir.',
        temperature: '18-24°C arası sıcaklık idealdir.',
        humidity: 'Yüksek nem seviyesi (%60-80) tercih eder.',
        fertilizer: 'Azot ağırlıklı gübre kullanılmalı, düzenli gübreleme yapılmalıdır.',
        tips: 'Sarmaşık olarak yetiştirilebilir, destek çubuğu kullanılmalıdır.'
    },
    'marul': {
        name: 'Marul',
        watering: 'Düzenli sulama gerektirir. Toprak nemli tutulmalı ancak su birikmemelidir.',
        soil: 'İyi drene edilmiş, organik madde bakımından zengin toprak tercih eder.',
        light: 'Parlak ancak çok sıcak olmayan bir yerde tutulmalıdır. Kısmi gölge de tolere eder.',
        temperature: '10-20°C arası sıcaklık idealdir. Serin hava tercih eder.',
        humidity: 'Orta nem seviyesi (%50-60) idealdir.',
        fertilizer: 'Azot ağırlıklı gübre kullanılmalıdır.',
        tips: 'Yapraklarına su değdirmemeye dikkat edin. Erken hasat yapılabilir.'
    },
    'fasulye': {
        name: 'Fasulye',
        watering: 'Düzenli sulama gerektirir. Çiçeklenme ve meyve verme döneminde daha fazla su gerektirir.',
        soil: 'İyi drene edilmiş, organik madde bakımından zengin toprak tercih eder.',
        light: 'Günde en az 6 saat direkt güneş ışığı gerektirir.',
        temperature: '18-24°C arası sıcaklık idealdir.',
        humidity: 'Orta nem seviyesi (%50-70) idealdir.',
        fertilizer: 'Azot ağırlıklı gübre kullanılmalıdır. Kendi azotunu üretebilir.',
        tips: 'Sarmaşık çeşitleri için destek çubuğu kullanılmalıdır.'
    },
    'çilek': {
        name: 'Çilek',
        watering: 'Düzenli sulama gerektirir. Toprak nemli tutulmalı ancak su birikmemelidir. Yapraklarına su değdirmemeye dikkat edin.',
        soil: 'İyi drene edilmiş, hafif asidik toprak tercih eder.',
        light: 'Günde en az 6 saat direkt güneş ışığı gerektirir.',
        temperature: '15-25°C arası sıcaklık idealdir.',
        humidity: 'Orta nem seviyesi (%50-60) idealdir.',
        fertilizer: 'Dengeli gübre kullanılmalı, çiçeklenme döneminde potasyum ağırlıklı gübre verilmelidir.',
        tips: 'Meyveleri toprakla temas etmemesi için saman veya malç kullanılmalıdır.'
    },
    'maydanoz': {
        name: 'Maydanoz',
        watering: 'Düzenli sulama gerektirir. Toprak nemli tutulmalıdır.',
        soil: 'İyi drene edilmiş, organik madde bakımından zengin toprak tercih eder.',
        light: 'Parlak ancak çok sıcak olmayan bir yerde tutulmalıdır. Kısmi gölge de tolere eder.',
        temperature: '10-20°C arası sıcaklık idealdir.',
        humidity: 'Orta nem seviyesi (%50-60) idealdir.',
        fertilizer: 'Azot ağırlıklı gübre kullanılmalıdır.',
        tips: 'Düzenli hasat yapılmalı, çiçek açmasına izin verilmemelidir.'
    },
    'fesleğen': {
        name: 'Fesleğen',
        watering: 'Düzenli sulama gerektirir. Toprak nemli tutulmalı ancak su birikmemelidir.',
        soil: 'İyi drene edilmiş, organik madde bakımından zengin toprak tercih eder.',
        light: 'Günde en az 6 saat direkt güneş ışığı gerektirir.',
        temperature: '18-27°C arası sıcaklık idealdir.',
        humidity: 'Orta nem seviyesi (%50-60) idealdir.',
        fertilizer: 'Azot ağırlıklı gübre kullanılmalıdır.',
        tips: 'Çiçek açmasını önlemek için düzenli budama yapılmalıdır.'
    },
    'nane': {
        name: 'Nane',
        watering: 'Bol su gerektirir. Toprak sürekli nemli tutulmalıdır.',
        soil: 'İyi drene edilmiş, organik madde bakımından zengin toprak tercih eder.',
        light: 'Parlak ancak çok sıcak olmayan bir yerde tutulmalıdır. Kısmi gölge de tolere eder.',
        temperature: '15-25°C arası sıcaklık idealdir.',
        humidity: 'Yüksek nem seviyesi (%60-70) tercih eder.',
        fertilizer: 'Azot ağırlıklı gübre kullanılmalıdır.',
        tips: 'Hızlı yayılır, saksıda yetiştirmek daha kontrollü olur.'
    }
};

/**
 * Chatbot yanıtı oluştur
 */
function getChatbotResponse(message) {
    const lowerMessage = message.toLowerCase();
    
    // Selamlama
    if (lowerMessage.includes('merhaba') || lowerMessage.includes('selam') || lowerMessage.includes('hey')) {
        return 'Merhaba! Akıllı Bahçe Sulama Sistemi\'ne hoş geldiniz! Size nasıl yardımcı olabilirim? Bitki bakımı, sulama, nem takibi veya sistem kullanımı hakkında sorularınızı sorabilirsiniz.';
    }
    
    // Bitki bakım bilgileri
    for (const [plantKey, plantInfo] of Object.entries(plantDatabase)) {
        if (lowerMessage.includes(plantKey)) {
            let response = `🌱 ${plantInfo.name} Hakkında Bilgiler:\n\n`;
            response += `💧 Sulama: ${plantInfo.watering}\n\n`;
            response += `🌍 Toprak: ${plantInfo.soil}\n\n`;
            response += `☀️ Işık: ${plantInfo.light}\n\n`;
            response += `🌡️ Sıcaklık: ${plantInfo.temperature}\n\n`;
            response += `💨 Nem: ${plantInfo.humidity}\n\n`;
            response += `🌿 Gübreleme: ${plantInfo.fertilizer}\n\n`;
            response += `💡 İpuçları: ${plantInfo.tips}`;
            return response;
        }
    }
    
    // Bitki bakımı genel soruları
    if (lowerMessage.includes('bitki') && (lowerMessage.includes('bakım') || lowerMessage.includes('nasıl') || lowerMessage.includes('ne zaman'))) {
        return 'Hangi bitki hakkında bilgi almak istersiniz? Menekşe, domates, biber, salatalık, marul, fasulye, çilek, maydanoz, fesleğen veya nane hakkında detaylı bilgi verebilirim.';
    }
    
    // Sulama zamanı soruları
    if (lowerMessage.includes('ne zaman') && lowerMessage.includes('su')) {
        return 'Sulama zamanı bitki türüne göre değişir. Genel olarak:\n\n• Toprak üst yüzeyi kuruduğunda sulama yapılmalıdır\n• Sabah erken saatlerde sulama idealdir\n• Yapraklarına su değdirmemeye dikkat edin\n• Kış aylarında daha az su verilir\n\nHangi bitki için sulama bilgisi istersiniz?';
    }
    
    // Sistem bilgileri
    if (lowerMessage.includes('nem') || lowerMessage.includes('toprak')) {
        return 'Toprak nem seviyesi sistem tarafından sürekli izlenmektedir. Nem panelinden güncel değerleri görebilirsiniz. İdeal nem seviyesi bitki türüne göre değişir. Hangi bitki için nem bilgisi istersiniz?';
    }
    
    if (lowerMessage.includes('sulama') && !lowerMessage.includes('bitki')) {
        return 'Sulama işlemi sistem tarafından otomatik olarak yönetilmektedir. Raporlama panelinden sulama geçmişini inceleyebilirsiniz. Bitki bakımı için hangi bitki hakkında bilgi almak istersiniz?';
    }
    
    if (lowerMessage.includes('maliyet') || lowerMessage.includes('fiyat')) {
        return 'Su maliyeti hesaplama panelinden birim fiyat ve sulama hacmini girerek maliyet hesaplayabilirsiniz. Hesaplanan maliyet otomatik olarak raporlama paneline yansır.';
    }
    
    if (lowerMessage.includes('hava') || lowerMessage.includes('sıcaklık')) {
        return 'Hava durumu bilgileri hava durumu panelinden görüntülenebilir. Şehir seçerek güncel hava durumunu öğrenebilirsiniz. Bitkiler için ideal sıcaklık genellikle 15-25°C arasındadır.';
    }
    
    if (lowerMessage.includes('rapor') || lowerMessage.includes('raporlama')) {
        return 'Raporlama panelinden günlük, haftalık ve aylık raporları görüntüleyebilir ve PDF olarak indirebilirsiniz. Raporlarda toplam sulama, su kullanımı, maliyet ve ortalama nem bilgileri bulunur.';
    }
    
    // Yardım
    if (lowerMessage.includes('yardım') || lowerMessage.includes('nasıl') || lowerMessage.includes('ne yapabilir')) {
        return 'Size şu konularda yardımcı olabilirim:\n\n🌱 Bitki Bakımı:\n• Menekşe, domates, biber, salatalık ve daha fazlası\n• Sulama zamanları ve miktarları\n• Toprak, ışık, sıcaklık gereksinimleri\n\n💧 Sistem Kullanımı:\n• Toprak nem takibi\n• Sulama yönetimi\n• Maliyet hesaplama\n• Hava durumu bilgisi\n• Raporlama\n\nHangi konuda bilgi almak istersiniz?';
    }
    
    // Teşekkür
    if (lowerMessage.includes('teşekkür') || lowerMessage.includes('sağol') || lowerMessage.includes('teşekkürler')) {
        return 'Rica ederim! Başka bir sorunuz varsa çekinmeyin. Size yardımcı olmaktan mutluluk duyarım! 🌱';
    }
    
    // Varsayılan yanıt
    return 'Üzgünüm, bu konuda daha fazla bilgi veremiyorum. Size şu konularda yardımcı olabilirim:\n\n• Bitki bakımı (menekşe, domates, biber vb.)\n• Sulama zamanları\n• Toprak nem takibi\n• Sistem kullanımı\n• Maliyet hesaplama\n• Raporlama\n\nLütfen daha spesifik bir soru sorun veya "yardım" yazın.';
}

/**
 * Tahmin geçmişini yükle ve tabloyu doldur
 */
async function loadPredictionHistory() {
    try {
        console.log(`Tahmin geçmişi yükleniyor: ${API_BASE_URL}/api/predict/history?limit=50`);
        const response = await fetch(`${API_BASE_URL}/api/predict/history?limit=50`);
        
        if (!response.ok) {
            const errorText = await response.text();
            console.error('HTTP Hatası:', response.status, errorText);
            throw new Error(`HTTP error! status: ${response.status} - ${errorText}`);
        }
        
        const data = await response.json();
        console.log('Tahmin verisi:', data.length, 'kayıt');
        
        // Tabloyu doldur
        const tbody = document.getElementById('predictionTableBody');
        if (!tbody) {
            console.error('predictionTableBody elementi bulunamadı');
            return;
        }
        tbody.innerHTML = '';
        
        if (data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" class="loading">Henüz tahmin verisi yok</td></tr>';
            return;
        }
        
        // Tabloyu doldur (güvenli veri işleme)
        data.forEach(item => {
            try {
                // Veri validasyonu
                if (!item || typeof item !== 'object') {
                    console.warn('Geçersiz tahmin verisi formatı:', item);
                    return; // Bu kaydı atla
                }
                
                const row = tbody.insertRow();
                row.insertCell(0).textContent = (item.id !== undefined && item.id !== null) ? item.id : '--';
                row.insertCell(1).textContent = (item.device_id !== undefined && item.device_id !== null) ? String(item.device_id) : '--';
                
                // Tahmin sonucu
                const prediction = item.prediction !== undefined ? Boolean(item.prediction) : null;
                const predictionText = prediction === true ? 'Sulama Gerekli' : (prediction === false ? 'Gerekmez' : '--');
                row.insertCell(2).textContent = predictionText;
                
                // Güvenilirlik skoru
                let confidenceValue = '--';
                if (item.confidence !== undefined && item.confidence !== null) {
                    const confidence = parseFloat(item.confidence);
                    if (!isNaN(confidence) && confidence >= 0 && confidence <= 1) {
                        confidenceValue = (confidence * 100).toFixed(1) + '%';
                    }
                }
                row.insertCell(3).textContent = confidenceValue;
                
                // Nem yüzdesi
                let moistureValue = '--';
                if (item.moisture_percent !== undefined && item.moisture_percent !== null) {
                    const moisture = parseFloat(item.moisture_percent);
                    if (!isNaN(moisture) && moisture >= 0 && moisture <= 100) {
                        moistureValue = moisture.toFixed(1) + '%';
                    }
                }
                row.insertCell(4).textContent = moistureValue;
                
                // Sıcaklık
                let tempValue = '--';
                if (item.temperature !== undefined && item.temperature !== null) {
                    const temp = parseFloat(item.temperature);
                    if (!isNaN(temp)) {
                        tempValue = temp.toFixed(1) + '°C';
                    }
                }
                row.insertCell(5).textContent = tempValue;
                
                // Timestamp
                row.insertCell(6).textContent = (item.timestamp) ? formatDateTime(item.timestamp) : '--';
            } catch (itemError) {
                console.warn('Tahmin kaydı işlenirken hata:', itemError, item);
                // Hatalı kaydı atla ve devam et
            }
        });
        
    } catch (error) {
        console.error('Tahmin geçmişi yüklenirken hata:', error);
        const tbody = document.getElementById('predictionTableBody');
        if (tbody) {
            let errorMessage = 'Veri yüklenemedi';
            if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
                errorMessage = 'Backend bağlantı hatası. Backend\'in çalıştığından emin olun.';
            } else {
                errorMessage = 'Veri yüklenemedi: ' + error.message;
            }
            tbody.innerHTML = `<tr><td colspan="7" class="loading">${errorMessage}</td></tr>`;
        }
    }
}

/**
 * İstatistikleri yükle
 */
async function loadStatistics() {
    try {
        // Sensör verilerinden istatistikler
        console.log('İstatistikler yükleniyor...');
        const sensorResponse = await fetch(`${API_BASE_URL}/api/sensor/history?limit=1000`);
        if (!sensorResponse.ok) {
            throw new Error(`Sensör verisi alınamadı: ${sensorResponse.status}`);
        }
        const sensorData = await sensorResponse.json();
        
        // Tahmin verilerinden istatistikler
        const predResponse = await fetch(`${API_BASE_URL}/api/predict/history?limit=1000`);
        if (!predResponse.ok) {
            throw new Error(`Tahmin verisi alınamadı: ${predResponse.status}`);
        }
        const predData = await predResponse.json();
        
        // İstatistikleri göster
        document.getElementById('totalRecords').textContent = sensorData.length;
        
        if (sensorData.length > 0) {
            document.getElementById('lastMoisture').textContent = sensorData[0].moisture_percent.toFixed(1) + '%';
        } else {
            document.getElementById('lastMoisture').textContent = '--';
        }
        
        if (predData.length > 0) {
            document.getElementById('lastPrediction').textContent = 
                predData[0].prediction ? 'Sulama Gerekli' : 'Gerekmez';
        } else {
            document.getElementById('lastPrediction').textContent = '--';
        }
        
    } catch (error) {
        console.error('İstatistikler yüklenirken hata:', error);
        // Varsayılan değerleri göster
        const totalRecordsEl = document.getElementById('totalRecords');
        const lastMoistureEl = document.getElementById('lastMoisture');
        const lastPredictionEl = document.getElementById('lastPrediction');
        
        if (totalRecordsEl) totalRecordsEl.textContent = '--';
        if (lastMoistureEl) lastMoistureEl.textContent = '--';
        if (lastPredictionEl) lastPredictionEl.textContent = '--';
    }
}

/**
 * Chart.js grafiğini başlat
 */
function initChart() {
    const chartElement = document.getElementById('moistureChart');
    if (!chartElement) {
        console.error('moistureChart elementi bulunamadı!');
        return;
    }
    
    const ctx = chartElement.getContext('2d');
    if (!ctx) {
        console.error('Canvas context alınamadı!');
        return;
    }
    
    moistureChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Nem Yüzdesi (%)',
                data: [],
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    title: {
                        display: true,
                        text: 'Nem (%)'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Ölçüm Sırası'
                    }
                }
            }
        }
    });
}

/**
 * Grafiği güncelle
 */
function updateChart(data) {
    if (!moistureChart) return;
    
    const labels = data.map((_, index) => `Ölçüm ${index + 1}`);
    const values = data.map(item => item.moisture_percent);
    
    moistureChart.data.labels = labels;
    moistureChart.data.datasets[0].data = values;
    moistureChart.update();
}

/**
 * Tarih/saat formatla
 */
function formatDateTime(isoString) {
    if (!isoString) return '--';
    
    try {
        const date = new Date(isoString);
        return date.toLocaleString('tr-TR', {
            year: 'numeric',
            month: '2-digit',
            day: '2-digit',
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit'
        });
    } catch (error) {
        return isoString;
    }
}

/**
 * Su maliyet hesaplama dropdown değişikliği
 */
function handlePriceSelectChange() {
    const select = document.getElementById('waterPrice');
    const customInput = document.getElementById('customPriceInput');
    const customPriceField = document.getElementById('customPrice');
    
    if (select.value === 'custom') {
        customInput.style.display = 'block';
        // Özel fiyat alanına seçilen değeri kopyala
        const selectedValue = select.options[select.selectedIndex - 1]?.value || '8';
        customPriceField.value = parseFloat(selectedValue).toFixed(1);
    } else {
        customInput.style.display = 'none';
    }
}

/**
 * Su maliyet hesapla
 */
function calculateWaterCost(event) {
    // Form submit'i engelle
    if (event) {
        event.preventDefault();
    }
    
    const priceSelect = document.getElementById('waterPrice');
    const customPriceInput = document.getElementById('customPrice');
    const volumeInput = document.getElementById('irrigationVolume');
    
    // Element kontrolü
    if (!priceSelect || !volumeInput) {
        console.error('Gerekli elementler bulunamadı!');
        return;
    }
    
    // Birim fiyatı al
    let unitPrice = 0;
    if (priceSelect.value === 'custom') {
        if (!customPriceInput) {
            console.error('customPrice elementi bulunamadı!');
            return;
        }
        unitPrice = parseFloat(customPriceInput.value);
        if (isNaN(unitPrice) || unitPrice <= 0) {
            alert('Lütfen geçerli bir özel fiyat girin!');
            customPriceInput.focus();
            return;
        }
    } else {
        unitPrice = parseFloat(priceSelect.value);
        if (isNaN(unitPrice) || unitPrice <= 0) {
            console.error('Geçersiz birim fiyat:', priceSelect.value);
            return;
        }
    }
    
    // Sulama hacmini al
    const volume = parseFloat(volumeInput.value);
    if (isNaN(volume) || volume <= 0) {
        alert('Lütfen geçerli bir sulama hacmi girin!');
        volumeInput.focus();
        return;
    }
    
    // Toplam maliyet hesapla
    const totalCost = unitPrice * volume;
    
    // Aylık tahmini (günde 1 sulama varsayımıyla)
    const monthlyEstimate = totalCost * 30;
    
    // Hesaplanan değerleri global değişkende sakla (raporlama için)
    calculatedWaterCost = {
        unitPrice: unitPrice,
        volume: volume,
        totalCost: totalCost,
        monthlyEstimate: monthlyEstimate
    };
    
    // Sonuçları göster (element kontrolü ile)
    const totalCostEl = document.getElementById('totalCost');
    const unitPriceEl = document.getElementById('unitPrice');
    const volumeUsedEl = document.getElementById('volumeUsed');
    const monthlyEstimateEl = document.getElementById('monthlyEstimate');
    
    if (totalCostEl) totalCostEl.textContent = totalCost.toFixed(2);
    if (unitPriceEl) unitPriceEl.textContent = unitPrice.toFixed(2);
    if (volumeUsedEl) volumeUsedEl.textContent = volume.toFixed(2);
    if (monthlyEstimateEl) monthlyEstimateEl.textContent = monthlyEstimate.toFixed(2);
    
    // Sonuç kartını görünür yap
    const costResult = document.getElementById('costResult');
    if (costResult) {
        costResult.style.display = 'block';
    }
    
    // Raporlama paneline de yansıt
    updateReportWithCalculatedCost();
    
    console.log('✅ Su maliyeti hesaplandı:', {
        unitPrice: unitPrice + ' TL/m³',
        volume: volume + ' m³',
        totalCost: totalCost.toFixed(2) + ' TL',
        monthlyEstimate: monthlyEstimate.toFixed(2) + ' TL'
    });
}

/**
 * Hesaplanan su maliyetini raporlama paneline yansıt
 */
function updateReportWithCalculatedCost() {
    if (calculatedWaterCost.totalCost !== null) {
        // Aktif raporu güncelle
        const reportCostElement = document.getElementById('reportCost');
        if (reportCostElement) {
            reportCostElement.textContent = calculatedWaterCost.totalCost.toFixed(2);
        }
        
        const reportWaterUsedElement = document.getElementById('reportWaterUsed');
        if (reportWaterUsedElement && calculatedWaterCost.volume !== null) {
            reportWaterUsedElement.textContent = calculatedWaterCost.volume.toFixed(2);
        }
        
        console.log('✅ Raporlama paneline su maliyeti yansıtıldı:', calculatedWaterCost);
    }
}

/**
 * Rapor yükle (günlük, haftalık, aylık)
 */
async function loadReport(period) {
    // Buton aktif durumunu güncelle
    document.querySelectorAll('.btn-period').forEach(btn => btn.classList.remove('active'));
    const periodBtn = document.getElementById(`${period}Report`);
    if (periodBtn) periodBtn.classList.add('active');
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/reports/${period}`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Rapor bilgilerini göster
        const periodNames = {
            'daily': 'Günlük',
            'weekly': 'Haftalık',
            'monthly': 'Aylık'
        };
        
        const reportPeriodEl = document.getElementById('reportPeriod');
        const reportIrrigationsEl = document.getElementById('reportIrrigations');
        if (reportPeriodEl) reportPeriodEl.textContent = periodNames[period] || period;
        if (reportIrrigationsEl) reportIrrigationsEl.textContent = data.total_irrigations || 0;
        
        // Eğer su maliyeti hesaplanmışsa, o değerleri kullan, yoksa backend'den gelen değerleri kullan
        const reportCostEl = document.getElementById('reportCost');
        const reportWaterUsedEl = document.getElementById('reportWaterUsed');
        const reportAvgMoistureEl = document.getElementById('reportAvgMoisture');
        const reportAvgTempEl = document.getElementById('reportAvgTemp');
        
        if (calculatedWaterCost.totalCost !== null) {
            if (reportCostEl) reportCostEl.textContent = calculatedWaterCost.totalCost.toFixed(2);
            // Su kullanımını da hesaplanan hacimle güncelle
            if (calculatedWaterCost.volume !== null && reportWaterUsedEl) {
                reportWaterUsedEl.textContent = calculatedWaterCost.volume.toFixed(2);
            } else if (reportWaterUsedEl) {
                reportWaterUsedEl.textContent = (data.total_water_used || 0).toFixed(2);
            }
        } else {
            if (reportWaterUsedEl) reportWaterUsedEl.textContent = (data.total_water_used || 0).toFixed(2);
            if (reportCostEl) reportCostEl.textContent = (data.total_cost || 0).toFixed(2);
        }
        
        if (reportAvgMoistureEl) reportAvgMoistureEl.textContent = (data.avg_moisture || 0).toFixed(1);
        if (reportAvgTempEl) reportAvgTempEl.textContent = (data.avg_temperature || 0).toFixed(1);
        
        console.log(`${period} rapor yüklendi:`, data);
        
    } catch (error) {
        console.error('Rapor yüklenirken hata:', error);
        const reportContent = document.getElementById('reportContent');
        if (reportContent) {
            let errorMessage = 'Rapor yüklenemedi';
            if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
                errorMessage = 'Backend bağlantı hatası. Backend\'in çalıştığından emin olun.';
            } else {
                errorMessage = 'Rapor yüklenemedi: ' + error.message;
            }
            reportContent.innerHTML = `<div class="error-message" style="padding: 20px; color: red; text-align: center;">${errorMessage}</div>`;
        } else {
            alert('Rapor yüklenemedi. Backend çalışıyor mu kontrol edin.');
        }
    }
}


/**
 * Türkçe karakterleri jsPDF için uygun formata çevir
 */
function encodeTurkishText(text) {
    // Türkçe karakterleri ASCII karşılıklarına çevir
    const turkishChars = {
        'ı': 'i', 'İ': 'I', 'ğ': 'g', 'Ğ': 'G',
        'ü': 'u', 'Ü': 'U', 'ş': 's', 'Ş': 'S',
        'ö': 'o', 'Ö': 'O', 'ç': 'c', 'Ç': 'C'
    };
    
    return text.split('').map(char => turkishChars[char] || char).join('');
}

/**
 * PDF indir
 */
async function downloadPDF() {
    try {
        // Aktif raporu al
        const activeBtn = document.querySelector('.btn-period.active');
        if (!activeBtn) {
            alert('Lütfen önce bir rapor seçin (Günlük, Haftalık veya Aylık).');
            return;
        }
        const activePeriod = activeBtn.id.replace('Report', '');
        const response = await fetch(`${API_BASE_URL}/api/reports/${activePeriod}`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // jsPDF ile PDF oluştur
        const { jsPDF } = window.jspdf;
        const doc = new jsPDF();
        
        // Başlık
        doc.setFontSize(18);
        doc.text(encodeTurkishText('Akilli Bahce Sulama Sistemi - Rapor'), 20, 20);
        
        // Dönem bilgisi
        doc.setFontSize(12);
        const periodNames = {
            'daily': 'Gunluk',
            'weekly': 'Haftalik',
            'monthly': 'Aylik'
        };
        doc.text(encodeTurkishText(`Donem: ${periodNames[activePeriod]}`), 20, 35);
        
        // Tarih aralığı - Türkçe karakterleri kaldır
        const startDate = new Date(data.start_date).toLocaleDateString('tr-TR', {
            day: '2-digit',
            month: '2-digit',
            year: 'numeric'
        });
        const endDate = new Date(data.end_date).toLocaleDateString('tr-TR', {
            day: '2-digit',
            month: '2-digit',
            year: 'numeric'
        });
        doc.text(encodeTurkishText(`Tarih: ${startDate} - ${endDate}`), 20, 45);
        
        // Rapor verileri
        let yPos = 60;
        doc.setFontSize(11);
        doc.text(encodeTurkishText(`Toplam Sulama: ${data.total_irrigations}`), 20, yPos);
        yPos += 10;
        
        // Su kullanımı ve maliyet - hesaplanan değer varsa onu kullan
        const waterUsed = calculatedWaterCost.volume !== null ? calculatedWaterCost.volume : data.total_water_used;
        const totalCost = calculatedWaterCost.totalCost !== null ? calculatedWaterCost.totalCost : data.total_cost;
        
        doc.text(encodeTurkishText(`Su Kullanim: ${waterUsed.toFixed(2)} m3`), 20, yPos);
        yPos += 10;
        doc.text(encodeTurkishText(`Toplam Maliyet: ${totalCost.toFixed(2)} TL`), 20, yPos);
        yPos += 10;
        
        // Eğer hesaplanan değer varsa, birim fiyat bilgisini de ekle
        if (calculatedWaterCost.unitPrice !== null) {
            doc.text(encodeTurkishText(`Birim Fiyat: ${calculatedWaterCost.unitPrice.toFixed(2)} TL/m3`), 20, yPos);
            yPos += 10;
        }
        
        doc.text(encodeTurkishText(`Ortalama Nem: ${data.avg_moisture.toFixed(1)}%`), 20, yPos);
        yPos += 10;
        doc.text(encodeTurkishText(`Ortalama Sicaklik: ${data.avg_temperature.toFixed(1)} C`), 20, yPos);
        
        // PDF'i indir
        const fileName = `sulama_raporu_${activePeriod}_${new Date().toISOString().split('T')[0]}.pdf`;
        doc.save(fileName);
        
        console.log('PDF indirildi:', fileName);
        
    } catch (error) {
        console.error('PDF oluşturulurken hata:', error);
        let errorMessage = 'PDF oluşturulamadı';
        if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
            errorMessage = 'Backend bağlantı hatası. Backend\'in çalıştığından emin olun.';
        } else if (error.message.includes('jsPDF') || typeof window.jspdf === 'undefined') {
            errorMessage = 'PDF oluşturulamadı. jsPDF kütüphanesi yüklü mü kontrol edin.';
        } else {
            errorMessage = 'PDF oluşturulamadı: ' + error.message;
        }
        alert(errorMessage);
    }
}

