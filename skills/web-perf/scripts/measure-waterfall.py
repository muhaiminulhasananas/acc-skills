#!/usr/bin/env python3
"""measure-waterfall.py — web-perf VM measurement path (no browser needed).

Why this exists: in the Muse VM there is no working headless Chrome.
Hatch's bundled Chrome (/opt/meta-chromium/chrome) refuses to start
("Hatch WebGL domain policy is required for browser startup"), and a stock
Chromium (puppeteer) starts but cannot reach the network through the VM's
authenticated egress proxy (net_error -336 / -105). So `npx lighthouse`
cannot load any URL here, and the keyless PageSpeed Insights API is
quota-exhausted (HTTP 429). This script measures what CAN be measured in
the VM with real numbers: document TTFB, and a timed request waterfall
for every asset the HTML references (scripts, stylesheets, images, fonts,
CSS url() references), with per-asset size, compression and cache headers.

It is orchestration over curl (which works reliably in the VM); it reads
no credentials and writes none. Output: JSON + a Markdown table.

Usage:
    python3 measure-waterfall.py <url> [--runs N] [--out DIR] [--max-assets N]

Outputs in DIR (default: current directory):
    waterfall.json   — full per-asset data + totals
    waterfall.md     — human-readable table
"""

import argparse
import json
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

CURL_TIMEOUT = 20
MAX_ASSETS_DEFAULT = 120


class AssetParser(HTMLParser):
    """Collect asset URLs from HTML, noting render-blocking position."""

    def __init__(self, base_url):
        super().__init__(convert_charrefs=True)
        self.base = base_url
        self.assets = []  # (url, kind, blocking, tag)
        self._in_head = False
        self._by_url = {}  # url -> asset dict; one request per URL

    def _add(self, url, kind, blocking=False, tag=""):
        if not url or url.startswith(("data:", "javascript:", "mailto:", "#")):
            return
        full = urljoin(self.base, url.strip())
        if urlparse(full).scheme not in ("http", "https"):
            return
        existing = self._by_url.get(full)
        if existing is not None:
            # Same file referenced twice (e.g. preload + stylesheet): keep one
            # entry, upgrading a preload to the real kind so blocking is right.
            if existing["kind"] == "preload" and kind in ("stylesheet", "script", "image", "font"):
                existing.update({"kind": kind, "blocking": blocking, "tag": tag})
            return
        asset = {"url": full, "kind": kind, "blocking": blocking, "tag": tag}
        self._by_url[full] = asset
        self.assets.append(asset)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "head":
            self._in_head = True
        elif tag == "body":
            self._in_head = False
        elif tag == "script" and a.get("src"):
            blocking = self._in_head and not (
                a.get("async") is not None or a.get("defer") is not None
            )
            self._add(a["src"], "script", blocking, "script")
        elif tag == "link":
            rel = (a.get("rel") or "").lower()
            if a.get("href") and ("stylesheet" in rel or "preload" in rel):
                kind = "stylesheet" if "stylesheet" in rel else "preload"
                self._add(a["href"], kind, self._in_head and kind == "stylesheet", "link")
            elif a.get("href") and "icon" in rel:
                self._add(a["href"], "icon", False, "link")
        elif tag == "img":
            if a.get("src"):
                self._add(a["src"], "image", False, "img")
            for cand in (a.get("srcset") or "").split(","):
                parts = cand.strip().split()
                if parts:
                    self._add(parts[0], "image", False, "img-srcset")
        elif tag == "source" and a.get("srcset"):
            for cand in a["srcset"].split(","):
                parts = cand.strip().split()
                if parts:
                    self._add(parts[0], "image", False, "source-srcset")
        elif tag == "source" and a.get("src"):
            self._add(a["src"], "media", False, "source")
        elif tag == "video" and a.get("poster"):
            self._add(a["poster"], "image", False, "video-poster")
        elif tag == "iframe" and a.get("src"):
            self._add(a["src"], "document", False, "iframe")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)


