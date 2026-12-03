#!/usr/bin/env python3
"""deploy-aesthetic.py — one command to put aesthetic.waivy.dev live.

Follows the exact pattern of waivy-portfolio's deploy-vercel.py +
dns-cloudflare.py (the proven pipeline behind waivy.dev itself):

  1. Vercel: create/reuse project `waivy-aesthetic`, upload the static
     site from ../ (index.html + assets) as a production deployment.
  2. Vercel: attach the custom domain `aesthetic.waivy.dev`.
  3. Cloudflare: add the DNS record  aesthetic.waivy.dev  CNAME
     cname.vercel-dns.com  (DNS-only / grey cloud — Vercel must
     terminate TLS itself; orange-cloud returns HTTP 451).

Usage (both tokens required — see README):
    VERCEL_TOKEN=<token> CF_TOKEN=<token> python3 deploy-aesthetic.py

Reads tokens from the environment only; nothing is stored.
"""
import base64
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

VERCEL_API = "https://api.vercel.com"
CF_API = "https://api.cloudflare.com/client/v4"

PROJECT = "waivy-aesthetic"
DOMAIN = "aesthetic.waivy.dev"
ZONE_NAME = "waivy.dev"
VERCEL_CNAME = "cname.vercel-dns.com"
SITE_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

VERCEL_TOKEN = os.environ.get("VERCEL_TOKEN")
CF_TOKEN = os.environ.get("CF_TOKEN")


