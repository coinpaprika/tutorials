"""Pump.fun tokens that moved to PumpSwap recently and still have liquidity."""
import argparse
import json
import os
import time
from base64 import b64decode
from datetime import datetime, timezone
from hashlib import sha256
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = "https://api.dexpaprika.com"
KEY = os.environ.get("DEXPAPRIKA_API_KEY")  # a free key from console.dexpaprika.com
RPC = os.environ.get("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com")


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


def base58_decode(text):
    alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    number = 0
    for char in text:
        number = number * 58 + alphabet.index(char)
    return number.to_bytes(32, "big")


PUMPFUN = base58_decode("6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P")


def opened_by_pumpfun(account):
    """True when Pump.fun itself opened this PumpSwap pool, which is what a graduation is.

    Anyone can open a PumpSwap pool for any token, so the DEX and the mint prove
    nothing. The pool account stores its number, its creator and its token. For
    a graduation the number is 0 and the creator is an address that only the
    Pump.fun program can sign for: a hash of "pool-authority", the token and one
    extra byte (Solana calls it a program derived address).
    """
    number = int.from_bytes(account[9:11], "little")
    creator, mint = account[11:43], account[43:75]
    return number == 0 and any(
        sha256(b"pool-authority" + mint + bytes([bump]) + PUMPFUN + b"ProgramDerivedAddress").digest() == creator
        for bump in range(256)
    )


def pool_accounts(ids):
    """The raw pool accounts from a Solana RPC node. One request for up to 100 pools."""
    body = {"jsonrpc": "2.0", "id": 1, "method": "getMultipleAccounts", "params": [ids, {"encoding": "base64"}]}
    request = Request(RPC, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urlopen(request, timeout=30) as response:
        reply = json.load(response)
    if "result" not in reply:
        raise SystemExit(f"Solana RPC error: {reply.get('error')}")
    return {i: b64decode(a["data"][0]) for i, a in zip(ids, reply["result"]["value"]) if a}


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
    pools = [p for p in recent_pools(args.hours, args.min_liquidity, args.limit) if p["id"] not in seen]
    accounts = pool_accounts([p["id"] for p in pools]) if pools else {}
    for pool in pools:
        if pool["id"] not in accounts:
            continue  # the RPC node does not have it yet, the next check will
        seen.add(pool["id"])
        if not opened_by_pumpfun(accounts[pool["id"]]):
            continue
        detail = get(f"/networks/solana/pools/{pool['id']}")  # names and buy/sell counts
        mint = accounts[pool["id"]][43:75]
        token = next(t for t in detail["tokens"] if base58_decode(t["id"]) == mint)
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
    parser.add_argument("--limit", type=int, default=20, help="pools to read per check, up to 100 (default 20)")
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
