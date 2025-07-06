# GetAlife Discord Bot 🚀

[![Version](https://img.shields.io/badge/version-1.0.0--beta-blue.svg)](https://github.com/lp5x/GetAlife)
[![Discord](https://img.shields.io/badge/Discord-Bot-7289DA.svg)](https://discord.com)
[![Python](https://img.shields.io/badge/Python-3.8+-green.svg)](https://python.org)

A comprehensive Discord bot for financial simulation, stock trading, NFTs, casino games, and automated trading strategies.

## 📋 Table of Contents

- [Features](#features)
- [Installation](#installation)
- [Commands](#commands)
- [Automated Trading System](#automated-trading-system)
- [Technical Indicators](#technical-indicators)
- [Risk Management](#risk-management)
- [NFT System](#nft-system)
- [Casino Games](#casino-games)
- [Configuration](#configuration)
- [Contributing](#contributing)
- [License](#license)

## ✨ Features

### 💰 Financial System
- **Virtual Economy**: Earn, spend, and manage virtual currency
- **Stock Trading**: Real-time stock market integration with live data
- **Portfolio Management**: Track investments and performance
- **Fixed Deposits**: Earn interest on time-locked investments
- **Leaderboards**: Global and server-specific wealth rankings

### 🤖 Automated Trading System
- **Multiple Strategies**: Momentum, Mean Reversion, and Breakout strategies
- **Advanced Technical Indicators**: RSI, MACD, Bollinger Bands, SMA, and more
- **Risk Management**: Configurable stop-loss and take-profit levels
- **Real-time Execution**: Automated trading with live market data
- **Performance Analytics**: Track strategy performance and statistics

### 🎨 NFT Marketplace
- **Minting System**: Create unique NFTs with rarity tiers
- **Marketplace**: Buy, sell, and trade NFTs with other users
- **Auctions**: Time-based auction system for rare NFTs
- **Collection Management**: View and manage your NFT portfolio

### 🎲 Casino Games
- **Slots**: Classic slot machine with various themes
- **Dice**: Simple dice rolling games with multipliers
- **Roulette**: European roulette with comprehensive betting options
- **Statistics**: Track your gambling performance and winnings

### 🛡️ Security & Analytics
- **Fraud Detection**: Advanced monitoring for suspicious activities
- **User Analytics**: Comprehensive performance tracking
- **Admin Controls**: Moderation and management tools

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- Discord Bot Token
- Firebase Realtime Database
- Finnhub API Key

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/lp5x/GetAlife.git
   cd GetAlife
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Environment Configuration**
   Create a `.env` file in the project root:
   ```env
   DISCORD_TOKEN=your_discord_bot_token
   FIREBASE_URL=your_firebase_database_url
   FINNHUB_API_KEY=your_finnhub_api_key
   ```

4. **Firebase Setup**
   - Create a Firebase project
   - Enable Realtime Database
   - Download the service account key as `firebase_key.json`
   - Place it in the project root

5. **Run the bot**
   ```bash
   python bot.py
   ```

## 📝 Commands

### General Commands
- `/help` - Display all available commands
- `/leaderboard` - View wealth rankings
- `/profile [user]` - View user profile and stats
- `/balance` - Check your current balance

### Trading Commands
- `/invest <symbol> <amount>` - Invest in stocks
- `/withdraw <symbol> <amount>` - Sell stocks
- `/portfolio` - View your stock portfolio
- `/track <symbol>` - Track stock prices
- `/deposit <amount> <duration>` - Create fixed deposit

### Automated Trading
- `/add_strategy <symbol> <budget> <type>` - Add trading strategy
- `/toggle_trading` - Enable/disable automated trading
- `/trading_status` - View trading system status
- `/set_risk <stop_loss> <take_profit>` - Configure risk management

### NFT Commands
- `/mint_nft` - Mint a new NFT
- `/my_nfts` - View your NFT collection
- `/nft_marketplace` - Browse NFT marketplace
- `/list_nft <token_id> <price>` - List NFT for sale

### Casino Commands
- `/slots <amount>` - Play slot machine
- `/dice <amount> <prediction>` - Roll dice
- `/roulette <amount> <bet_type> <bet_value>` - Play roulette

## 🤖 Automated Trading System

The bot features a sophisticated automated trading system that executes trades based on predefined strategies:

### Available Strategies

#### 1. **Momentum Strategy**
- Identifies trends in stock price movements
- Buys when upward momentum is detected
- Sells when momentum weakens or reverses

#### 2. **Mean Reversion Strategy**
- Assumes prices will return to their historical average
- Buys when prices are below average
- Sells when prices exceed average

#### 3. **Breakout Strategy**
- Detects when stock prices break through resistance levels
- Initiates positions on confirmed breakouts
- Uses volume confirmation for signal validation

### Strategy Configuration

```
/add_strategy AAPL 1000 momentum
/add_strategy TSLA 500 mean_reversion
/add_strategy GOOGL 2000 breakout
```

## 📊 Technical Indicators

The bot implements advanced technical analysis indicators:

### Implemented Indicators

- **RSI (Relative Strength Index)**: Measures overbought/oversold conditions
- **MACD (Moving Average Convergence Divergence)**: Trend-following momentum indicator
- **Bollinger Bands**: Volatility bands around moving averages
- **SMA (Simple Moving Average)**: Trend identification
- **Volume Analysis**: Confirms price movements
- **Volatility Calculations**: Risk assessment

### Usage in Strategies

Each strategy uses multiple indicators for decision-making:
- RSI values above 70 indicate overbought conditions
- MACD crossovers signal trend changes
- Bollinger Band touches suggest reversal points
- Volume spikes confirm breakout validity

## 🛡️ Risk Management

### Configurable Parameters

Users can set personal risk management rules:

```
/set_risk 5 10
```
- **Stop Loss**: Maximum loss percentage (5%)
- **Take Profit**: Target profit percentage (10%)

### Built-in Safety Features

- **Position Sizing**: Automatic calculation based on account size
- **Maximum Drawdown**: Limits on consecutive losses
- **Volatility Adjustment**: Position sizes adjust to market volatility
- **Diversification**: Limits on single stock exposure

## 🎨 NFT System

### Rarity Tiers
- **Common**: 60% chance
- **Uncommon**: 25% chance
- **Rare**: 10% chance
- **Epic**: 4% chance
- **Legendary**: 1% chance

### Marketplace Features
- **Direct Sales**: Fixed price listings
- **Auctions**: Time-based bidding system
- **Collection Browsing**: Filter by rarity and price
- **Transfer System**: Gift NFTs to other users

## 🎲 Casino Games

### Slot Machine
- Multiple paylines and symbols
- Progressive jackpots
- Bonus rounds and multipliers

### Dice Game
- Predict dice outcomes
- Multiple betting options
- Configurable multipliers

### Roulette
- European-style roulette wheel
- Inside and outside bets
- Comprehensive payout system

## ⚙️ Configuration

### Bot Settings
- Customize command prefixes
- Set cooldown periods
- Configure rate limits

### Database Structure
```json
{
  "users": {
    "user_id": {
      "wallet": 1000,
      "stocks": {},
      "auto_trading": {
        "enabled": true,
        "strategies": [],
        "risk_management": {
          "stop_loss": 0.05,
          "take_profit": 0.10
        }
      },
      "nfts": [],
      "casino_stats": {}
    }
  }
}
```

## 📈 Performance Analytics

### User Analytics
- Portfolio performance tracking
- Strategy success rates
- Risk-adjusted returns
- Trading history

### System Analytics
- Total trades executed
- Average profit margins
- Popular strategies
- Market correlation analysis

## 🔧 Development Status

**Current Version**: 1.0.0-beta  
**Previous Version**: 0.69.420-pre alpha

### Recent Updates
- ✅ Advanced technical indicators (RSI, MACD, Bollinger Bands)
- ✅ Enhanced risk management system
- ✅ Improved automated trading logic
- ✅ Position sizing algorithms
- ✅ Performance analytics dashboard
- ✅ NFT marketplace enhancements
- ✅ Casino game improvements
- ✅ Security monitoring system

### Upcoming Features
- 🔄 Strategy backtesting capabilities
- 🔄 Paper trading mode
- 🔄 Advanced portfolio optimization
- 🔄 Social trading features
- 🔄 Mobile app integration

## 🤝 Contributing

### Core Team
- **lp5x** - Original Owner & System Architecture
- **itz-affan** - Lead Developer & Feature Implementation

### How to Contribute
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

### Development Guidelines
- Follow PEP 8 style guide
- Write comprehensive docstrings
- Include unit tests for new features
- Update documentation

## 📞 Support

### Getting Help
- Use `/help` command in Discord
- Check the documentation
- Report issues on GitHub
- Join our Discord server

### Known Issues
- Bot currently in development phase
- Some features may have bugs
- Performance optimization ongoing

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🏆 Acknowledgments

- Discord.py community for the excellent framework
- Finnhub for real-time market data
- Firebase for reliable database services
-Special mention to itz-affan for the exceptional work

---

**FE!N FE!N FE!N FE!N** 🎵

*Get a life, invest in stocks, earn money, flex your net worth!*

[![GitHub](https://img.shields.io/badge/GitHub-GetAlife-181717.svg)](https://github.com/lp5x/GetAlife)
[![Discord](https://img.shields.io/badge/Discord-Join%20Server-7289DA.svg)](https://discord.gg/your-server)