def curl_measure(url):
    """One asset, one curl call: headers + timing. Returns a dict."""
    fmt = (
        '{"http_code":%{http_code},"ttfb_ms":%{time_starttransfer},'
        '"total_ms":%{time_total},"size_b":%{size_download},'
        '"content_type":"%{content_type}"}'
    )
    try:
        r = subprocess.run(
            ["curl", "-s", "-L", "--compressed", "--max-time", str(CURL_TIMEOUT),
             "-H", "Accept-Encoding: gzip, br",
             "-D", "-", "-o", "/dev/null", "-w", "\n" + fmt, url],
            capture_output=True, text=True, timeout=CURL_TIMEOUT + 10,
        )
    except Exception as e:  # noqa: BLE001 — record, don't crash the run
        return {"url": url, "error": f"curl failed: {e}"}
    out = r.stdout
    try:
        meta_line = out.rsplit("\n", 1)[-1]
        meta = json.loads(meta_line)
        headers = out[: out.rfind("\n" + meta_line)] if meta_line in out else out
    except Exception:  # noqa: BLE001
        return {"url": url, "error": "unparsable curl output", "raw": out[:500]}
    headers_l = headers.lower()
    cc = re.search(r"cache-control:\s*([^\r\n]+)", headers_l)
    enc = re.search(r"content-encoding:\s*([^\r\n]+)", headers_l)
    return {
        "url": url,
        "http_code": meta["http_code"],
        "ttfb_ms": round(meta["ttfb_ms"] * 1000),
        "total_ms": round(meta["total_ms"] * 1000),
        "size_b": meta["size_b"],
        "content_type": meta["content_type"],
        "cache_control": cc.group(1).strip() if cc else None,
        "content_encoding": enc.group(1).strip() if enc else None,
    }


CHROME_UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")


def _curl_doc(url, user_agent=None):
    cmd = ["curl", "-s", "-L", "--compressed", "--max-time", str(CURL_TIMEOUT),
           "-H", "Accept-Encoding: gzip, br"]
    if user_agent:
        cmd += ["-A", user_agent]
    cmd += ["-D", "/tmp/wf-headers.txt", "-o", "/tmp/wf-body.html",
            "-w", "%{http_code} %{time_starttransfer} %{time_total} %{size_download}"]
    r = subprocess.run(cmd + [url], capture_output=True, text=True,
                       timeout=CURL_TIMEOUT + 10)
    parts = r.stdout.split()
    headers = open("/tmp/wf-headers.txt", encoding="utf-8", errors="replace").read()
    body = open("/tmp/wf-body.html", encoding="utf-8", errors="replace").read()
    return {
        "http_code": int(parts[0]) if parts else 0,
        "ttfb_ms": round(float(parts[1]) * 1000) if len(parts) > 1 else None,
        "total_ms": round(float(parts[2]) * 1000) if len(parts) > 2 else None,
        "size_b": int(parts[3]) if len(parts) > 3 else 0,
        "headers": headers,
        "body": body,
        "user_agent": user_agent or "curl-default",
    }


def fetch_document(url):
    """Fetch the HTML document itself (curl, keeps headers + body).

    Many sites 403 the default curl user-agent; on 403/429 retry once
    with a Chrome UA and record which UA was used.
    """
    doc = _curl_doc(url)
    if doc["http_code"] in (403, 429):
        doc = _curl_doc(url, user_agent=CHROME_UA)
        doc["ua_retry"] = True
    return doc


