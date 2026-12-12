#!/usr/bin/env python3
"""Own implementation: read-only Ito basket/market client.

GET only. Anonymous public reads never send credentials; keyed reads
send Authorization: Bearer only to the configured HTTPS origin and
only when ITO_API_KEY is set. Every result carries provenance:
access_mode, retrieved_at, source URL, HTTP status, cache headers,
freshness caveat. Errors use stable codes; nothing here can trade.
"""
import argparse, json, os, sys, urllib.error, urllib.request
from datetime import datetime, timezone
from urllib.parse import urlencode, urlparse

PUBLIC = os.environ.get("ITO_PUBLIC_API_URL", "https://itomarkets.com")
KEYED = os.environ.get("ITO_MARKET_API_URL", "https://itomarkets.com/api/v1")
CONTRACT = "ito.public_basket_read.v1"

def check_origin(url: str) -> None:
    p = urlparse(url)
    if p.scheme == "https":
        return
    if p.scheme == "http" and p.hostname in ("localhost", "127.0.0.1", "::1"):
        return
    raise ValueError(f"origin must be HTTPS (loopback HTTP only for tests): {url}")

def fetch(url: str, key: str | None) -> dict:
    check_origin(url)
    headers = {"Accept": "application/json", "User-Agent": "ito-baskets-readonly/1.0"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    req = urllib.request.Request(url, headers=headers, method="GET")
    retrieved = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = resp.read().decode("utf-8", "replace")
            status, resp_headers = resp.status, dict(resp.headers)
    except urllib.error.HTTPError as e:
        code = {401: "AUTH_REJECTED", 403: "AUTH_FORBIDDEN", 429: "RATE_LIMITED"}.get(e.code, "UPSTREAM_ERROR")
        return {"schema_version": "1.0", "status": "blocked",
                "error": {"code": code, "message": f"HTTP {e.code}", "retryable": e.code == 429},
                "retrieved_at": retrieved, "source_uri": url}
    except (urllib.error.URLError, TimeoutError) as e:
        return {"schema_version": "1.0", "status": "blocked",
                "error": {"code": "TIMEOUT", "message": str(e), "retryable": True},
                "retrieved_at": retrieved, "source_uri": url}
    try:
        data = json.loads(body)
    except ValueError:
        return {"schema_version": "1.0", "status": "blocked",
                "error": {"code": "INVALID_RESPONSE", "message": "body is not JSON", "retryable": False},
                "retrieved_at": retrieved, "source_uri": url}
    cache = {k: resp_headers.get(k) for k in ("Date", "Cache-Control", "Age", "Last-Modified", "x-ito-edge-cache")}
    stale = cache.get("x-ito-edge-cache") == "stale"
    return {"schema_version": "1.0", "status": "ok", "http_status": status,
            "access_mode": "authenticated" if key else "anonymous",
            "source_type": "ito_authenticated" if key else "public",
            "source_uri": url, "retrieved_at": retrieved,
            "as_of": data.get("generated_at") if isinstance(data, dict) else None,
            "freshness_status": "stale" if stale else "fresh",
            "cache_headers": cache,
            "rate_limit": {k: v for k, v in resp_headers.items() if "ratelimit" in k.lower() or k.lower() == "retry-after"},
            "data": data}

def validate_public(result: dict, kind: str) -> dict:
    if result.get("status") != "ok":
        return result
    data = result["data"]
    problems = []
    if not isinstance(data, dict):
        problems.append("payload is not an object")
    else:
        if data.get("contractVersion") not in (CONTRACT, None):
            problems.append(f"unexpected contractVersion {data.get('contractVersion')!r}")
        if kind == "catalog" and not isinstance(data.get("baskets"), list):
            problems.append("catalog response lacks baskets array")
        if kind == "detail":
            for key in ("basket", "underlyers", "charts", "metrics", "commentary"):
                if key not in data:
                    problems.append(f"detail response lacks {key}")
    if problems:
        result = dict(result, status="blocked",
                      error={"code": "INVALID_RESPONSE", "message": "; ".join(problems), "retryable": False})
    return result

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command", choices=["basket-index", "basket-detail", "list-baskets",
                                         "search-markets", "get-market", "market-history"])
    ap.add_argument("--basket-id"); ap.add_argument("--market-id")
    ap.add_argument("--page", type=int, default=1); ap.add_argument("--per-page", type=int, default=25)
    ap.add_argument("--platform", default="all"); ap.add_argument("--limit", type=int, default=25)
    ap.add_argument("--days", type=int, default=30); ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    keyed = args.command in ("list-baskets", "search-markets", "get-market", "market-history")
    key = os.environ.get("ITO_API_KEY") if keyed else None
    if keyed and not key:
        scope = "baskets:read" if args.command == "list-baskets" else "markets:read"
        print(json.dumps({"schema_version": "1.0", "status": "blocked",
                          "error": {"code": "AUTH_MISSING",
                                    "message": f"no scoped key configured; need {scope} via operator issuance",
                                    "retryable": False}}, indent=2))
        return 1
    if args.command == "basket-index":
        result = validate_public(fetch(f"{PUBLIC}/api/baskets/bootstrap?stream=1", None), "catalog")
    elif args.command == "basket-detail":
        if not args.basket_id:
            print("INVALID_INPUT: --basket-id required", file=sys.stderr); return 2
        result = validate_public(fetch(f"{PUBLIC}/api/baskets/{args.basket_id}/bootstrap?stream=1", None), "detail")
    elif args.command == "list-baskets":
        result = fetch(f"{KEYED}/baskets?{urlencode({'page': args.page, 'per_page': args.per_page})}", key)
    elif args.command == "search-markets":
        result = fetch(f"{KEYED}/markets/search?{urlencode({'platform': args.platform, 'limit': args.limit})}", key)
    elif args.command == "get-market":
        if not args.market_id:
            print("INVALID_INPUT: --market-id required", file=sys.stderr); return 2
        result = fetch(f"{KEYED}/markets/{args.market_id}", key)
    else:
        if not args.market_id:
            print("INVALID_INPUT: --market-id required", file=sys.stderr); return 2
        result = fetch(f"{KEYED}/markets/{args.market_id}/history?{urlencode({'days': args.days})}", key)
    print(json.dumps(result, indent=2))
    return 0 if result.get("status") == "ok" else 1

if __name__ == "__main__":
    raise SystemExit(main())
