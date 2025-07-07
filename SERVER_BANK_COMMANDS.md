# GetAlife Bot - Advanced Systems Guide

## Overview
This guide covers the advanced systems in GetAlife Bot, including the Server Bank system for community funds management and the comprehensive Lootbox Shop system for premium rewards.

# Server Bank System

The Server Bank system allows users to contribute money to a shared server fund that admins can manage. This creates a community pool of funds for server events, giveaways, or other server activities.

## Commands

### View Server Bank
**Slash:** `/serverbank`  
**Prefix:** `!serverbank`, `!sb`, `!sbank`  
**Description:** View the current server bank balance, top contributors, and statistics.  
**Permissions:** All users

**Example:**
```
/serverbank
!sb
```

**Features:**
- Shows current server bank balance
- Lists top 5 contributors with their contribution amounts
- Displays total number of contributors and total deposited amount
- Beautiful embed with server statistics

---

### Deposit to Server Bank
**Slash:** `/serverbank_deposit <amount>`  
**Prefix:** `!serverbank_deposit <amount>`, `!sbd <amount>`, `!sbdeposit <amount>`  
**Description:** Deposit money from your wallet to the server bank.  
**Permissions:** All users

**Examples:**
```
/serverbank_deposit 5000
!sbd 2.5k
!sbdeposit 1m
```

**Features:**
- Supports amount parsing with k/m/b/t suffixes
- Validates user has sufficient wallet funds
- Tracks individual user contributions
- Updates server bank balance
- Shows updated balances after deposit

---

### Withdraw from Server Bank (Admin Only)
**Slash:** `/serverbank_withdraw <amount>`  
**Prefix:** `!serverbank_withdraw <amount>`, `!sbw <amount>`, `!sbwithdraw <amount>`  
**Description:** Withdraw money from the server bank to admin's wallet.  
**Permissions:** Admin only

**Examples:**
```
/serverbank_withdraw 10000
!sbw 5k
!sbwithdraw 2.5m
```

**Features:**
- Admin-only command with permission checking
- Validates sufficient server bank funds
- Transfers money to admin's wallet
- Shows updated balances after withdrawal
- Ephemeral response for privacy (slash command)

---

### Pay from Server Bank (Admin Only)
**Slash:** `/serverbank_pay <user> <amount>`  
**Prefix:** `!serverbank_pay <user> <amount>`, `!sbp <user> <amount>`, `!sbpay <user> <amount>`  
**Description:** Pay a user directly from the server bank.  
**Permissions:** Admin only

**Examples:**
```
/serverbank_pay @user123 5000
!sbp @winner 10k
!sbpay @event_participant 2.5k
```

**Features:**
- Admin-only command for server management
- Direct payment from server bank to user's wallet
- Supports user mentions and user objects
- Validates sufficient server bank funds
- Public announcement of payment (good for transparency)

---

## Data Structure

### Server Bank Data (stored per guild)
```json
{
  "serverbank": 150000,
  "contributors": {
    "user_id_1": 50000,
    "user_id_2": 75000,
    "user_id_3": 25000
  }
}
```

### User Data Enhancement
```json
{
  "social": {
    "serverbank_contributions": 50000
  }
}
```

## Permissions

### Admin Users
- Can withdraw from server bank
- Can pay users from server bank
- Can view all server bank information

### Regular Users
- Can view server bank balance and statistics
- Can deposit to server bank
- Can see their own contribution total

## Error Handling

- **Insufficient Funds:** Clear error message with current balance
- **Invalid Amount:** Helpful error with format examples
- **Permission Denied:** Clear authorization error for admin commands
- **Server Errors:** Graceful error handling with user-friendly messages

## Use Cases

1. **Community Events:** Server members contribute to prize pools
2. **Giveaways:** Admins can pay winners from the community fund
3. **Server Improvements:** Collect funds for server boosting or bot hosting
4. **Charity Drives:** Organize community fundraising within the server
5. **Gaming Tournaments:** Prize pools funded by participants

## Security Features

- Admin commands restricted to authorized user IDs
- All transactions are logged and tracked
- Individual contribution tracking for transparency
- Input validation and sanitization
- Comprehensive error handling

---

# 🛒 Lootbox Shop System

## Overview
The Lootbox Shop is an advanced interactive system that allows users to purchase premium lootboxes with guaranteed rewards. It features a modern Discord UI with buttons, modals, and comprehensive analytics.

