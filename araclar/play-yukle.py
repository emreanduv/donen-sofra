#!/usr/bin/env python3
"""Google Play'e imzalı AAB yükler (Google Play Developer API, edits). Mr. Anduv! ortak betiği (G141).

Kaynak: emreanduv/emreanduv-tamga-yolu ortak/play/play-yukle.py (birebir kopyalanır).
Giriş anahtarsız: GitHub OIDC -> Workload Identity -> mranduv-play-yayin (hesap düzeyinde yayın izni).

Kullanım: play-yukle.py <aab|--deneme> [kanal] [sürüm adı]
Ortam: PAKET (zorunlu), KANAL (otomatik | production | beta | alpha | internal | <özel kanal>)
- otomatik: üretimde yayımlanmış sürüm varsa production; yoksa en büyük yayımlanmış sürüm kodunu taşıyan test kanalı
  (kapalı test önce), hiçbiri yoksa internal. Yani ürünün "en ileri kanalı" (G135). Taslak sürüm hiçbir kanalda
  sayılmaz: üretimde yalnız taslağı olan ürün oyunculara açılmaz.
- Yenilikler: store/play-yenilikler/{tr,en-US}.txt, yoksa store/appstore-metadata/<dil>/release_notes.txt
  ("1.2.3:" başlık satırı atılır, Play sınırı 500).
- İncelemedeki sürüme dokunulmaz (ERROR_IF_IN_REVIEW). Gönderilemeyen her sürüm, "zaten incelemede" yanıtı dahil,
  kırmızı biter: Play'e yeni sürüm gitmemiştir.
- Aynı kod o kanalda zaten yayındaysa yüklenmez, iş yeşil biter. Kod daha küçükse ya da aynı kod yalnız taslaktaysa
  (yayımlanmamışsa) kırmızı biter.
"""
import json, os, sys, pathlib
import requests, google.auth
from google.oauth2 import service_account
from google.auth.transport.requests import Request

API = "https://androidpublisher.googleapis.com/androidpublisher/v3/applications"
UP = "https://androidpublisher.googleapis.com/upload/androidpublisher/v3/applications"
KOK = pathlib.Path(os.environ.get("GITHUB_WORKSPACE") or pathlib.Path(__file__).resolve().parent.parent)


def notlar():
    out = []
    for dil, adaylar in (("tr-TR", ["store/play-yenilikler/tr.txt", "store/appstore-metadata/tr/release_notes.txt"]),
                         ("en-US", ["store/play-yenilikler/en-US.txt", "store/appstore-metadata/en-US/release_notes.txt"])):
        for a in adaylar:
            p = KOK / a
            if not p.exists():
                continue
            satir = p.read_text(encoding="utf-8").strip().splitlines()
            if satir and satir[0].rstrip().endswith(":"):
                satir = satir[1:]
            metin = "\n".join(satir).strip()
            if len(metin) > 500:
                kes = metin[:500].rsplit("\n", 1)[0]
                metin = kes if kes else metin[:497] + "..."
            if metin:
                out.append({"language": dil, "text": metin})
                break
    return out


def ozet(m):
    print(m)
    with open(os.environ.get("GITHUB_STEP_SUMMARY", os.devnull), "a") as f:
        f.write(m + "\n")


