#!/usr/bin/env python3
"""Apple 2.1 bilgi talebine hazırlık: yapıyı seçer, App Review notlarını yazar, ekran kaydını ekler. Apple'a göndermez."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import asc
from asc import call, app_id, upload

BUILD = os.environ.get("BUILD_NO", "27")
aid = app_id()
v = call("GET", f"/apps/{aid}/appStoreVersions?filter[platform]=IOS&filter[versionString]=1.0.0")["data"][0]
vid = v["id"]; print("Sürüm:", v["attributes"]["appStoreState"])
b = call("GET", f"/builds?filter[app]={aid}&filter[version]={BUILD}&limit=1")["data"]
if not b or b[0]["attributes"]["processingState"] != "VALID":
    sys.exit(f"Yapı {BUILD} hazır değil: {b and b[0]['attributes']['processingState']}")
call("PATCH", f"/appStoreVersions/{vid}/relationships/build", {"data": {"type": "builds", "id": b[0]["id"]}})
print("Yapı seçildi:", BUILD)
notes = open("store/inceleme/notlar.txt", encoding="utf-8").read().strip()[:3990]
rd = call("GET", f"/appStoreVersions/{vid}/appStoreReviewDetail", ok=(200, 404))
rd = rd.get("data") if rd else None
if rd:
    rid = rd["id"]
    call("PATCH", f"/appStoreReviewDetails/{rid}", {"data": {"type": "appStoreReviewDetails", "id": rid, "attributes": {"notes": notes, "demoAccountRequired": False}}})
else:
    rid = call("POST", "/appStoreReviewDetails", {"data": {"type": "appStoreReviewDetails", "attributes": {"notes": notes, "demoAccountRequired": False}, "relationships": {"appStoreVersion": {"data": {"type": "appStoreVersions", "id": vid}}}}})["data"]["id"]
print("Notlar yazıldı.")
for a in call("GET", f"/appStoreReviewDetails/{rid}/appStoreReviewAttachments")["data"]:
    call("DELETE", f"/appStoreReviewAttachments/{a['id']}")
upload("store/inceleme/donen-sofra-ekran-kaydi.mp4", "/appStoreReviewAttachments", "appStoreReviewDetail", "appStoreReviewDetails", rid, "appStoreReviewAttachments")
for a in call("GET", f"/appStoreReviewDetails/{rid}/appStoreReviewAttachments")["data"]:
    print("Ek:", a["attributes"].get("fileName"), a["attributes"].get("assetDeliveryState"))
