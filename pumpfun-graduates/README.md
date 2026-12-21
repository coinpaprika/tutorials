# Pump.fun graduation tracker

Lists tokens that finished the Pump.fun bonding curve, moved to PumpSwap and still have liquidity. It asks Solana who opened each pool, so pools that only look like graduations are left out. One Python file, no packages to install.

![Terminal recording: the script lists recent PumpSwap pools with age, symbol, liquidity, 24h volume, 1h change and buy and sell counts](demo.gif)

Anyone can open a PumpSwap pool. We checked the 3,212 that DexPaprika lists for the 24 hours up to 21:00 UTC on 21 December 2026: Pump.fun had opened 684 of them, about one in five. The others carried 96% of the volume, and at 23:07 UTC nearly all of them held less than 0.001 SOL.

So sorting new pools by volume mostly shows pools that are already empty. The script asks for a minimum liquidity instead, and puts a `!` next to pools with many buys and almost no sells in the last hour.

## Run it

```sh
export DEXPAPRIKA_API_KEY=your_free_key   # from console.dexpaprika.com
python graduates.py
```

Python 3.11 or newer. Options:

```sh
python graduates.py --hours 6 --min-liquidity 50000   # a shorter window, deeper pools
python graduates.py --limit 100                       # read more pools (100 is the most)
python graduates.py --watch 300                       # check every 5 minutes, print only new ones
```

The public RPC node is the default. Set `SOLANA_RPC_URL` to use your own.

## How it works

1. One call to [`/networks/solana/pools/search`](https://docs.dexpaprika.com/tutorials/pool-filtering) with `dex_name=pumpswap`, `created_after` and `liquidity_usd_min`.
2. One `getMultipleAccounts` call to a Solana RPC node for the pool accounts. A graduation is pool number 0, created by an address that only the Pump.fun program can sign for, and `opened_by_pumpfun` recomputes that address. An ending like `pump` in the mint proves nothing: of the 630 pools that paired such a mint with SOL that day, 144 were opened by someone else.
3. One call per kept pool for the token name and the buys and sells of the last hour.

Without a Dev plan or higher, search leaves out pools created in the last hour, so the newest row is at least an hour old. Limits are on the [rate limits page](https://docs.dexpaprika.com/knowledge-base/rate-limits) and plans on [pricing](https://dexpaprika.com/api/pricing).

Neither the liquidity nor a missing `!` makes a token safe. Liquidity can leave at any time, and the `!` only says that there was less than one sell for every ten buys: bots buying in a loop, or a token that holders cannot sell. For research only, nothing here is financial advice.