## Shop Commands

### Interactive Shop Interface
**Slash:** `/shop`  
**Prefix:** `!shop`, `!store`, `!lootshop`  
**Description:** Open the interactive lootbox shop with advanced navigation and purchase options.  
**Permissions:** All users

**Features:**
- Paginated display of lootbox tiers (3 per page)
- Real-time ROI calculations for each tier
- Quick Buy modal for bulk purchases
- Direct access to free box claims
- Personal statistics dashboard
- Navigation buttons with smart state management

---

### Open Lootboxes
**Slash:** `/open_box <box_type> <currency>`  
**Prefix:** `!open_box <type> [currency]`, `!openbox`, `!box`  
**Description:** Open specific lootbox types with choice of payment method.  
**Permissions:** All users

**Available Types:**
- `starter` - Entry-level box ($250 or Free)
- `bronze` - Basic tier ($500 / 15 gems)
- `silver` - Intermediate tier ($2,000 / 50 gems)
- `gold` - Advanced tier ($5,000 / 120 gems)
- `platinum` - Premium tier ($12,000 / 250 gems)
- `diamond` - Elite tier ($25,000 / 500 gems)
- `mythic` - Ultimate tier ($50,000 / 1,000 gems)

**Payment Options:**
- `wallet` - Pay with wallet money (default)
- `gems` - Pay with gems (better value)

**Examples:**
```
/open_box gold gems
!open_box platinum wallet
!box starter
```

---

### Claim Free Boxes
**Slash:** `/claim_free_box`  
**Prefix:** `!claim_free_box`, `!freebox`, `!claimbox`  
**Description:** Claim free lootboxes based on achievements and milestones.  
**Permissions:** All users

**Free Box Sources:**
- Weekly free starter boxes
- Salary streak milestone rewards
- Achievement unlocks
- Special event bonuses

---

### Lootbox Information
**Slash:** `/lootbox_info`  
**Prefix:** `!lootbox_info`, `!boxinfo`, `!lootboxes`  
**Description:** Display comprehensive guide to all lootbox tiers and rewards.  
**Permissions:** All users

**Information Includes:**
- Detailed tier breakdown with pricing
- Expected value calculations
- NFT drop chances per tier
- Optimal purchasing strategies
- Progress tracking suggestions

---

## Lootbox Tier System

### Tier Breakdown

| Tier | Wallet Cost | Gem Cost | NFT Chance | Rarity | Gem Range | Coin Range |
|------|-------------|----------|------------|--------|-----------|------------|
| 📦 Starter | $250 | Free | 30% | Common | 5-15 | $50-200 |
| 🟫 Bronze | $500 | 15 | 40% | Uncommon | 8-20 | $100-400 |
| ⚪ Silver | $2,000 | 50 | 55% | Uncommon | 20-40 | $500-1,500 |
| 🟡 Gold | $5,000 | 120 | 70% | Rare | 35-75 | $2,000-8,000 |
| 🔘 Platinum | $12,000 | 250 | 85% | Epic | 75-150 | $5,000-15,000 |
| 💎 Diamond | $25,000 | 500 | 95% | Legendary | 150-300 | $10,000-30,000 |
| 🌟 Mythic | $50,000 | 1,000 | 99% | Mythic | 300-600 | $25,000-75,000 |

### ROI Analysis

**Gem Value Assumption:** 1 gem = $50 market value

- **Bronze:** ≈+60% ROI (gems), ≈+20% ROI (wallet)
- **Silver:** ≈+85% ROI (gems), ≈+25% ROI (wallet)
- **Gold:** ≈+120% ROI (gems), ≈+35% ROI (wallet)
- **Platinum:** ≈+180% ROI (gems), ≈+45% ROI (wallet)
- **Diamond:** ≈+250% ROI (gems), ≈+60% ROI (wallet)
- **Mythic:** ≈+400% ROI (gems), ≈+80% ROI (wallet)

*Note: ROI calculations include average gem/coin rewards plus expected NFT values*

---

## Advanced Shop Features

### Interactive UI Components

#### Shop Navigation
- **Previous/Next Buttons:** Navigate through lootbox tiers
- **Smart Pagination:** Displays 3 boxes per page with optimal layout
- **Dynamic Button States:** Automatically disable navigation at boundaries

