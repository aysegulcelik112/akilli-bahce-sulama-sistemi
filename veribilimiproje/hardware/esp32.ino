/*
 * Akıllı Bahçe Sulama Sistemi - ESP32 Donanım Kodu
 * 
 * Bu kod ESP32 mikrodenetleyicisi için yazılmıştır.
 * Toprak nem sensöründen veri okur, backend'e gönderir ve
 * backend'den gelen tahmine göre sulama pompasını kontrol eder.
 * 
 * Bağlantılar:
 * - Toprak Nem Sensörü: GPIO 34 (ADC1_CH6)
 * - Su Pompası Rele: GPIO 8
 * - LED Yeşil: GPIO 4
 * - LED Sarı: GPIO 5
 * - LED Kırmızı: GPIO 18
 */

#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

// WiFi Ayarları - Bu değerleri kendi ağınıza göre değiştirin
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// Backend API URL - Kendi sunucu adresinizi girin
const char* backendUrl = "http://192.168.1.100:8000";

// Pin Tanımlamaları
const int SOIL_MOISTURE_PIN = 34;  // ADC pin
const int PUMP_RELAY_PIN = 8;      // Pompa kontrolü (Relay)
const int LED_GREEN_PIN = 4;       // Nem yeterli
const int LED_YELLOW_PIN = 5;      // Tahmin bekleniyor
const int LED_RED_PIN = 18;        // Sulama gerekli

// ADC Ayarları
const int ADC_MAX_VALUE = 4095;    // ESP32 ADC maksimum değeri (12-bit)
const int READ_INTERVAL = 30000;   // 30 saniyede bir okuma yap

// Durum Değişkenleri
unsigned long lastReadTime = 0;
int lastMoisturePercent = 0;
bool pumpStatus = false;
String deviceId = "ESP32_001";     // Cihaz kimliği

void setup() {
  // Seri haberleşmeyi başlat
  Serial.begin(115200);
  delay(1000);
  
  Serial.println("Akıllı Bahçe Sulama Sistemi Başlatılıyor...");
  
  // Pin modlarını ayarla
  pinMode(SOIL_MOISTURE_PIN, INPUT);
  pinMode(PUMP_RELAY_PIN, OUTPUT);
  pinMode(LED_GREEN_PIN, OUTPUT);
  pinMode(LED_YELLOW_PIN, OUTPUT);
  pinMode(LED_RED_PIN, OUTPUT);
  
  // Başlangıçta tüm LED'leri ve pompayı kapat
  digitalWrite(PUMP_RELAY_PIN, LOW);
  digitalWrite(LED_GREEN_PIN, LOW);
  digitalWrite(LED_YELLOW_PIN, LOW);
  digitalWrite(LED_RED_PIN, LOW);
  
  // WiFi'ye bağlan
  connectToWiFi();
  
  Serial.println("Sistem hazır!");
}

void loop() {
  // WiFi bağlantısını kontrol et
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi bağlantısı kesildi, yeniden bağlanılıyor...");
    connectToWiFi();
  }
  
  // Belirli aralıklarla sensör okuma yap
  unsigned long currentTime = millis();
  if (currentTime - lastReadTime >= READ_INTERVAL) {
    lastReadTime = currentTime;
    
    // Toprak nemini oku
    int moisturePercent = readSoilMoisture();
    lastMoisturePercent = moisturePercent;
    
    Serial.print("Nem Yüzdesi: ");
    Serial.print(moisturePercent);
    Serial.println("%");
    
    // Backend'e veri gönder ve tahmin al
    sendSensorData(moisturePercent);
    
    // Backend'den kontrol komutu al
    getControlCommand();
  }
  
  delay(1000); // 1 saniye bekle
}

/**
 * Toprak nem sensöründen veri okur ve yüzdeye çevirir
 * @return Nem yüzdesi (0-100)
 */
int readSoilMoisture() {
  // Ham ADC değerini oku
  int rawValue = analogRead(SOIL_MOISTURE_PIN);
  
  // Yüzdeye çevir (kuru toprak = yüksek değer, nemli toprak = düşük değer)
  // Bu formül sensör tipine göre ayarlanabilir
  int moisturePercent = map(rawValue, 0, ADC_MAX_VALUE, 100, 0);
  
  // Sınırları kontrol et
  moisturePercent = constrain(moisturePercent, 0, 100);
  
  Serial.print("Ham ADC Değeri: ");
  Serial.println(rawValue);
  
  return moisturePercent;
}