def req(method, url, body=None, token=None, timeout=300):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(url, data=data, method=method)
    if token:
        r.add_header("Authorization", "Bearer " + token)
    if data is not None:
        r.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            raw = resp.read().decode()
            return resp.status, (json.loads(raw) if raw.strip() else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, {"raw": raw[:400]}


def vercel(method, path, body=None, team=None):
    url = VERCEL_API + path
    if team:
        url += ("&" if "?" in path else "?") + urllib.parse.urlencode({"teamId": team})
    return req(method, url, body, VERCEL_TOKEN)


def cloudflare(method, path, body=None):
    return req(method, CF_API + path, body, CF_TOKEN)


def collect_files(root):
    files = []
    for dirpath, _dirs, names in os.walk(root):
        if ".git" in dirpath:
            continue
        for n in names:
            if n.startswith("deploy-") or n == "README.md":
                continue
            full = os.path.join(dirpath, n)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            with open(full, "rb") as f:
                b = f.read()
            files.append({"file": rel, "sha": hashlib.sha1(b).hexdigest(),
                          "size": len(b), "data": b})
    return files


def upload_files(files, team):
    """Phase 1: push each file's bytes to the blob store (POST /v2/files
    with x-vercel-digest = sha1). Keeps every request well under the 10MB
    inline-body limit — the base64-inlined approach fails at ~8MB of video."""
    for f in files:
        url = VERCEL_API + "/v2/files" + ("?" if "?" not in "/v2/files" else "&")
        url += urllib.parse.urlencode({"teamId": team} if team else {})
        r = urllib.request.Request(url, data=f.pop("data"), method="POST")
        r.add_header("Authorization", "Bearer " + VERCEL_TOKEN)
        r.add_header("Content-Type", "application/octet-stream")
        r.add_header("x-vercel-digest", f["sha"])
        try:
            with urllib.request.urlopen(r, timeout=600) as resp:
                resp.read()
                if resp.status != 200:
                    raise Exception("status %d" % resp.status)
        except urllib.error.HTTPError as e:
            sys.exit("file upload failed for %s: %s %s"
                     % (f["file"], e.code, e.read().decode()[:300]))
        print("      uploaded %s (%d bytes)" % (f["file"], f["size"]))


def main():
    if not VERCEL_TOKEN:
        sys.exit("VERCEL_TOKEN env var is required")
    if not CF_TOKEN:
        print("[warn] CF_TOKEN not set — DNS phase will be skipped")

    # ---- vercel auth
    st, user = vercel("GET", "/v2/user")
    if st != 200:
        sys.exit("vercel token check failed: %s %s" % (st, json.dumps(user)[:300]))
    team = user.get("user", {}).get("defaultTeamId")
    print("[ok] vercel: authenticated as %s" % user["user"].get("username"))

    # ---- project
    st, proj = vercel("POST", "/v9/projects", {"name": PROJECT, "framework": None}, team)
    if st in (200, 201):
        print("[ok] created vercel project %s" % PROJECT)
    elif st == 409 or "already" in json.dumps(proj).lower():
        print("[ok] vercel project %s exists, reusing" % PROJECT)
    else:
        print("[warn] project create -> %s: %s" % (st, json.dumps(proj)[:300]))

    # ---- deployment
    files = collect_files(SITE_ROOT)
    if not any(f["file"] == "index.html" for f in files):
        sys.exit("index.html not found under %s" % SITE_ROOT)
    print("[..] uploading %d files (%.1f MB)"
          % (len(files), sum(f["size"] for f in files) / 1024 / 1024))
    upload_files(files, team)
    deploy_files = [{"file": f["file"], "sha": f["sha"], "size": f["size"]}
                    for f in files]
    st, dep = vercel("POST", "/v13/deployments",
                     {"name": PROJECT, "files": deploy_files,
                      "target": "production",
                      "projectSettings": {"framework": None}}, team)
    if st not in (200, 201):
        sys.exit("deployment failed: %s %s" % (st, json.dumps(dep)[:400]))
    dep_id = dep.get("id")
    url = dep.get("url")
    print("[ok] deployment %s -> https://%s" % (dep_id, url))

    # wait ready
    for _ in range(60):
        st, d = vercel("GET", "/v13/deployments/%s" % dep_id, team=team)
        if d.get("readyState") in ("READY", "ERROR", "CANCELED"):
            break
        time.sleep(3)
    if d.get("readyState") != "READY":
        print("[warn] deployment state: %s" % d.get("readyState"))
    else:
        print("[ok] deployment READY")

    # ---- domain attach
    st, dom = vercel("POST", "/v9/projects/%s/domains" % PROJECT,
                     {"name": DOMAIN}, team)
    if st in (200, 201):
        print("[ok] attached domain %s" % DOMAIN)
    elif st == 409 or "already" in json.dumps(dom).lower():
        print("[ok] domain %s already attached" % DOMAIN)
    else:
        print("[warn] domain attach -> %s: %s" % (st, json.dumps(dom)[:300]))

    # ---- cloudflare DNS (grey cloud — DNS-only), optional
    if not CF_TOKEN:
        print("\nDONE (Vercel side). Add this DNS record in Cloudflare to finish:")
        print("  %s  CNAME  %s  (DNS-only / grey cloud)" % (DOMAIN, VERCEL_CNAME))
        return
    st, zones = cloudflare("GET", "/zones?per_page=50")
    if st != 200 or not zones.get("success"):
        sys.exit("cannot list CF zones: %s %s" % (st, json.dumps(zones)[:300]))
    zone_id = next((z["id"] for z in zones["result"] if z["name"] == ZONE_NAME), None)
    if not zone_id:
        sys.exit("zone %s not found in this Cloudflare account" % ZONE_NAME)
    print("[ok] cloudflare: zone %s (%s)" % (ZONE_NAME, zone_id))

    st, recs = cloudflare("GET", "/zones/%s/dns_records?per_page=100" % zone_id)
    existing = next((r for r in recs["result"]
                     if r["name"] in (DOMAIN, DOMAIN + "." + ZONE_NAME)), None)
    if existing:
        if existing["type"] == "CNAME" and existing["content"] == VERCEL_CNAME \
                and existing["proxied"] is False:
            print("[ok] DNS record already correct (grey-cloud CNAME)")
        else:
            st, upd = cloudflare(
                "PUT", "/zones/%s/dns_records/%s" % (zone_id, existing["id"]),
                {"type": "CNAME", "name": DOMAIN, "content": VERCEL_CNAME,
                 "proxied": False, "ttl": 1})
            print("[ok] DNS record updated -> %s" % (upd.get("success")))
    else:
        st, new = cloudflare(
            "POST", "/zones/%s/dns_records" % zone_id,
            {"type": "CNAME", "name": DOMAIN, "content": VERCEL_CNAME,
             "proxied": False, "ttl": 1})
        if st in (200, 201):
            print("[ok] DNS record created: %s CNAME %s (DNS-only)"
                  % (DOMAIN, VERCEL_CNAME))
        else:
            print("[warn] DNS create -> %s: %s" % (st, json.dumps(new)[:300]))

    print("\nDONE. https://%s goes live within minutes "
          "(SSL is issued by Vercel automatically)." % DOMAIN)
    print("Verify: curl -sI https://%s  # expect 200 + strict-transport-security" % DOMAIN)


if __name__ == "__main__":
    main()
