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
- **Virtual Economy**: Earn salary every 12 hours with streak bonuses
- **Banking System**: Deposit and withdraw from secure bank accounts
- **Fixed Deposits**: Time-locked investments with higher returns (5-10% daily)
- **Stock Trading**: Real-time stock market integration with live data from Finnhub
- **Portfolio Management**: Track investments and performance with detailed analytics
- **Leaderboards**: Global and server-specific wealth rankings
- **Server Banking**: Community funds that admins can manage

### 🤖 Automated Trading System
- **Multiple Strategies**: Momentum, Mean Reversion, and Breakout strategies
- **Advanced Technical Indicators**: RSI, MACD, Bollinger Bands, SMA, and more
- **Risk Management**: Configurable stop-loss and take-profit levels
- **Real-time Execution**: Automated trading with live market data
- **Performance Analytics**: Track strategy performance and statistics
- **Copy Trading**: Copy successful traders' strategies

### 🎨 NFT Marketplace
- **Minting System**: Create unique NFTs with 6 rarity tiers (Common to Mythic)
- **4 Collections**: CryptoAnimals, DigitalArt, GameItems, VirtualReal
- **Global Marketplace**: Buy, sell, and trade NFTs with all users
- **Collection Management**: View and manage your NFT portfolio
- **Rarity-based Pricing**: Values from $100 (Common) to $250,000 (Mythic)

### 🎲 Casino Games
- **Slots**: 7-symbol slot machine with up to 100x multipliers
- **Dice**: High/Low prediction game with 2x payouts
- **Roulette**: European roulette with comprehensive betting (2x-36x payouts)
- **Statistics**: Track your gambling performance and winnings
- **Responsible Gaming**: Built-in limits and performance tracking

### 🏆 Achievement System
- **Unlockable Badges**: Earn achievements for various milestones
- **Progress Tracking**: Detailed achievement progress monitoring
- **Rewards**: Earn bonuses and recognition for accomplishments
- **Social Features**: Compare achievements with other users

### 💎 Gems & Lootboxes
- **Daily Gems**: Claim daily gem bonuses
- **Lootboxes**: Open bronze, silver, and gold lootboxes
- **Special Rewards**: Gem-based reward system
- **History Tracking**: Monitor gem earnings and spending

### 🛡️ Security & Analytics
- **Fraud Detection**: Advanced monitoring for suspicious activities
- **User Analytics**: Comprehensive performance tracking
- **Admin Controls**: Moderation and management tools
- **Interactive UI**: Modern Discord UI with buttons and modals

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

### 💵 Core Commands
- `!help` - Display comprehensive help menu with pagination
- `!salary` / `!sal` - Claim your salary (12h cooldown, streak bonus)
- `!balance` / `!bal` - Show your elite financial dashboard
- `!analytics` / `!stats` / `!performance` - Advanced performance analytics
- `!leaderboard` / `!ldb` - Global net worth rankings
- `!serverleaderboard` / `!sldb` - Server-specific rankings

### 🏦 Banking Commands
- `!deposit_bank` / `!dbk <amount>` - Deposit money to bank
- `!withdraw_bank` / `!wbk <amount>` - Withdraw money from bank
- `!deposit_fd` / `!dfd <amount> [duration]` - Create fixed deposit (7-365 days)
- `!withdraw_fd` / `!wfd [fd_number]` - Withdraw specific FD
- `!fd_status` / `!fds` - Check detailed FD status

### 📊 Stock Trading Commands
- `!stock <symbol>` - Get current stock price
- `!invest` / `!inv <symbol> <amount>` - Invest in stocks
- `!sell <symbol> <shares>` - Sell stock shares
- `!portfolio` / `!pf` - View detailed portfolio
- `!track_stock <symbol>` - Track stock prices in channel

