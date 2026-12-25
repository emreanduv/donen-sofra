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
NAMES = {}
import re
def gizle(s): return re.sub(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", "***", str(s))   # kayıtlar herkese açık: adres yazılmaz

def tok():
    now = int(time.time())
    return jwt.encode({"iss": ISSUER, "iat": now, "exp": now + 1100, "aud": "appstoreconnect-v1"},
                      KEY, algorithm="ES256", headers={"kid": KEY_ID, "typ": "JWT"})

def call(method, path, body=None, ok=(200, 201, 204)):
    r = requests.request(method, (API[:-3] + path) if path.startswith(("/v2/","/v1/")) else API + path, json=body,
                         headers={"Authorization": f"Bearer {tok()}", "Content-Type": "application/json"}, timeout=60)
    if r.status_code not in ok:
        raise RuntimeError(f"{method} {gizle(path)} -> {r.status_code}: {gizle(r.text[:600])}")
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
            print(f"✓ testçi zaten dahili testçi."); continue
        users = call("GET", f"/users?filter[username]={em}")["data"]
        if not users:
            inv = call("GET", f"/userInvitations?filter[email]={em}")["data"]
            if inv:
                print(f"… testçi ekibe davet edilmiş, daveti kabul etmesi bekleniyor."); continue
            fn, ln = NAMES.get(em, (em.split("@")[0], "Test"))
            call("POST", "/userInvitations", {"data": {"type": "userInvitations", "attributes": {
                "email": em, "firstName": fn, "lastName": ln, "roles": ["DEVELOPER"],
                "allAppsVisible": False, "provisioningAllowed": False},
                "relationships": {"visibleApps": {"data": [{"type": "apps", "id": aid}]}}}})
            print(f"✉ testçi App Store Connect ekibine davet edildi (yalnızca bu uygulamayı görür). "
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
        print(f"✓ testçi dahili testçi olarak eklendi." if ok else f"::warning::testçi eklenemedi, bir sonraki çalıştırmada tekrar denenecek.")

def wait_build(aid):
    print("Derlemenin işlenmesi bekleniyor…")
    for _ in range(40):
        b = call("GET", f"/builds?filter[app]={aid}&sort=-uploadedDate&limit=1")["data"]
        if b and b[0]["attributes"].get("processingState") == "VALID":
            print("Derleme hazır."); return
        time.sleep(30)

def paged(path):
    out=[];url=path
    while url:
        d=call("GET",url);out+=d.get("data",[])
        n=d.get("links",{}).get("next");url=n.replace(API[:-3],"") if n else None
    return out

def store():
    import hashlib,glob
    L=json.load(open("store/listing.json"));aid=app_id();rep=[]
    def step(name,f):
        try: f();rep.append(f"✓ {name}");print(f"✓ {name}")
        except Exception as e: rep.append(f"✗ {name}: {str(e)[:300]}");print(f"✗ {name}: {str(e)[:600]}")
    infos=call("GET",f"/apps/{aid}/appInfos")["data"]
    info=next((i for i in infos if i["attributes"].get("appStoreState") in ("PREPARE_FOR_SUBMISSION","DEVELOPER_REJECTED","REJECTED",None)),infos[0]);iid=info["id"]
    def cats():
        rel={"primaryCategory":{"data":{"type":"appCategories","id":L["category"]}}}
        for k,c in zip(["primarySubcategoryOne","primarySubcategoryTwo"],L["subcategories"]): rel[k]={"data":{"type":"appCategories","id":c}}
        call("PATCH",f"/appInfos/{iid}",{"data":{"type":"appInfos","id":iid,"relationships":rel}})
    step("Kategori: Oyunlar / Bulmaca, Gündelik",cats)
    def infoloc():
        ex={x["attributes"]["locale"]:x["id"] for x in call("GET",f"/appInfos/{iid}/appInfoLocalizations")["data"]}
        for loc in ["tr","en-US"]:
            a={"name":L[loc]["name"],"subtitle":L[loc]["subtitle"],"privacyPolicyUrl":L["privacy_url"]}
            if loc in ex: call("PATCH",f"/appInfoLocalizations/{ex[loc]}",{"data":{"type":"appInfoLocalizations","id":ex[loc],"attributes":a}})
            else: call("POST","/appInfoLocalizations",{"data":{"type":"appInfoLocalizations","attributes":{**a,"locale":loc},"relationships":{"appInfo":{"data":{"type":"appInfos","id":iid}}}}})
    step("Ad, alt başlık, gizlilik bağlantısı (TR + EN)",infoloc)
    def age():
        d=call("GET",f"/appInfos/{iid}/ageRatingDeclaration")["data"];did=d["id"]
        none=["alcoholTobaccoOrDrugUseOrReferences","contests","gamblingSimulated","horrorOrFearThemes","matureOrSuggestiveThemes","medicalOrTreatmentInformation","profanityOrCrudeHumor","sexualContentGraphicAndNudity","sexualContentOrNudity","violenceCartoonOrFantasy","violenceRealistic","violenceRealisticProlongedGraphicOrSadistic","gunsOrOtherWeapons"]
        falses=["gambling","unrestrictedWebAccess","lootBox","messagingAndChat","parentalControls","ageAssurance","userGeneratedContent","advertising","healthOrWellnessTopics"]
        a={k:"NONE" for k in none};a.update({k:False for k in falses})
        for _ in range(25):
            try: call("PATCH",f"/ageRatingDeclarations/{did}",{"data":{"type":"ageRatingDeclarations","id":did,"attributes":a}});return
            except RuntimeError as e:
                m=str(e);import re as _re
                req=_re.search(r"value for the attribute '(\w+)'",m)
                if req:
                    k=req.group(1);a[k]=False if a.get(k) is None else ("NONE" if a[k] is False else None)
                    if a[k] is None: raise
                    continue
                bad=[k for k in list(a) if f"'{k}'" in m or f'"{k}"' in m or f"/{k}" in m]
                if not bad: raise
                for k in bad:
                    if a[k] is False: a[k]="NONE"
                    else: a.pop(k)
    step("Yaş derecesi (şiddet/kumar/yetişkin içerik yok)",age)
    vers=call("GET",f"/apps/{aid}/appStoreVersions?filter[platform]=IOS&limit=10")["data"]
    v=next(x for x in vers if x["attributes"]["appStoreState"] in ("PREPARE_FOR_SUBMISSION","DEVELOPER_REJECTED","REJECTED","METADATA_REJECTED"));vid=v["id"]
    step("Sürüm 1.0.0 ve telif",lambda: call("PATCH",f"/appStoreVersions/{vid}",{"data":{"type":"appStoreVersions","id":vid,"attributes":{"versionString":"1.0.0","copyright":L["copyright"]}}}))
    vl={}
    def verloc():
        ex={x["attributes"]["locale"]:x["id"] for x in call("GET",f"/appStoreVersions/{vid}/appStoreVersionLocalizations")["data"]}
        for loc in ["tr","en-US"]:
            a={"description":L[loc]["description"],"keywords":L[loc]["keywords"],"promotionalText":L[loc]["promo"],"supportUrl":L["support_url"]}
            if loc in ex: call("PATCH",f"/appStoreVersionLocalizations/{ex[loc]}",{"data":{"type":"appStoreVersionLocalizations","id":ex[loc],"attributes":a}});vl[loc]=ex[loc]
            else: vl[loc]=call("POST","/appStoreVersionLocalizations",{"data":{"type":"appStoreVersionLocalizations","attributes":{**a,"locale":loc},"relationships":{"appStoreVersion":{"data":{"type":"appStoreVersions","id":vid}}}}})["data"]["id"]
    step("Açıklama, anahtar kelimeler, tanıtım metni, destek bağlantısı (TR + EN)",verloc)
    def shots():
        for loc,pre in [("tr","tr"),("en-US","en")]:
          lid=vl[loc];sets=call("GET",f"/appStoreVersionLocalizations/{lid}/appScreenshotSets")["data"]
          # iPhone 6.9" ve iPad 13" açıklamalı setler (P19): store/screenshots/, store/screenshots-ipad/
          for disp,klasor in [("APP_IPHONE_67","store/screenshots"),("APP_IPAD_PRO_3GEN_129","store/screenshots-ipad")]:
            dosyalar=sorted(glob.glob(f"{klasor}/{pre}_*.png"))
            if not dosyalar: continue
            st_=next((x for x in sets if x["attributes"]["screenshotDisplayType"]==disp),None)
            if not st_: st_=call("POST","/appScreenshotSets",{"data":{"type":"appScreenshotSets","attributes":{"screenshotDisplayType":disp},"relationships":{"appStoreVersionLocalization":{"data":{"type":"appStoreVersionLocalizations","id":lid}}}}})["data"]
            sid=st_["id"]
            for old in call("GET",f"/appScreenshotSets/{sid}/appScreenshots")["data"]: call("DELETE",f"/appScreenshots/{old['id']}")
            for f in dosyalar:
                b=open(f,"rb").read()
                r=call("POST","/appScreenshots",{"data":{"type":"appScreenshots","attributes":{"fileName":os.path.basename(f),"fileSize":len(b)},"relationships":{"appScreenshotSet":{"data":{"type":"appScreenshotSets","id":sid}}}}})["data"]
                for op in r["attributes"]["uploadOperations"]:
                    h={x["name"]:x["value"] for x in op.get("requestHeaders",[])}
                    q=requests.request(op["method"],op["url"],headers=h,data=b[op["offset"]:op["offset"]+op["length"]],timeout=120);q.raise_for_status()
                call("PATCH",f"/appScreenshots/{r['id']}",{"data":{"type":"appScreenshots","id":r["id"],"attributes":{"uploaded":True,"sourceFileChecksum":hashlib.md5(b).hexdigest()}}})
    step("Ekran görüntüleri (iPhone + iPad, TR + EN)",shots)
    def build():
        bs=call("GET",f"/builds?filter[app]={aid}&filter[processingState]=VALID&sort=-uploadedDate&limit=1")["data"]
        if not bs: raise RuntimeError("işlenmiş derleme yok")
        call("PATCH",f"/appStoreVersions/{vid}/relationships/build",{"data":{"type":"builds","id":bs[0]["id"]}});print("  derleme:",bs[0]["attributes"]["version"])
    step("En son derleme sürüme bağlandı",build)
    def price():
        pts=paged(f"/apps/{aid}/appPricePoints?filter[territory]=USA&limit=200")
        pp=next(x for x in pts if float(x["attributes"]["customerPrice"])==float(L["price_usd"]))
        call("POST","/appPriceSchedules",{"data":{"type":"appPriceSchedules","relationships":{"app":{"data":{"type":"apps","id":aid}},"baseTerritory":{"data":{"type":"territories","id":"USA"}},"manualPrices":{"data":[{"type":"appPrices","id":"${p1}"}]}}},
            "included":[{"type":"appPrices","id":"${p1}","attributes":{"startDate":None},"relationships":{"appPricePoint":{"data":{"type":"appPricePoints","id":pp["id"]}}}}]})
    step("Uygulama fiyatı: "+("Ücretsiz" if float(L["price_usd"])==0 else L["price_usd"]+" $"),price)
    step("Tam Sürüm uygulama içi satın alma (1,99 $)",lambda: iap(aid,L))
    def avail():
        ts=paged("/territories?limit=200");inc=[];ids=[]
        for i,t in enumerate(ts):
            k=f"${{t{i}}}";ids.append({"type":"territoryAvailabilities","id":k})
            inc.append({"type":"territoryAvailabilities","id":k,"attributes":{"available":t["id"] not in L["exclude_territories"]},"relationships":{"territory":{"data":{"type":"territories","id":t["id"]}}}})
        call("POST","/v2/appAvailabilities",{"data":{"type":"appAvailabilities","attributes":{"availableInNewTerritories":True},"relationships":{"app":{"data":{"type":"apps","id":aid}},"territoryAvailabilities":{"data":ids}}},"included":inc})
    step("Satış ülkeleri: Çin hariç tüm ülkeler",avail)
    def review():
        try: d=call("GET",f"/appStoreVersions/{vid}/appStoreReviewDetail")["data"]
        except Exception: d=None
        a={"notes":"Offline single-player puzzle game. No account, no login, no ads, no data collection. Free Play and the first 38 route chapters are free; the one-time non-consumable in-app purchase \"Full Version\" (com.anduv.donensofra.tamsurum) unlocks chapters 39+ (tap a locked chapter or the Full Version button on the Route tab; Restore is on the same screen). Tap a shelf to send its top dish to the belt; guests take matching dishes as they pass.","demoAccountRequired":False}
        if d: call("PATCH",f"/appStoreReviewDetails/{d['id']}",{"data":{"type":"appStoreReviewDetails","id":d["id"],"attributes":a}})
        else: call("POST","/appStoreReviewDetails",{"data":{"type":"appStoreReviewDetails","attributes":a,"relationships":{"appStoreVersion":{"data":{"type":"appStoreVersions","id":vid}}}}})
    step("İnceleme notu",review)
    s="\n".join(rep);print("\n"+s)
    if os.environ.get("GITHUB_STEP_SUMMARY"): open(os.environ["GITHUB_STEP_SUMMARY"],"a").write("## App Store hazırlığı\n\n"+"\n\n".join(rep)+"\n")

def upload(path,create_path,rel,rel_type,rel_id,typ):
    import hashlib
    b=open(path,"rb").read()
    r=call("POST",create_path,{"data":{"type":typ,"attributes":{"fileName":os.path.basename(path),"fileSize":len(b)},"relationships":{rel:{"data":{"type":rel_type,"id":rel_id}}}}})["data"]
    for op in r["attributes"]["uploadOperations"]:
        h={x["name"]:x["value"] for x in op.get("requestHeaders",[])}
        requests.request(op["method"],op["url"],headers=h,data=b[op["offset"]:op["offset"]+op["length"]],timeout=120).raise_for_status()
    call("PATCH",f"{create_path}/{r['id']}",{"data":{"type":typ,"id":r["id"],"attributes":{"uploaded":True,"sourceFileChecksum":hashlib.md5(b).hexdigest()}}})

def iap(aid,L):
    I=L["iap"];pid=I["productId"]
    ex=call("GET",f"/apps/{aid}/inAppPurchasesV2?filter[productId]={pid}")["data"]
    if ex: iid=ex[0]["id"];print("  IAP mevcut:",iid)
    else:
        iid=call("POST","/v2/inAppPurchases",{"data":{"type":"inAppPurchases","attributes":{"name":I["ref"],"productId":pid,"inAppPurchaseType":"NON_CONSUMABLE","familySharable":False,"reviewNote":"Unlocks route chapters 39-1923. Free Play and chapters 1-38 stay free."},"relationships":{"app":{"data":{"type":"apps","id":aid}}}}})["data"]["id"];print("  IAP oluşturuldu:",iid)
    locs={x["attributes"]["locale"]:x["id"] for x in call("GET",f"/v2/inAppPurchases/{iid}/inAppPurchaseLocalizations")["data"]}
    for loc in ["tr","en-US"]:
        a={"name":I[loc]["name"],"description":I[loc]["description"]}
        if loc in locs: call("PATCH",f"/inAppPurchaseLocalizations/{locs[loc]}",{"data":{"type":"inAppPurchaseLocalizations","id":locs[loc],"attributes":a}})
        else: call("POST","/inAppPurchaseLocalizations",{"data":{"type":"inAppPurchaseLocalizations","attributes":{**a,"locale":loc},"relationships":{"inAppPurchaseV2":{"data":{"type":"inAppPurchases","id":iid}}}}})
    pts=paged(f"/v2/inAppPurchases/{iid}/pricePoints?filter[territory]=USA&limit=200")
    pp=next(x for x in pts if float(x["attributes"]["customerPrice"])==float(I["price_usd"]))
    try:
        call("POST","/inAppPurchasePriceSchedules",{"data":{"type":"inAppPurchasePriceSchedules","relationships":{"inAppPurchase":{"data":{"type":"inAppPurchases","id":iid}},"baseTerritory":{"data":{"type":"territories","id":"USA"}},"manualPrices":{"data":[{"type":"inAppPurchasePrices","id":"${p1}"}]}}},
            "included":[{"type":"inAppPurchasePrices","id":"${p1}","attributes":{"startDate":None},"relationships":{"inAppPurchasePricePoint":{"data":{"type":"inAppPurchasePricePoints","id":pp["id"]}}}}]})
    except RuntimeError as e: print("  fiyat:",str(e)[:200])
    try:
        ts=[t["id"] for t in paged("/territories?limit=200") if t["id"] not in L["exclude_territories"]]
        call("POST","/inAppPurchaseAvailabilities",{"data":{"type":"inAppPurchaseAvailabilities","attributes":{"availableInNewTerritories":True},"relationships":{"inAppPurchase":{"data":{"type":"inAppPurchases","id":iid}},"availableTerritories":{"data":[{"type":"territories","id":t} for t in ts]}}}})
    except RuntimeError as e: print("  ülkeler:",str(e)[:200])
    try:
        old=call("GET",f"/v2/inAppPurchases/{iid}/appStoreReviewScreenshot")["data"]
    except Exception: old=None
    if not old: upload("store/iap_review.png","/inAppPurchaseAppStoreReviewScreenshots","inAppPurchaseV2","inAppPurchases",iid,"inAppPurchaseAppStoreReviewScreenshots")

def guncelle():
    """Yayındaki uygulamanın yeni sürümü: store/SURUM numarasıyla App Store sürümü açar, yenilikler ve metinleri yazar,
    o sürümün işlenmiş derlemesini bağlar; GONDER=1 ise incelemeye gönderir."""
    L=json.load(open("store/listing.json"));aid=app_id();V=open("store/SURUM").read().strip();rep=[]
    def step(name,f):
        try: f();rep.append(f"✓ {name}");print(f"✓ {name}")
        except Exception as e: rep.append(f"✗ {name}: {str(e)[:300]}");print(f"✗ {name}: {str(e)[:600]}");raise
    vers=call("GET",f"/apps/{aid}/appStoreVersions?filter[platform]=IOS&limit=20")["data"]
    v=next((x for x in vers if x["attributes"]["versionString"]==V),None)
    if v and v["attributes"]["appStoreState"] not in ("PREPARE_FOR_SUBMISSION","DEVELOPER_REJECTED","REJECTED","METADATA_REJECTED"):
        print(f"Sürüm {V} zaten {v['attributes']['appStoreState']} durumunda; dokunulmadı.");return
    if not v:
        v=call("POST","/appStoreVersions",{"data":{"type":"appStoreVersions","attributes":{"platform":"IOS","versionString":V,"releaseType":"AFTER_APPROVAL"},"relationships":{"app":{"data":{"type":"apps","id":aid}}}}})["data"];print("Sürüm açıldı:",V)
    vid=v["id"]
    step(f"Sürüm {V}, telif",lambda: call("PATCH",f"/appStoreVersions/{vid}",{"data":{"type":"appStoreVersions","id":vid,"attributes":{"copyright":L["copyright"],"releaseType":"AFTER_APPROVAL"}}}))
    def verloc():
        ex={x["attributes"]["locale"]:x["id"] for x in call("GET",f"/appStoreVersions/{vid}/appStoreVersionLocalizations")["data"]}
        for loc in ["tr","en-US"]:
            a={"description":L[loc]["description"],"keywords":L[loc]["keywords"],"promotionalText":L[loc]["promo"],"supportUrl":L["support_url"],"whatsNew":L[loc]["whats_new"]}
            if loc in ex: call("PATCH",f"/appStoreVersionLocalizations/{ex[loc]}",{"data":{"type":"appStoreVersionLocalizations","id":ex[loc],"attributes":a}})
            else: call("POST","/appStoreVersionLocalizations",{"data":{"type":"appStoreVersionLocalizations","attributes":{**a,"locale":loc},"relationships":{"appStoreVersion":{"data":{"type":"appStoreVersions","id":vid}}}}})
    step("Yenilikler, açıklama, anahtar kelimeler (TR + EN)",verloc)
    def build():
        for _ in range(60):
            bs=call("GET",f"/builds?filter[app]={aid}&filter[preReleaseVersion.version]={V}&sort=-uploadedDate&limit=1")["data"]
            if bs and bs[0]["attributes"]["processingState"]=="VALID": break
            print("  derleme bekleniyor…");time.sleep(30)
        else: raise RuntimeError(f"{V} için işlenmiş derleme yok")
        b=bs[0]
        if b["attributes"].get("usesNonExemptEncryption") is None:
            call("PATCH",f"/builds/{b['id']}",{"data":{"type":"builds","id":b["id"],"attributes":{"usesNonExemptEncryption":False}}})
        call("PATCH",f"/appStoreVersions/{vid}/relationships/build",{"data":{"type":"builds","id":b["id"]}});print("  derleme:",b["attributes"]["version"])
    step(f"{V} derlemesi bağlandı",build)
    def review():
        try: d=call("GET",f"/appStoreVersions/{vid}/appStoreReviewDetail")["data"]
        except Exception: d=None
        a={"notes":"Update 1.1.1. Offline single-player game; no account, no ads, no data collection. Changes since 1.1.0, all tested on device in TestFlight: the game now mixes with music from other apps (Spotify, YouTube): if another app is playing audio, the game mutes its own music and keeps sound effects mixed in, so the user's music is not interrupted (Settings > My own music: Auto / Always). The Wider belt upgrade now adds plates at every level and applies to a game in progress. The shop shows the effect of each upgrade; the radio upgrade adds an optional in-game radio with the developer's own songs (Settings > Music: Piano / Mr. Anduv! FM; piano is the default). Optional order hints (off by default), a step-by-step guide with Skip, a How to Play screen and a System / Light / Dark theme. Pause button stays top left during play (also Esc/P). Free Play and the first 38 route chapters are free; the one-time non-consumable in-app purchase \"Full Version\" (com.anduv.donensofra.tamsurum) unlocks chapters 39+, Restore is on the same screen.","demoAccountRequired":False}
        if d: call("PATCH",f"/appStoreReviewDetails/{d['id']}",{"data":{"type":"appStoreReviewDetails","id":d["id"],"attributes":a}})
        else: call("POST","/appStoreReviewDetails",{"data":{"type":"appStoreReviewDetails","attributes":a,"relationships":{"appStoreVersion":{"data":{"type":"appStoreVersions","id":vid}}}}})
    step("İnceleme notu",review)
    if os.environ.get("GONDER")=="1":
        def submit():
            subs=call("GET",f"/reviewSubmissions?filter[app]={aid}&filter[platform]=IOS&filter[state]=READY_FOR_REVIEW")["data"]
            sid=subs[0]["id"] if subs else call("POST","/reviewSubmissions",{"data":{"type":"reviewSubmissions","attributes":{"platform":"IOS"},"relationships":{"app":{"data":{"type":"apps","id":aid}}}}})["data"]["id"]
            try: call("POST","/reviewSubmissionItems",{"data":{"type":"reviewSubmissionItems","relationships":{"reviewSubmission":{"data":{"type":"reviewSubmissions","id":sid}},"appStoreVersion":{"data":{"type":"appStoreVersions","id":vid}}}}})
            except RuntimeError as e:
                if "already" not in str(e).lower(): raise
            call("PATCH",f"/reviewSubmissions/{sid}",{"data":{"type":"reviewSubmissions","id":sid,"attributes":{"submitted":True}}})
        step(f"{V} incelemeye gönderildi",submit)
    else: rep.append("… İncelemeye gönderilmedi (GONDER=1 değil); sürüm hazır bekliyor.")
    s="\n".join(rep);print("\n"+s)
    if os.environ.get("GITHUB_STEP_SUMMARY"): open(os.environ["GITHUB_STEP_SUMMARY"],"a").write(f"## Güncelleme {V}\n\n"+"\n\n".join(rep)+"\n")

if __name__ == "__main__":
    {"detect": detect, "prepare": prepare, "testers": testers, "store": store, "guncelle": guncelle}[sys.argv[1]]()
