# 🍅 Modern Pomodoro Timer

Modern Pomodoro, Python ve Tkinter kullanılarak geliştirilmiş, şık koyu tema arayüzüne sahip, üretkenlik odaklı bir zamanlayıcı uygulamasıdır.

## ✨ Özellikler

- **Modern Koyu Arayüz**: Göz yormayan, şık renk paleti (Notion / Linear tarzı modern tasarım).
- **Esnek Modlar**: Odaklanma, Kısa Mola ve Uzun Mola modları arasında hızlı geçiş.
- **İlerleme Çubuğu ve Geri Sayım**: Anlık ilerleme takibi ve dinamik pencere başlığı güncellemeleri.
- **Görev Yönetimi**: Seans boyunca odaklanılacak görevleri ekleme ve çift tıklayarak tamamlandı olarak işaretleme.
- **Özelleştirilebilir Ayarlar**: Çalışma süreleri, mola süreleri ve uzun mola döngü aralığını kişiselleştirme.
- **Sesli & Görsel Bildirimler**: Oturum tamamlandığında bip sesleri ve uyarı pencereleri.

## 📂 Proje Yapısı

- `pomodoro_engine.py`: Zamanlayıcı durum makinesi (state machine), süreler, döngüler ve callback mantığını barındıran motor.
- `main.py`: Tkinter tabanlı grafiksel kullanıcı arayüzü, görev yönetimi ve ayarlar penceresi.

## 🚀 Kurulum ve Çalıştırma

Projede harici bir Python kütüphanesi gerekmez; Python standart kütüphanesinde yer alan `tkinter` ve `winsound` modüllerini kullanır.

1. Python'un (3.8 veya üzeri) sisteminizde kurulu olduğundan emin olun.
2. Proje klasörüne gidin:
   ```bash
   cd C:\Users\Efe Musaoğlu\Desktop\modern-pomodoro
   ```
3. Uygulamayı başlatın:
   ```bash
   python main.py
   ```