### 🤖 Automated Trading
- `!auto_trading` / `!autotrading` / `!autotrade` - Access automation system
- `!add_strategy` / `!addstrat <symbol> <budget> <type>` - Add AI strategy
- `!toggle_trading` / `!toggletrade` - Enable/disable automation
- `!set_risk` / `!setrisk` / `!risk_management <stop%> <profit%>` - Configure risk
- `!copy_trade <user>` - Copy another user's trading strategies

### 🇺🗸 NFT Commands
- `!nft_collection` / `!nfts` / `!collection` - View your collection
- `!nft_mint` / `!mint` - Mint random NFT ($1,000)
- `!nft_marketplace` / `!marketplace` / `!market` - Browse marketplace
- `!nft_sell <id> <price>` - List NFT for sale

### 🎲 Casino Commands
- `!casino` / `!gambling` / `!games` - Access casino lobby
- `!slots` / `!slot <bet>` - Slot machine (min $10)
- `!dice` / `!diceroll <bet> <high/low>` - Dice prediction (min $5)
- `!roulette` / `!roul <bet> <type>` - Roulette wheel (min $10)
- `!gambling_stats` / `!gamblingstats` / `!casinostats` - View casino statistics

### 🏆 Achievement & Social Commands
- `!achievements` / `!achieve` / `!badges` - View your achievements
- `!my_achievements` / `!myach` / `!mybadges` - Detailed achievement progress
- `!achievement_info <name>` / `!achinfo` - Get info about specific achievement

### 💎 Gems & Lootboxes
- `!gems` - Check your gem balance & history
- `!daily_gems` / `!dgems` / `!claim_gems` - Claim daily gem bonus
- `!open_box <type>` - Open lootboxes (bronze/silver/gold)

### 🏦 Server Bank Commands
- `!serverbank` / `!sb` / `!sbank` - View server bank balance & contributors
- `!serverbank_deposit <amount>` / `!sbd` / `!sbdeposit` - Contribute to server bank

### 🔧 Admin Commands (Restricted)
- `!give_money <user> <amount>` - Give money to user (wallet)
- `!give_stock <user> <symbol> <amount>` - Give stock investment to user
- `!serverbank_withdraw <amount>` / `!sbw` / `!sbwithdraw` - Withdraw from server bank
- `!serverbank_pay <user> <amount>` / `!sbp` / `!sbpay` - Pay user from server bank
- `/stock_split <symbol> <ratio>` - Trigger a stock split

### 💱 Slash Commands
All prefix commands are also available as slash commands (e.g., `/balance`, `/slots`, `/nft_mint`)

### 💰 Money Formats
- `1000` = $1,000
- `5k` = $5,000  
- `2.5m` = $2,500,000
- `1b` = $1,000,000,000
- `1t` = $1,000,000,000,000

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
- **Common**: 55.6% chance (Base Value: $100)
- **Uncommon**: 27.8% chance (Base Value: $500)
- **Rare**: 11.1% chance (Base Value: $2,000)
- **Epic**: 4.4% chance (Base Value: $10,000)
- **Legendary**: 1.7% chance (Base Value: $50,000)
- **Mythic**: 0.6% chance (Base Value: $250,000)

### Collections
- **CryptoAnimals**: Digital pets and creatures
- **DigitalArt**: Artistic masterpieces and designs
- **GameItems**: Virtual gaming equipment and items
- **VirtualReal**: Virtual real estate and properties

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
- ✅ Server Banking System - Community funds with admin controls
- ✅ Achievement System - Unlockable badges and progress tracking
- ✅ Gems & Lootboxes - Daily gems and reward boxes
- ✅ Copy Trading - Copy successful traders' strategies
- ✅ Enhanced Help Command - Comprehensive paginated help menu
- ✅ Advanced technical indicators (RSI, MACD, Bollinger Bands)
- ✅ Enhanced risk management system
- ✅ Improved automated trading logic
- ✅ Position sizing algorithms
- ✅ Performance analytics dashboard
- ✅ NFT marketplace enhancements with 6 rarity tiers
- ✅ Casino game improvements with detailed statistics
- ✅ Security monitoring system
- ✅ Interactive UI with Discord buttons and modals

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