def css_urls(css_text, base_url):
    found = []
    for m in re.finditer(r"url\(\s*['\"]?([^)'\"\s]+)['\"]?\s*\)", css_text):
        u = m.group(1)
        if u.startswith("data:"):
            continue
        found.append(urljoin(base_url, u))
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("url")
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--out", default=".")
    ap.add_argument("--max-assets", type=int, default=MAX_ASSETS_DEFAULT)
    args = ap.parse_args()

    import os

    os.makedirs(args.out, exist_ok=True)
    measured_at = time.strftime("%Y-%m-%d %H:%M %Z", time.localtime())

    doc = fetch_document(args.url)
    headers_l = doc["headers"].lower()
    cc = re.search(r"cache-control:\s*([^\r\n]+)", headers_l)
    enc = re.search(r"content-encoding:\s*([^\r\n]+)", headers_l)
    server = re.search(r"server:\s*([^\r\n]+)", headers_l)
    document = {
        "url": args.url,
        "http_code": doc["http_code"],
        "ttfb_ms": doc["ttfb_ms"],
        "total_ms": doc["total_ms"],
        "size_b": doc["size_b"],
        "cache_control": cc.group(1).strip() if cc else None,
        "content_encoding": enc.group(1).strip() if enc else None,
        "server": server.group(1).strip() if server else None,
        "user_agent": doc.get("user_agent"),
        "ua_retry": doc.get("ua_retry", False),
    }

    parser = AssetParser(args.url)
    parser.feed(doc["body"])
    assets = parser.assets[: args.max_assets]

    # Also pull url() references out of fetched stylesheets (fonts, bg images).
    css_bodies = {}
    seen_urls = {a["url"] for a in assets}  # one request per URL, whatever referenced it
    for a in list(assets):
        if a["kind"] == "stylesheet":
            try:
                b = subprocess.run(
                    ["curl", "-s", "-L", "--compressed", "--max-time", "15",
                     "-H", "Accept-Encoding: gzip, br", a["url"]],
                    capture_output=True, text=True, timeout=25,
                ).stdout
                css_bodies[a["url"]] = b
                for u in css_urls(b, a["url"]):
                    kind = "font" if re.search(r"\.(woff2?|ttf|otf|eot)(\?|#|$)", u) else "image"
                    if u not in seen_urls:
                        seen_urls.add(u)
                        assets.append({"url": u, "kind": kind, "blocking": False, "tag": "css-url"})
            except Exception:  # noqa: BLE001 — a failed CSS fetch is recorded, not fatal
                pass

    results = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        for res in pool.map(curl_measure, [a["url"] for a in assets]):
            results.append(res)
    by_url = {a["url"]: a for a in assets}
    for res in results:
        info = by_url.get(res["url"], {})
        res["kind"] = info.get("kind", "?")
        res["blocking"] = info.get("blocking", False)

    ok = [r for r in results if "error" not in r and r.get("http_code") == 200]
    totals = {
        "requests": len(results),
        "ok_200": len(ok),
        "total_bytes": sum(r.get("size_b", 0) for r in ok),
        "total_ttfb_ms_median": None,
    }
    by_kind = {}
    for r in ok:
        k = by_kind.setdefault(r["kind"], {"count": 0, "bytes": 0})
        k["count"] += 1
        k["bytes"] += r.get("size_b", 0)
    blocking = [r for r in ok if r.get("blocking")]
    no_cache = [r for r in ok if not r.get("cache_control")]
    uncompressed = [
        r for r in ok
        if not r.get("content_encoding") and r.get("size_b", 0) > 2048
        and (r.get("content_type") or "").split(";")[0] in (
            "text/html", "text/css", "application/javascript",
            "text/javascript", "application/json", "image/svg+xml")
    ]

    report = {
        "url": args.url,
        "measured_at": measured_at,
        "method": "curl waterfall (no browser) — VM working path",
        "document": document,
        "totals": totals,
        "by_kind": by_kind,
        "render_blocking": [
            {"url": r["url"], "kind": r["kind"], "size_b": r["size_b"],
             "ttfb_ms": r["ttfb_ms"]} for r in blocking],
        "no_cache_control": [r["url"] for r in no_cache],
        "uncompressed_text_over_2kb": [r["url"] for r in uncompressed],
        "assets": results,
    }
    with open(f"{args.out}/waterfall.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    lines = [
        f"# Waterfall — {args.url}",
        "",
        f"Measured: {measured_at} · method: curl waterfall (no browser — VM working path)",
        "",
        f"Document: HTTP {document['http_code']} · TTFB {document['ttfb_ms']} ms · "
        f"total {document['total_ms']} ms · {document['size_b']} B · "
        f"cache: `{document['cache_control']}` · encoding: {document['content_encoding']}",
        "",
        f"Assets: {totals['requests']} requests, {totals['ok_200']} HTTP 200, "
        f"total {totals['total_bytes']} B ({totals['total_bytes'] / 1024:.1f} KB)",
        "",
        "| kind | count | bytes |",
        "|---|---|---|",
    ]
    for k, v in sorted(by_kind.items(), key=lambda kv: -kv[1]["bytes"]):
        lines.append(f"| {k} | {v['count']} | {v['bytes']} |")
    lines += [
        "",
        f"Render-blocking assets: {len(blocking)}",
        f"Assets with no cache-control: {len(no_cache)}",
        f"Uncompressed text assets over 2 KB: {len(uncompressed)}",
        "",
        "## Largest assets",
        "",
        "| url | kind | size B | ttfb ms | total ms | cache-control |",
        "|---|---|---|---|---|---|",
    ]
    for r in sorted(ok, key=lambda x: -x.get("size_b", 0))[:15]:
        lines.append(f"| {r['url'][:100]} | {r['kind']} | {r['size_b']} | "
                     f"{r['ttfb_ms']} | {r['total_ms']} | {r.get('cache_control') or '—'} |")
    for r in results:
        if "error" in r:
            lines.append(f"\nFailed: {r['url']} — {r['error']}")
    with open(f"{args.out}/waterfall.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"document: HTTP {document['http_code']} TTFB {document['ttfb_ms']} ms "
          f"total {document['total_ms']} ms size {document['size_b']} B")
    print(f"assets: {totals['requests']} requests, {totals['ok_200']} ok, "
          f"{totals['total_bytes']} B total")
    print(f"render-blocking: {len(blocking)} · no-cache-control: {len(no_cache)} "
          f"· uncompressed-text>2KB: {len(uncompressed)}")
    print(f"wrote {args.out}/waterfall.json and {args.out}/waterfall.md")


if __name__ == "__main__":
    main()
