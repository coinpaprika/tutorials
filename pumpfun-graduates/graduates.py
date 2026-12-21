"""Pump.fun tokens that moved to PumpSwap recently and still have liquidity."""
import argparse
import json
import os
import time
from datetime import datetime, timezone
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = "https://api.dexpaprika.com"
KEY = os.environ.get("DEXPAPRIKA_API_KEY")  # a free key from console.dexpaprika.com
SOL = "So11111111111111111111111111111111111111112"


def get(path, **params):
    headers = {"User-Agent": "pumpfun-graduates"}
    if KEY:
        headers["Authorization"] = KEY
    url = f"{API}{path}" + (f"?{urlencode(params)}" if params else "")
    for attempt in range(4):
        try:
            with urlopen(Request(url, headers=headers), timeout=30) as response:
                return json.load(response)
        except HTTPError as error:
            if error.code == 429 and attempt < 3:
                time.sleep(int(error.headers.get("Retry-After") or 5) + 1)
                continue
            raise SystemExit(f"{error.code} from {url}\n{error.read().decode()[:400]}")


def recent_pools(hours, min_liquidity, limit):
    """PumpSwap pools created in the window, newest first. One request."""
    return get(
        "/networks/solana/pools/search",
        dex_name="pumpswap",
        created_after=f"-{hours}h",
        liquidity_usd_min=min_liquidity,
        order_by="created_at",
        sort="desc",
        limit=limit,
    )["results"]


def graduate(pool):
    """The non-SOL token of a pool, if its mint looks like a Pump.fun one.

    Anyone can open a PumpSwap pool, so the DEX alone does not prove a
    graduation. Pump.fun mints normally end in "pump"; that is the test here.
    """
    others = [t for t in pool["tokens"] if t["id"] != SOL]
    if len(others) == 1 and len(pool["tokens"]) == 2 and others[0]["id"].endswith("pump"):
        return others[0]
    return None


def age(created_at, now=None):
    now = now or datetime.now(timezone.utc)
    minutes = int((now - datetime.fromisoformat(created_at.replace("Z", "+00:00"))).total_seconds() // 60)
    return f"{minutes // 60}h{minutes % 60:02d}m"


def usd(n):
    for size, suffix in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if n >= size:
            return f"${n / size:.1f}{suffix}"
    return f"${n:.0f}"


def clean(text, width):
    """Token names are free text from strangers: printable characters only."""
    return "".join(c for c in text or "?" if c.isprintable())[:width]


def one_sided(buys, sells):
    """Many buys and almost no sells: bots, or a token holders cannot sell."""
    return buys >= 50 and sells < buys * 0.1


def rows(args, seen):
    for pool in recent_pools(args.hours, args.min_liquidity, args.limit):
        if pool["id"] in seen or not graduate(pool):
            continue
        seen.add(pool["id"])
        detail = get(f"/networks/solana/pools/{pool['id']}")  # names and buy/sell counts
        token = graduate(detail)
        hour = detail["1h"]
        yield {
            "age": age(pool["created_at"]),
            "symbol": clean(token["symbol"], 12),
            "liquidity": usd(pool["liquidity_usd"] or 0),
            "volume 24h": usd(pool["volume_usd_24h"] or 0),
            "change 1h": f"{pool.get('price_change_percentage_1h') or 0:+.1f}%",
            "buys/sells 1h": f"{hour['buys']}/{hour['sells']}" + (" !" if one_sided(hour["buys"], hour["sells"]) else ""),
            "token": token["id"],
        }


WIDTHS = {"age": 7, "symbol": 13, "liquidity": 10, "volume 24h": 11, "change 1h": 10, "buys/sells 1h": 15, "token": 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hours", type=int, default=24, help="how far back to look (default 24)")
    parser.add_argument("--min-liquidity", type=int, default=20000, help="USD left in the pool (default 20000)")
    parser.add_argument("--limit", type=int, default=20, help="pools to read per check (default 20)")
    parser.add_argument("--watch", type=int, metavar="SECONDS", help="keep checking and print only new ones")
    args = parser.parse_args()

    print("".join(name.ljust(width) for name, width in WIDTHS.items()))
    seen = set()
    while True:
        for row in rows(args, seen):
            print("".join(row[name].ljust(width) for name, width in WIDTHS.items()), flush=True)
        if not args.watch:
            break
        time.sleep(args.watch)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
