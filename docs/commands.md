# 📋 Complete Command List

## 💵 Core Commands

| Command | Aliases | Description | Parameters |
|---------|---------|-------------|------------|
| `!salary` | `!sal`, `!daily`, `!claim` | Claim your daily salary (12h cooldown) | None |
| `!balance` | `!bal`, `!money`, `!cash`, `!wealth` | View your complete financial dashboard | None |
| `!analytics` | `!stats`, `!performance`, `!analysis`, `!metrics` | Advanced performance analytics | None |
| `!help` | `!h`, `!commands`, `!guide` | Interactive help menu with pagination | None |
| `!version` | `!v`, `!info`, `!about`, `!bot` | Show bot version and developer info | None |
| `!leaderboard` | `!ldb`, `!lb`, `!top`, `!rich` | Global net worth rankings | None |
| `!serverleaderboard` | `!sldb`, `!slb`, `!servertop`, `!guild` | Server-specific rankings | None |

## 🏦 Banking Commands

| Command | Aliases | Description | Parameters |
|---------|---------|-------------|------------|
| `!deposit_bank` | `!dbk`, `!bankdeposit`, `!bd` | Deposit money to bank (1% daily interest) | `<amount>` - Amount to deposit (supports k/m/b/t) |
| `!withdraw_bank` | `!wbk`, `!bankwithdraw`, `!bw` | Withdraw money from bank | `<amount>` - Amount to withdraw (supports k/m/b/t) |
| `!deposit_fd` | `!dfd`, `!fd`, `!fixeddeposit`, `!term` | Create fixed deposit (5-10% daily interest) | `<amount>` `[duration]` - Amount & days (1-365, default 7) |
| `!withdraw_fd` | `!wfd`, `!fdwithdraw`, `!fdw` | Withdraw specific FD investment | `[fd_number]` - FD number or all if omitted |
| `!fd_status` | `!fds`, `!fdinfo`, `!myfd`, `!fixedstatus` | Check detailed FD status | None |

## 📊 Stock Trading Commands

| Command | Aliases | Description | Parameters |
|---------|---------|-------------|------------|
| `!stock` | `!price`, `!quote`, `!ticker` | Get current stock price | `<symbol>` - Stock symbol (e.g., AAPL, MSFT) |
| `!invest` | `!inv`, `!buy`, `!purchase`, `!trade` | Invest in stocks with real-time prices | `<symbol>` `<amount>` - Symbol & amount (supports k/m/b/t) |
| `!sell` | `!sellstock`, `!dispose`, `!liquidate` | Sell stocks (shares, $amount, or all) | `<symbol>` `<amount/shares/all>` - What to sell |
| `!portfolio` | `!pf`, `!stocks`, `!holdings`, `!positions` | View detailed portfolio | None |
| `!sales_history` | `!sold`, `!sales`, `!sellhistory`, `!transactions` | View stock sales history | None |
| `!track_stock` | `!track`, `!monitor`, `!watch` | Track stock prices in channel | `<symbol>` - Stock to track |

## 🤖 Automated Trading Commands

| Command | Aliases | Description | Parameters |
|---------|---------|-------------|------------|
| `!auto_trading` | `!autotrade`, `!auto`, `!automation`, `!bot` | Access automation system | None |
| `!add_strategy` | `!addstrat`, `!strategy`, `!addbot` | Add AI trading strategy | `<symbol>` `<budget>` `<type>` - Strategy details |
| `!toggle_trading` | `!toggletrade`, `!toggle`, `!switch` | Enable/disable automation | None |
| `!set_risk` | `!setrisk`, `!risk`, `!limits` | Configure risk management | `<stop%>` `<profit%>` - Risk parameters |
| `!copy_trade` | `!copy`, `!mirror`, `!follow` | Copy another user's strategies | `<@user>` - User to copy |

## 🎰 Casino Commands

| Command | Aliases | Description | Parameters |
|---------|---------|-------------|------------|
| `!casino` | `!gambling`, `!games`, `!lobby`, `!bet` | Access casino lobby | None |
| `!slots` | `!slot`, `!slotmachine`, `!spin` | Play slot machine (min $10) | `<bet>` - Bet amount (supports k/m/b/t) |
| `!dice` | `!diceroll`, `!dices`, `!roll` | Dice prediction game (min $5) | `<bet>` `<high/low>` - Bet & prediction |
| `!roulette` | `!roul`, `!wheel`, `!roul_bet` | Roulette wheel (min $10) | `<bet>` `<type>` - Bet & color/number |
| `!rps` | `!rockpaperscissors`, `!rps_game` | Rock Paper Scissors | `<bet>` `<rock/paper/scissors>` - Bet & choice |
| `!gambling_stats` | `!gamblestats`, `!casinostats`, `!gamestats` | View casino statistics | None |