/**
 * WiFi'ye bağlanır
 */
void connectToWiFi() {
  Serial.print("WiFi'ye bağlanılıyor: ");
  Serial.println(ssid);
  
  WiFi.begin(ssid, password);
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 20) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("");
    Serial.println("WiFi bağlantısı başarılı!");
    Serial.print("IP Adresi: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("");
    Serial.println("WiFi bağlantısı başarısız!");
  }
}

/**
 * Sensör verisini backend'e gönderir
 * @param moisturePercent Nem yüzdesi
 */
void sendSensorData(int moisturePercent) {
  // Sarı LED'i yak (veri gönderiliyor)
  digitalWrite(LED_YELLOW_PIN, HIGH);
  
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    
    // API endpoint'i
    String url = String(backendUrl) + "/api/sensor";
    
    http.begin(url);
    http.addHeader("Content-Type", "application/json");
    
    // JSON verisi oluştur
    DynamicJsonDocument doc(1024);
    doc["device_id"] = deviceId;
    doc["moisture_percent"] = moisturePercent;
    doc["raw_value"] = analogRead(SOIL_MOISTURE_PIN);
    doc["timestamp"] = millis() / 1000; // Unix timestamp (yaklaşık)
    
    String jsonString;
    serializeJson(doc, jsonString);
    
    Serial.print("Backend'e gönderiliyor: ");
    Serial.println(jsonString);
    
    // POST isteği gönder
    int httpResponseCode = http.POST(jsonString);
    
    if (httpResponseCode > 0) {
      Serial.print("HTTP Yanıt Kodu: ");
      Serial.println(httpResponseCode);
      
      String response = http.getString();
      Serial.println("Yanıt: " + response);
    } else {
      Serial.print("Hata: ");
      Serial.println(httpResponseCode);
    }
    
    http.end();
  }
  
  // Sarı LED'i söndür
  digitalWrite(LED_YELLOW_PIN, LOW);
}

/**
 * Backend'den kontrol komutu alır ve pompayı kontrol eder
 */
void getControlCommand() {
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    
    // API endpoint'i
    String url = String(backendUrl) + "/api/control?device_id=" + deviceId;
    
    http.begin(url);
    
    // GET isteği gönder
    int httpResponseCode = http.GET();
    
    if (httpResponseCode > 0) {
      String response = http.getString();
      Serial.println("Kontrol Yanıtı: " + response);
      
      // JSON yanıtını parse et
      DynamicJsonDocument doc(1024);
      deserializeJson(doc, response);
      
      bool shouldIrrigate = doc["should_irrigate"] | false;
      String status = doc["status"] | "unknown";
      
      // Pompa durumunu güncelle
      controlPump(shouldIrrigate);
      
      // LED durumunu güncelle
      updateLEDStatus(status);
      
    } else {
      Serial.print("Kontrol komutu alınamadı: ");
      Serial.println(httpResponseCode);
    }
    
    http.end();
  }
}

/**
 * Pompayı açar veya kapatır
 * @param shouldIrrigate true ise pompa açılır, false ise kapatılır
 */
void controlPump(bool shouldIrrigate) {
  if (shouldIrrigate && !pumpStatus) {
    digitalWrite(PUMP_RELAY_PIN, HIGH);
    pumpStatus = true;
    Serial.println("Pompa AÇILDI");
  } else if (!shouldIrrigate && pumpStatus) {
    digitalWrite(PUMP_RELAY_PIN, LOW);
    pumpStatus = false;
    Serial.println("Pompa KAPATILDI");
  }
}

/**
 * LED durumunu günceller
 * @param status Durum: "sufficient", "irrigate", "waiting"
 */
void updateLEDStatus(String status) {
  // Tüm LED'leri kapat
  digitalWrite(LED_GREEN_PIN, LOW);
  digitalWrite(LED_YELLOW_PIN, LOW);
  digitalWrite(LED_RED_PIN, LOW);
  
  // Duruma göre LED yak
  if (status == "sufficient") {
    digitalWrite(LED_GREEN_PIN, HIGH);
    Serial.println("LED: YEŞİL (Nem yeterli)");
  } else if (status == "irrigate") {
    digitalWrite(LED_RED_PIN, HIGH);
    Serial.println("LED: KIRMIZI (Sulama gerekli)");
  } else if (status == "waiting") {
    digitalWrite(LED_YELLOW_PIN, HIGH);
    Serial.println("LED: SARI (Tahmin bekleniyor)");
  }
}




