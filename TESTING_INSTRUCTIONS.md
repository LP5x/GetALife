# GetALife Discord Bot - Testing Instructions

This document provides comprehensive instructions for testing all Discord bot commands in both prefix and slash formats, with special attention to the help command pagination system.

## 🚀 Phase 1: Setup for Testing

### Prerequisites
1. **Environment Setup**: Ensure `.env` file contains:
   ```
   DISCORD_BOT_TOKEN=your_bot_token_here
   FIREBASE_SERVICE_ACCOUNT_KEY=path_to_service_account.json
   ```

2. **Dependencies**: Install required packages:
   ```bash
   pip install -r requirements.txt
   ```

3. **Discord Server**: Create a test server with:
   - Multiple text channels
   - Multiple test users (or use alts)
   - Bot with Administrator permissions

## 🧪 Phase 2: Automated Testing

### Run the Test Suite
```bash
python test_bot_commands.py
```

This will test:
- ✅ Database connectivity
- ✅ Prefix command registration
- ✅ Slash command registration
- ✅ Help pagination system
- ✅ Interaction helper utilities
- ✅ Module loading status

### Expected Output
```
🚀 Starting comprehensive bot testing...
✓ Database operations: PASS
✓ Prefix commands: 15/16 found
✓ Slash commands: 6/6 found
✓ Help pagination: 8 pages rendered
✓ All modules loaded successfully
```

## 🎮 Phase 3: Manual Discord Testing

### Basic Commands Testing

#### Help Command (Critical)
1. **Prefix Version**: `!help`
   - ✅ Should display paginated help menu
   - ✅ Navigate with ⬅️ ➡️ 🏠 buttons
   - ✅ Test all 8+ pages (Basic, Banking, Casino, Trading, NFTs, Clans, Premium, Quick Reference)
   - ✅ Verify user-specific access (admin pages for admins only)

2. **Slash Version**: `/help`
   - ✅ Same functionality as prefix version
   - ✅ No interaction timeout errors
   - ✅ Proper defer handling for slow responses

#### Core Financial Commands
```bash
# Salary System
!salary          # Claim daily salary
/salary          # Slash version

# Balance Dashboard  
!balance         # View financial overview
/balance         # With interactive refresh button

# Version Info
!version         # Bot information
/version         # Developer details
```

#### Banking & Investment Commands
```bash
# Basic Banking
!dbk 1000        # Deposit $1000 to bank
!wbk 500         # Withdraw $500 from bank

# Fixed Deposits
!dfd 2000 30     # Create 30-day FD with $2000
!fds             # Check FD status
!wfd 1           # Withdraw first FD

# Analytics
!analytics       # Performance metrics
```

#### Stock Trading Commands
```bash
# Manual Trading
!stock AAPL      # Get Apple stock price
!invest AAPL 1000 # Invest $1000 in Apple
!portfolio       # View portfolio
!sell AAPL all   # Sell all Apple shares

# Automated Trading
!autotrade       # Access automation dashboard
!add_strategy TSLA 2000 momentum
!toggle_trading  # Enable/disable automation
```

#### Casino & Gaming Commands
```bash
# Casino Games
!casino          # Gaming lobby
!slots 100       # Play slots with $100 bet
!dice 50 high    # Dice game - predict high
!roulette 25 red # Roulette on red
!rps 75 rock     # Rock Paper Scissors
```

### Advanced Features Testing

#### Leaderboards
```bash
!leaderboard     # Global rankings
!serverleaderboard # Server-specific rankings
/leaderboard     # Slash version with buttons
```

#### Clan System (if enabled)
```bash
!create_clan TestClan    # Create test clan
!join_clan TestClan      # Join clan
!clan_info              # View clan details
!clan_members           # List members
!leave_clan             # Leave clan
```

## 🔍 Phase 4: Error Handling Testing

### Interaction Timeout Testing
1. Simulate slow responses (>3 seconds)
2. Verify automatic `defer()` functionality
3. Test fallback error messages

### Database Error Testing
1. Disconnect database temporarily
2. Test graceful degradation
3. Verify error logging and user feedback

### Edge Cases
```bash
# Invalid inputs
!salary           # When on cooldown
!invest INVALID 100 # Invalid stock symbol  
!dbk -500         # Negative amounts
!sell AAPL 999999 # More shares than owned
```

## 📊 Phase 5: Performance & Load Testing

### Concurrent Usage
1. Multiple users running commands simultaneously
2. Stress test help pagination with multiple users
3. Database performance under load

### Memory & Resource Monitoring
1. Monitor bot memory usage over time
2. Check for memory leaks in interaction handlers
3. Validate database connection pooling

## ✅ Phase 6: Validation Checklist

### Help System Validation
- [ ] All pages render correctly
- [ ] Navigation buttons work properly  
- [ ] Dynamic command discovery based on loaded modules
- [ ] Proper color coding and formatting
- [ ] Footer information displays correctly
- [ ] Timeout handling works (300s timeout)

### Command Functionality
- [ ] All prefix commands respond correctly
- [ ] All slash commands work without errors
- [ ] Proper error messages for invalid inputs
- [ ] Database operations complete successfully
- [ ] Interactive elements (buttons, modals) function properly

### Interaction Handling
- [ ] No "Unknown Interaction" errors
- [ ] Proper defer() usage prevents timeouts
- [ ] Single response per interaction
- [ ] Fallback error handling works
- [ ] Comprehensive error logging

### Database Operations
- [ ] User data creates/updates correctly
- [ ] Caching system functions properly
- [ ] Connection pooling handles load
- [ ] Graceful error handling for DB failures

## 🐛 Common Issues & Solutions

### Issue: "Unknown Interaction" (404)
**Solution**: Commands now use `safe_respond()` and automatic `defer()` handling

### Issue: "Coroutine not awaited" warnings
**Solution**: Fixed all async patterns and removed `asyncio.run()` from running event loops

### Issue: Help pagination not working
**Solution**: Updated `HelpView` with proper button state management and dynamic categories

### Issue: Database connection failures
**Solution**: Implemented connection pooling and fallback mechanisms

## 📝 Testing Report Template

```markdown
## Test Results Summary

**Date**: [Current Date]
**Tester**: [Your Name]
**Bot Version**: 3.1

### Command Testing Results
- Prefix Commands: ✅ XX/XX working
- Slash Commands: ✅ XX/XX working  
- Help Pagination: ✅ All X pages functional
- Error Handling: ✅ Graceful degradation working

### Performance Metrics
- Average Response Time: XXXms
- Memory Usage: XXXmb
- Database Queries: XXX/min
- Concurrent Users Tested: XX

### Issues Found
1. [Issue description]
   - **Severity**: High/Medium/Low
   - **Steps to Reproduce**: [Steps]
   - **Expected**: [Expected behavior]
   - **Actual**: [Actual behavior]

### Recommendations
- [Any improvements or optimizations needed]
```

## 🎯 Success Criteria

The bot is ready for production when:
- ✅ All automated tests pass
- ✅ Help system works flawlessly in both formats
- ✅ No interaction timeout errors occur
- ✅ Database operations are stable
- ✅ Error handling provides meaningful feedback
- ✅ Performance meets requirements under load

---

**Note**: This testing framework ensures comprehensive validation of all bot functionality while preventing the specific errors mentioned in the original requirements (Unknown Interaction, coroutine formatting, un-awaited coroutines, and asyncio.run issues).
