# Server Bank System Commands

## Overview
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