def main():
    deneme = sys.argv[1] == "--deneme"
    aab = None if deneme else sys.argv[1]
    kanal = (sys.argv[2] if len(sys.argv) > 2 else "") or os.environ.get("KANAL") or "otomatik"
    surum = sys.argv[3] if len(sys.argv) > 3 else ""
    paket = os.environ["PAKET"]
    kapsam = ["https://www.googleapis.com/auth/androidpublisher"]
    if os.environ.get("PLAY_SERVICE_ACCOUNT_JSON"):
        kimlik = service_account.Credentials.from_service_account_info(json.loads(os.environ["PLAY_SERVICE_ACCOUNT_JSON"]), scopes=kapsam)
    else:
        kimlik, _ = google.auth.default(scopes=kapsam)
    kimlik.refresh(Request())
    s = requests.Session()
    s.headers["Authorization"] = f"Bearer {kimlik.token}"

    def kontrol(r, ne):
        if r.status_code >= 300:
            print(f"::error::{ne}: {r.status_code} {r.text[:800]}")
            sys.exit(1)
        return r.json() if r.text else {}

    duzen = kontrol(s.post(f"{API}/{paket}/edits"), f"{paket}: düzenleme açılamadı")["id"]
    E = f"{API}/{paket}/edits/{duzen}"
    kanallar = kontrol(s.get(f"{E}/tracks"), "Kanallar okunamadı").get("tracks", [])
    en_buyuk, yayimlanan = {}, {}   # yayimlanan: taslaklar sayılmaz, kanal seçimi yalnız buna bakar
    for t in kanallar:
        kodlar = [int(k) for rel in t.get("releases", []) for k in rel.get("versionCodes", [])]
        en_buyuk[t["track"]] = max(kodlar, default=0)
        yayimlanan[t["track"]] = max((int(k) for rel in t.get("releases", []) if rel.get("status") in ("completed", "inProgress", "halted")
                                      for k in rel.get("versionCodes", [])), default=0)
    for t in kanallar:
        for rel in t.get("releases", []):
            print(f"  {t['track']:>12}: {rel.get('name')} kod {rel.get('versionCodes')} {rel.get('status')}")
    if kanal == "otomatik":
        if yayimlanan.get("production"):
            kanal = "production"
        else:
            testler = {k: v for k, v in yayimlanan.items() if v and k != "internal"}
            kanal = max(testler, key=lambda k: (testler[k], k != "alpha")) if testler else "internal"
    eski = en_buyuk.get(kanal, 0)
    print(f"Hedef kanal: {kanal} (orada en büyük kod {eski})")
    if deneme:
        s.delete(E)
        return

    with open(aab, "rb") as f:
        r = s.post(f"{UP}/{paket}/edits/{duzen}/bundles?uploadType=media", data=f,
                   headers={"Content-Type": "application/octet-stream"}, timeout=1200)
    kod = int(kontrol(r, "AAB yüklenemedi (imzalı mı, yükleme anahtarı Play'deki ile aynı mı?)")["versionCode"])
    if kod <= eski:
        s.delete(E)
        yayinda = {int(k) for t in kanallar if t["track"] == kanal for rel in t.get("releases", [])
                   if rel.get("status") in ("completed", "inProgress") for k in rel.get("versionCodes", [])}
        if kod == eski and kod in yayinda:
            print(f"::warning::Kod {kod} '{kanal}' kanalında zaten yayında; yeniden gönderilmedi.")
            return
        neden = f"kanaldaki en büyük kod {eski}, bu paket daha eski" if kod < eski else "aynı kod kanalda ama yayında değil (taslak ya da durdurulmuş)"
        print(f"::error::Kod {kod} '{kanal}' kanalına gönderilmedi: {neden}.")
        sys.exit(1)
    kayit = {"name": f"{surum} ({kod})" if surum else str(kod), "versionCodes": [str(kod)], "status": "completed"}
    n = notlar()
    if n:
        kayit["releaseNotes"] = n
    kontrol(s.put(f"{E}/tracks/{kanal}", json={"track": kanal, "releases": [kayit]}), "Kanal güncellenemedi")
    r = s.post(f"{E}:commit", params={"changesInReviewBehavior": "ERROR_IF_IN_REVIEW"})
    if r.status_code >= 300:
        print(f"::error::Gönderilemedi: {r.status_code} {r.text[:800]}")
        if "already have changes in review" in r.text or "CHANGES_ALREADY_IN_REVIEW" in r.text:
            print("::error::Bu uygulamanın bir sürümü zaten incelemede; ona dokunulmadı. Onay gelince bu iş akışını yeniden çalıştır.")
        s.delete(E)
        sys.exit(1)
    ozet(f"Google Play `{kanal}`: **{paket} {surum} ({kod})** incelemeye gönderildi.")


if __name__ == "__main__":
    main()
