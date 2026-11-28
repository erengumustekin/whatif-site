> Claude Akademi 2 projesi

# What if Sitesi

"What if" YouTube Shorts serisinin tanıtım sitesi. Tek işi abone kazandırmak: ziyaretçi kanalı birkaç saniyede tanır, bir videoya tıklar, video YouTube'da (telefonda YouTube uygulamasında) What if kanalında açılır ve abone olur. Kitle ABD'li izleyiciler, site İngilizce. Ne inşa ettiğimiz `BRIEF.md` dosyasında.

**Durum:** Site GitHub Pages'te yayında: https://erengumustekin.github.io/whatif-site/ (P3). Kanal adresi ve 11 bölümün video linkleri bağlı. `main` dalına her push siteyi yaklaşık bir dakikada günceller.

## Stack

- Statik site: tek `index.html` (HTML, CSS, az JavaScript). Paket kurulumu yok.
- `build.py` bölüm klasörlerini tarar, `bolumler.json` ve `kapaklar/NN.jpg` üretir. Site listeyi bu dosyadan okur, elle yazılmaz.
- Videolar sitede oynatılmaz. Her kart YouTube linkidir (telefonda YouTube uygulaması açılır).
- Tıklama sayacı: şimdilik `track()` sadece tarayıcı konsoluna yazar. Servis deploy aşamasında seçilecek.
- Fikir formu sunucu istemez: soruyu panoya kopyalar ve son videoyu YouTube'da açar, ziyaretçi yorum olarak yapıştırır.

## Yeni bölüm çıkınca

1. Bölümün `yayin.json` dosyasına video linkini ekle: `"youtube_url": "https://www.youtube.com/shorts/..."`.
2. Bu klasörde `python build.py` çalıştır. Liste, kapak ve sayı kendiliğinden güncellenir.

Ayarlar `site.json` içinde: `kanal_url` (Subscribe butonu), `kaynaklar` (taranan klasörler), `kapak_saniye` (kapağı videodan alınan bölümlerde hangi saniyenin karesi alınacak, varsayılan 2.5).

## Çalışma şekli

| Sayfa | İş |
|---|---|
| Ana sayfa | Kanca soru, son video, büyük Subscribe butonu |
| Bölümler | Yayındaki videolar. Kaynak: `Projeler/Icerik_Kokpiti/fikirler.json` içindeki Yayında kayıtları |
| Hakkında | "A new What If every day." |
| Fikir öner | Tek alanlı form, sıradaki What if sorusu |

Başarı ölçüsü: Subscribe tıklaması. İlk hedef 30 günde 100 tıklama.

## Yayın

GitHub Pages, `main` dalının kök klasörünü yayınlar. Derleme adımı yok: `python build.py` yerelde çalıştırılır, çıkan `bolumler.json` ve `kapaklar/` commit edilir. `.nojekyll` dosyası GitHub'ın dosyaları işlemeden olduğu gibi yayınlamasını sağlar. Depo herkese açık, o yüzden buraya sır yazılmaz.

## Environment Setup

İlk sürüm anahtar istemez. Gerekecek değerler `.env.example` dosyasında listeli; gerçek değerler `_knowledge/credentials/master.env` içinde durur, buraya yazılmaz.

Yerelde açmak için (çift tıklayınca `bolumler.json` okunamaz, sunucu gerekir): bu klasörde `python -m http.server 8766 --bind 127.0.0.1`, sonra tarayıcıda `http://127.0.0.1:8766`.

## Bağımlılık

Site için yok. `build.py` standart kütüphane kullanır; kapak için video hattında zaten kurulu olan `imageio_ffmpeg` varsa onu kullanır, yoksa kapağı atlar. Bir derleme aracı ya da kütüphane eklenirse `package.json` + `package-lock.json` (kesin sürümle) eklenir.
