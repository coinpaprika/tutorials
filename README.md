# Tutorials Repository - Learn to Use DexPaprika API

Welcome to the **DexPaprika API Tutorials** repository! This is your go-to resource for learning how to leverage the **DexPaprika API**, the latest product from **CoinPaprika**, to fetch and analyze token data.

## What You'll Find Here
- Step-by-step tutorials to help you navigate through our API
- Code snippets and examples demonstrating how to interact with the API
- Best practices for querying blockchain networks and filtering responses

## Quick Start
1. Clone the repository:
   ```sh
   git clone https://github.com/coinpaprika/tutorials.git
   ```
2. Navigate to the tutorial folder of your choice and follow the README inside.

## Try the API in 10 seconds
No API key, no signup. List the supported chains, then grab the top pools on one:

```sh
# All supported networks
curl "https://api.dexpaprika.com/networks"

# Top liquidity pools on Ethereum
curl "https://api.dexpaprika.com/networks/ethereum/pools/search?limit=5"
```

That second call returns the top Ethereum pools (Uniswap, USDC/USDT, etc.) with live volume, price, and the token pair. From here, the tutorials below build real apps on top of these endpoints.

## Tutorials Directory
Below is a list of available tutorials in this repository:

| Tutorial Name | Description |
|-----------------|--------------|
| [**getting-started/**](getting-started/) | Learn how to retrieve the price of any token using DexPaprika API. |
| [**crypto-alert-bot/**](crypto-alert-bot/) | Learn how build an Alert System with Telegram & DexPaprika! |
| [**technical-indicators-agent/**](technical-indicators-agent/) | Feed an AI trading agent with RSI, MACD and Bollinger Bands computed by the API. |
| [**pumpfun-graduates/**](pumpfun-graduates/) | List Pump.fun tokens that moved to PumpSwap and still have liquidity. One Python file. |

## Resources
**Watch the Video Tutorials:** [Our Channel](https://www.youtube.com/@coinpaprika_com)  
**API Documentation:** [DexPaprika Docs](https://docs.dexpaprika.com/introduction)  
**Join our Discord for Feedback & Questions:** [Discord](https://discord.gg/DhJge5TUGM)  

No key is needed to start, and a free key from [console.dexpaprika.com](https://console.dexpaprika.com) raises the limits. Plans are on [pricing](https://dexpaprika.com/api/pricing). Test it out and share your feedback with us!

## More from CoinPaprika and DexPaprika

- MCP servers for AI assistants: [dexpaprika-mcp](https://github.com/coinpaprika/dexpaprika-mcp) for DEX data across 35 chains, [coinpaprika-mcp](https://github.com/coinpaprika/coinpaprika-mcp) for market data on 12,000+ coins
- Command line: [dexpaprika-cli](https://github.com/coinpaprika/dexpaprika-cli), [coinpaprika-cli](https://github.com/coinpaprika/coinpaprika-cli)
- DexPaprika SDKs: [Python](https://github.com/coinpaprika/dexpaprika-sdk-python), [TypeScript](https://github.com/coinpaprika/dexpaprika-sdk-ts), [Go](https://github.com/coinpaprika/dexpaprika-sdk-go), [PHP](https://github.com/coinpaprika/dexpaprika-sdk-php), [Rust](https://github.com/coinpaprika/dexpaprika-sdk-rust)
- CoinPaprika clients: [Node.js](https://github.com/coinpaprika/coinpaprika-api-nodejs-client), [Python](https://github.com/coinpaprika/coinpaprika-api-python-client), [Go](https://github.com/coinpaprika/coinpaprika-api-go-client), [Swift](https://github.com/coinpaprika/coinpaprika-api-swift-client), [Kotlin](https://github.com/coinpaprika/coinpaprika-api-kotlin-client), [PHP](https://github.com/coinpaprika/coinpaprika-api-php-client)
- [Claude Code skills](https://github.com/coinpaprika/skills) for both APIs

If this repo saves you time, a star on GitHub helps other developers find it.
