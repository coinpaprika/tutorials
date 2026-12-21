# Pump.fun graduation tracker

Lists tokens that finished the Pump.fun bonding curve, moved to PumpSwap and still have liquidity. One Python file, no packages to install.

![Terminal recording: the script lists recent PumpSwap pools with age, symbol, liquidity, 24h volume, 1h change and buy and sell counts](demo.gif)

Sort new PumpSwap pools by volume and the top of the list is often pools that traded millions and now hold almost nothing. The script asks for a minimum liquidity instead, and puts a `!` next to pools with many buys and almost no sells in the last hour.

## Run it

```sh
export DEXPAPRIKA_API_KEY=your_free_key   # from console.dexpaprika.com
python graduates.py
```

Python 3.11 or newer. Options:

```sh
python graduates.py --hours 6 --min-liquidity 50000   # a shorter window, deeper pools
python graduates.py --limit 100                       # read more pools
python graduates.py --watch 300                       # check every 5 minutes, print only new ones
```

## How it works

1. One call to [`/networks/solana/pools/search`](https://docs.dexpaprika.com/tutorials/pool-filtering) with `dex_name=pumpswap`, `created_after` and `liquidity_usd_min`.
2. Pools are kept when they pair SOL with a mint that ends in `pump`. Anyone can open a PumpSwap pool, and this ending is how Pump.fun mints normally look. It is a heuristic: a copycat can grind the same ending.
3. One call per kept pool for the token name and the buys and sells of the last hour.

Without a Dev plan or higher, search leaves out pools created in the last hour, so the newest row is at least an hour old. Limits are on the [rate limits page](https://docs.dexpaprika.com/knowledge-base/rate-limits) and plans on [pricing](https://dexpaprika.com/api/pricing).

Neither the liquidity nor a missing `!` makes a token safe. Liquidity can leave at any time, and the `!` only says that there was less than one sell for every ten buys: bots buying in a loop, or a token that holders cannot sell. For research only, nothing here is financial advice.
