#!/usr/bin/env python3
"""App Store Connect yardımcıları (Dönen Sofra).
prepare : Bundle ID'yi kaydeder (yoksa), takım kimliğini bulur, uygulama kaydını kontrol eder.
testers : Dahili test grubunu kurar ve dahili testçileri ekler (ekip üyesi değilse davet eder).
"""
import os, sys, time, json, jwt, requests

API = "https://api.appstoreconnect.apple.com/v1"
ISSUER = os.environ["ASC_ISSUER_ID"]
BUNDLE = os.environ.get("BUNDLE_ID", "com.anduv.donensofra")
KDIR = os.path.expanduser("~/.appstoreconnect/private_keys")
KEY = open(os.path.join(KDIR, "key.p8")).read()
KEY_ID = os.environ.get("ASC_KEY_ID", "")
INTERNAL = [e.strip() for e in os.environ.get("INTERNAL_TESTERS", "").split(",") if e.strip()]
NAMES = {"emreanduv@hotmail.com": ("Emre", "Anduv")}

def tok():
    now = int(time.time())
    return jwt.encode({"iss": ISSUER, "iat": now, "exp": now + 1100, "aud": "appstoreconnect-v1"},
                      KEY, algorithm="ES256", headers={"kid": KEY_ID, "typ": "JWT"})

def call(method, path, body=None, ok=(200, 201, 204)):
    r = requests.request(method, API + path, json=body,
                         headers={"Authorization": f"Bearer {tok()}", "Content-Type": "application/json"}, timeout=60)
    if r.status_code not in ok:
        raise RuntimeError(f"{method} {path} -> {r.status_code}: {r.text[:600]}")
    return r.json() if r.text else {}

def gh_env(k, v):
    p = os.environ.get("GITHUB_ENV")
    if p:
        with open(p, "a") as f: f.write(f"{k}={v}\n")

def app_id():
    d = call("GET", f"/apps?filter[bundleId]={BUNDLE}")["data"]
    return d[0]["id"] if d else None

def detect():
    global KEY_ID
    for kid in [k.strip() for k in os.environ.get("ASC_KEY_CANDIDATES", "").split(",") if k.strip()]:
        KEY_ID = kid
        try:
            call("GET", "/apps?limit=1")
        except Exception as e:
            print(f"{kid}: olmadı ({str(e)[:80]})"); continue
        import shutil; shutil.copy(os.path.join(KDIR, "key.p8"), os.path.join(KDIR, f"AuthKey_{kid}.p8"))
        gh_env("ASC_KEY_ID", kid); print(f"Anahtar bulundu: {kid}"); return
    print("::error::ASC_KEY_P8 bu anahtarların hiçbiriyle eşleşmedi."); sys.exit(1)

def prepare():
    d = call("GET", f"/bundleIds?filter[identifier]={BUNDLE}")["data"]
    d = [b for b in d if b["attributes"]["identifier"] == BUNDLE]
    if d:
        seed = d[0]["attributes"]["seedId"]; print(f"Bundle ID mevcut: {BUNDLE}")
    else:
        b = call("POST", "/bundleIds", {"data": {"type": "bundleIds", "attributes": {
            "identifier": BUNDLE, "name": "Donen Sofra", "platform": "IOS"}}})
        seed = b["data"]["attributes"]["seedId"]; print(f"Bundle ID kaydedildi: {BUNDLE}")
    team = os.environ.get("APPLE_TEAM_ID") or seed
    gh_env("TEAM_ID", team); print(f"Takım: {team}")
    if not app_id():
        print(f"::error::App Store Connect'te {BUNDLE} için uygulama kaydı yok. "
              "App Store Connect > Uygulamalar > + > Yeni Uygulama: ad 'Dönen Sofra', Bundle ID "
              f"{BUNDLE}, SKU donensofra. Sonra bu iş akışını yeniden çalıştırın.")
        sys.exit(1)
    print("Uygulama kaydı mevcut.")

def testers():
    aid = app_id()
    groups = call("GET", f"/apps/{aid}/betaGroups?limit=50")["data"]
    g = next((x for x in groups if x["attributes"].get("isInternalGroup")), None)
    if not g:
        g = call("POST", "/betaGroups", {"data": {"type": "betaGroups",
            "attributes": {"name": "Mr. Anduv! İç Test", "isInternalGroup": True, "hasAccessToAllBuilds": True},
            "relationships": {"app": {"data": {"type": "apps", "id": aid}}}}})["data"]
        print("Dahili test grubu oluşturuldu.")
    gid = g["id"]
    have = {t["attributes"].get("email", "").lower() for t in call("GET", f"/betaGroups/{gid}/betaTesters?limit=200")["data"]}
    for em in INTERNAL:
        if em.lower() in have:
            print(f"✓ {em} zaten dahili testçi."); continue
        users = call("GET", f"/users?filter[username]={em}")["data"]
        if not users:
            inv = call("GET", f"/userInvitations?filter[email]={em}")["data"]
            if inv:
                print(f"… {em} ekibe davet edilmiş, daveti kabul etmesi bekleniyor."); continue
            fn, ln = NAMES.get(em, (em.split("@")[0], "Test"))
            call("POST", "/userInvitations", {"data": {"type": "userInvitations", "attributes": {
                "email": em, "firstName": fn, "lastName": ln, "roles": ["DEVELOPER"],
                "allAppsVisible": False, "provisioningAllowed": False},
                "relationships": {"visibleApps": {"data": [{"type": "apps", "id": aid}]}}}})
            print(f"✉ {em} App Store Connect ekibine davet edildi (yalnızca bu uygulamayı görür). "
                  "Davet kabul edilince iş akışını yeniden çalıştırın; dahili testçi olarak eklenecek."); continue
        u = users[0]["attributes"]
        ok = False
        for attempt in range(2):
            t = call("GET", f"/betaTesters?filter[email]={em}")["data"]
            tries = []
            if t:
                tries.append(lambda: call("POST", f"/betaGroups/{gid}/relationships/betaTesters", {"data": [{"type": "betaTesters", "id": t[0]["id"]}]}))
            tries.append(lambda: call("POST", "/betaTesters", {"data": {"type": "betaTesters", "attributes": {
                "email": em, "firstName": u.get("firstName") or em.split("@")[0], "lastName": u.get("lastName") or "Test"},
                "relationships": {"betaGroups": {"data": [{"type": "betaGroups", "id": gid}]}}}}))
            for f in tries:
                try:
                    f(); ok = True; break
                except Exception as e:
                    print(f"  deneme: {str(e)[:160]}")
            if ok: break
            wait_build(aid)
        print(f"✓ {em} dahili testçi olarak eklendi." if ok else f"::warning::{em} eklenemedi, bir sonraki çalıştırmada tekrar denenecek.")

def wait_build(aid):
    print("Derlemenin işlenmesi bekleniyor…")
    for _ in range(40):
        b = call("GET", f"/builds?filter[app]={aid}&sort=-uploadedDate&limit=1")["data"]
        if b and b[0]["attributes"].get("processingState") == "VALID":
            print("Derleme hazır."); return
        time.sleep(30)

if __name__ == "__main__":
    {"detect": detect, "prepare": prepare, "testers": testers}[sys.argv[1]]()