## 🖼️ NFT Commands

| Command | Aliases | Description |
|---------|---------|-------------|
| `!nft_collection` | `!nfts`, `!collection` | View your NFT collection |
| `!nft_mint` | `!mint` | Mint random NFT ($1,000) |
| `!nft_marketplace` | `!marketplace` | Browse NFT marketplace |
| `!nft_sell` | - | List NFT for sale |

## 🏰 Clan Commands

| Command | Aliases | Description |
|---------|---------|-------------|
| `!clan_create` | `!cc` | Create a new clan |
| `!clan_info` | `!ci`, `!clan` | View clan information |
| `!clan_invite` | `!cinv` | Invite user to clan |
| `!clan_leave` | `!cl` | Leave current clan |
| `!clan_members` | `!cm` | View all clan members |
| `!clan_level` | `!clv` | View clan level and perks |
| `!clan_deposit` | `!cd` | Deposit money to clan bank |
| `!clan_withdraw` | `!cw` | Withdraw from clan bank |
| `!clan_kick` | `!ck` | Kick member (officers+) |
| `!clan_promote` | `!cp` | Promote to officer (leader only) |
| `!clan_demote` | `!cdm` | Demote to member (leader only) |
| `!clan_list` | - | Browse all public clans |
| `!clan_leaderboard` | `!clb` | View clan rankings |
| `!clan_quests` | - | View active clan missions |
| `!clan_rewards` | - | View active clan bonuses |
| `!clan_log` | - | View clan audit log |
| `!clan_toggle_public` | - | Toggle public visibility |

## 🎁 Rewards & Shop Commands

| Command | Aliases | Description |
|---------|---------|-------------|
| `!gems` | - | Check gem balance and history |
| `!daily_gems` | `!dgems` | Claim daily gem bonus |
| `!shop` | `!store` | Interactive lootbox shop |
| `!open_box` | `!openbox` | Open lootboxes |
| `!claim_free_box` | `!freebox` | Claim free milestone boxes |
| `!check_lootboxes` | `!lootboxes` | View lootbox statistics |
| `!lootbox_info` | `!boxinfo` | View lootbox guide |

## 🏆 Achievement Commands

| Command | Aliases | Description |
|---------|---------|-------------|
| `!achievements` | `!achieve` | View your achievements |
| `!my_achievements` | `!myach` | Detailed achievement progress |
| `!achievement_info` | `!achinfo` | Get achievement details |

## 💼 Career Commands

| Command | Aliases | Description |
|---------|---------|-------------|
| `!choose_career` | `!career` | Choose career path |
| `!career_info` | - | View career benefits |

## 🏛️ Server Commands

| Command | Aliases | Description |
|---------|---------|-------------|
| `!serverbank` | `!sb` | View server bank balance |
| `!serverbank_deposit` | `!sbd` | Contribute to server bank |

## 🛠️ Admin Commands

| Command | Aliases | Description |
|---------|---------|-------------|
| `!give_money` | - | Give money to user (Admin only) |
| `!give_stock` | - | Give stock to user (Admin only) |
| `!serverbank_withdraw` | `!sbw` | Withdraw from server bank (Admin only) |
| `!serverbank_pay` | `!sbp` | Pay user from server bank (Admin only) |

## 💰 Money Format Guide

| Input | Value | Example Usage |
|-------|-------|---------------|
| `1000` | $1,000 | `!invest AAPL 1000` |
| `5k` | $5,000 | `!deposit_bank 5k` |
| `2.5m` | $2,500,000 | `!clan_deposit 2.5m` |
| `1b` | $1,000,000,000 | `!give_money @user 1b` |
| `1t` | $1,000,000,000,000 | `!invest TSLA 1t` |

## 🔄 Slash Commands

**All commands are available as slash commands!** Simply use `/command` instead of `!command`.
- you'll know at least if that command is being filled properly or even exists in the first place
- slash commands are cool
- it was a pain in the ahh to integrate commands to slash commands

**Examples:**
- `/salary` - Claim salary with modern UI
- `/balance` - Interactive financial dashboard
- `/invest AAPL 1000` - Stock investment with autocomplete
- `/clan_create MyGuild MGLD` - Create clan with parameters

**Benefits:**
- ✅ Auto-completion and parameter hints
- ✅ Better user interface
- ✅ Ephemeral responses (private when needed)
- ✅ Rich embed formatting
