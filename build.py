"""Bolum klasorlerinden bolumler.json ve kucuk kapak resimleri uretir.

    python build.py

Kaynak: site.json > kaynaklar. Her bolum klasorunde yayin.json (zorunlu) ve metin.json (varsa) okunur.
Cikti: bolumler.json ve kapaklar/<NN>.jpg. Site listeyi bu dosyadan okur, elle yazilmaz.
Sadece standart kutuphane; kapak icin video hattinin kullandigi imageio_ffmpeg varsa kullanilir.
"""
import glob, json, os, re, subprocess, sys

KOK = os.path.dirname(os.path.abspath(__file__))
SITE = json.load(open(os.path.join(KOK, "site.json"), encoding="utf-8"))
KAPAK_DIR = os.path.join(KOK, "kapaklar")
ATLA = ("🔔", "💬", "#", "subscribe")


def oku(yol):
    return json.load(open(yol, encoding="utf-8")) if os.path.exists(yol) else {}


def klasorler():
    for k in SITE["kaynaklar"]:
        if "klasor" in k:
            yield os.path.normpath(os.path.join(KOK, k["klasor"])), k.get("bolum")
        else:
            for d in sorted(glob.glob(os.path.join(KOK, k["desen"]))):
                if os.path.isdir(d):
                    yield os.path.normpath(d), None


def ozet(aciklama, baslik):
    """YouTube aciklamasindan baslik, CTA ve hashtag disindaki ilk paragraf."""
    out = []
    for satir in (s.strip() for s in aciklama.splitlines()):
        if not satir:
            if out: break
            continue
        if satir.lower().startswith(ATLA) or "👇" in satir: break
        if satir.rstrip(" ?!").lower() == baslik.rstrip(" ?!").lower(): continue
        out.append(satir)
    return " ".join(out)


def video_bul(d):
    c = os.path.join(d, "cikti")
    mp4 = [f for f in glob.glob(os.path.join(c, "*.mp4")) if "16x9" not in f and "onizleme" not in f]
    return sorted(mp4, key=lambda f: ("9x16" not in f, f))[0] if mp4 else None


def kapak_uret(d, no):
    hedef = os.path.join(KAPAK_DIR, f"{no:02d}.jpg")
    kaynak = os.path.join(d, "cikti", "kapak_9x16.jpg")
    video = None if os.path.exists(kaynak) else video_bul(d)
    girdi = kaynak if os.path.exists(kaynak) else video
    if not girdi: return None
    if os.path.exists(hedef) and os.path.getmtime(hedef) >= os.path.getmtime(girdi):
        return f"kapaklar/{no:02d}.jpg"
    try:
        import imageio_ffmpeg
        ff = imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        print(f"  ! B{no:02d}: imageio_ffmpeg yok, kapak atlandi"); return None
    os.makedirs(KAPAK_DIR, exist_ok=True)
    arg = [ff, "-y", "-loglevel", "error"] + (["-ss", str(SITE.get("kapak_saniye", {}).get(str(no), 2.5))] if video else []) + [
        "-i", girdi, "-frames:v", "1", "-vf", "scale=360:-2", "-q:v", "4", hedef]
    r = subprocess.run(arg, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"  ! B{no:02d}: kapak uretilemedi: {r.stderr.strip()[:120]}"); return None
    return f"kapaklar/{no:02d}.jpg"


def main():
    kanal = SITE.get("kanal_url")
    bolumler, eksik_link = [], []
    for d, sabit_no in klasorler():
        y = oku(os.path.join(d, "yayin.json"))
        if not y:
            print(f"  - {os.path.basename(d)}: yayin.json yok, atlandi"); continue
        m = oku(os.path.join(d, "metin.json"))
        no = sabit_no or int(re.match(r"(\d+)", os.path.basename(d)).group(1))
        ilk = y.get("yt_aciklama", "").strip().splitlines()[0] if y.get("yt_aciklama") else ""
        baslik = y.get("baslik") or m.get("baslik") or ilk
        sade = re.sub(r"\s*[^\w\s?!.,'’-]+\s*$", "", baslik).strip()   # sondaki emoji
        url = y.get("youtube_url")
        if not url: eksik_link.append(no)
        bolumler.append({
            "no": no,
            "baslik": sade,
            "emoji": baslik[len(sade):].strip(),
            "ozet": ozet(y.get("yt_aciklama", ""), sade),
            "sure": m.get("sure"),
            "url": url,
            "kapak": kapak_uret(d, no),
        })
    bolumler.sort(key=lambda b: b["no"], reverse=True)
    veri = {"kanal_url": kanal, "bolumler": bolumler}
    json.dump(veri, open(os.path.join(KOK, "bolumler.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"bolumler.json: {len(bolumler)} bolum ({', '.join(str(b['no']) for b in bolumler)})")
    print(f"kapak: {sum(1 for b in bolumler if b['kapak'])}/{len(bolumler)}")
    if not kanal: print("UYARI: site.json > kanal_url bos. Subscribe butonu kanal adresi gelene kadar calismaz.")
    if eksik_link: print(f"UYARI: youtube_url olmayan bolumler: {sorted(eksik_link)} (karta tiklaninca kanala gider)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