#### Quick Buy Modal
- **Bulk Purchasing:** Buy 1-50 boxes in a single transaction
- **Payment Selection:** Choose between wallet money or gems
- **Real-time Validation:** Instant feedback on availability and costs
- **Consolidated Results:** Streamlined reward display for bulk purchases

#### Statistics Dashboard
- **Purchase History:** Track all lootbox purchases by type
- **Spending Analysis:** Monitor total wallet and gem expenditures
- **Performance Metrics:** Calculate ROI and reward efficiency
- **Progress Tracking:** Compare against other shop users

### Rarity Boosting System

**Premium Tier Benefits:**
- **Platinum Boxes:** Guaranteed Rare/Epic/Legendary NFTs
- **Diamond Boxes:** Guaranteed Epic/Legendary/Mythic NFTs
- **Mythic Boxes:** Guaranteed Legendary/Mythic NFTs

**Boost Mechanics:**
- Higher tier purchases override base NFT rarity rolls
- Progressive scaling ensures premium value
- Stacking bonuses for consecutive premium purchases

### Free Box Reward System

**Weekly Free Boxes:**
- One free starter box per week per user
- Automatic reset every 7 days
- Includes standard starter box rewards

**Milestone Rewards:**
- Salary streak bonuses (Bronze boxes at 7+ days)
- Achievement unlocks (Silver/Gold boxes)
- Net worth milestones (Premium tier access)

---

## Data Structure

### User Lootbox Data
```json
{
  "gems": 1250,
  "lootbox_stats": {
    "starter": 5,
    "bronze": 12,
    "silver": 8,
    "gold": 3,
    "platinum": 1
  },
  "free_boxes": {
    "last_weekly_claim": "2025-01-07T12:00:00Z",
    "streak_boxes_claimed": ["2025-01-01", "2025-01-03"],
    "achievement_boxes_claimed": ["first_million", "nft_collector"]
  }
}
```

### Shop Analytics
```json
{
  "total_boxes_opened": 29,
  "total_wallet_spent": 45000,
  "total_gems_spent": 485,
  "nfts_obtained_from_boxes": 18,
  "favorite_tier": "bronze",
  "roi_tracking": {
    "gems_earned": 650,
    "coins_earned": 52000,
    "nft_value_estimated": 125000
  }
}
```

---

## Usage Strategies

### For New Users
1. **Start with Free Boxes:** Claim weekly free starter boxes
2. **Build Gem Reserve:** Use daily gem claims to accumulate currency
3. **Bronze Tier Focus:** Best entry-level ROI for beginners
4. **Track Statistics:** Monitor spending and rewards through shop interface

### For Intermediate Users
1. **Silver/Gold Optimization:** Focus on mid-tier boxes for consistent returns
2. **Payment Method Strategy:** Use gems for premium tiers, wallet for daily boxes
3. **Bulk Purchasing:** Take advantage of bulk buy efficiency
4. **Achievement Hunting:** Target milestones for free premium boxes

### For Advanced Users
1. **Mythic Tier Investment:** Maximum ROI with highest risk tolerance
2. **Portfolio Diversification:** Mix of gem and wallet purchases across tiers
3. **Market Timing:** Purchase during special events or bonus periods
4. **Statistics Optimization:** Use dashboard to refine purchasing strategy

---

## Error Handling & Validation

### Input Validation
- Box type verification against available tiers
- Quantity limits (1-50 for bulk purchases)
- Payment method validation
- Sufficient funds checking

### Error Messages
- Clear, actionable error descriptions
- Suggested alternatives when possible
- Balance information for insufficient funds
- Helpful tips for new users

### Safety Features
- Confirmation for large purchases
- Undo prevention (purchases are final)
- Rate limiting for rapid purchases
- Fraud detection integration

---

## Integration with Other Systems

### NFT Marketplace
- Lootbox NFTs automatically added to collection
- Immediate marketplace listing capability
- Rarity boost integration with marketplace pricing

### Achievement System
- Lootbox purchase milestones unlock achievements
- Free box rewards for achievement completion
- Progress tracking for collection-based achievements

### Economy Integration
- Gem earning through salary streaks
- Wallet integration with banking system
- Balance checking across all currency types

### Analytics Dashboard
- Purchase patterns included in user analytics
- ROI tracking in performance reports
- Spending behavior analysis for system optimization
