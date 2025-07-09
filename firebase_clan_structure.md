# Firebase Firestore Structure for Clan System

## Collection Structure Overview

```
root/
├── clans/
│   ├── {clan_id}/
│   │   ├── basic_info
│   │   ├── members/
│   │   ├── bank_data
│   │   ├── level_data
│   │   ├── missions/
│   │   ├── current_event
│   │   └── battle_data
├── clan_events/
│   ├── {event_id}/
├── clan_missions/
│   ├── {mission_id}/
├── clan_battles/
│   ├── {battle_id}/
└── clan_global_data/
    ├── leaderboard
    ├── active_events
    └── system_stats
```

## Detailed Structure

### 1. Clans Collection (`clans/{clan_id}`)

```json
{
  "clan_id": "clan_12345",
  "name": "Sapphire Syndicate",
  "tag": "SAPH",
  "description": "Elite traders and investors",
  "leader": "user_id_12345",
  "officers": ["user_id_67890", "user_id_11111"],
  "created_at": "2025-01-08T16:00:00Z",
  "last_active": "2025-01-08T16:00:00Z",
  
  "members": {
    "user_id_12345": {
      "role": "leader",
      "joined_at": "2025-01-08T16:00:00Z",
      "contributions": {
        "total_deposited": 50000,
        "last_deposit": "2025-01-08T15:30:00Z",
        "weekly_deposits": 5000
      },
      "activity": {
        "last_seen": "2025-01-08T16:00:00Z",
        "commands_used": 150,
        "event_participations": 5
      }
    },
    "user_id_67890": {
      "role": "officer",
      "joined_at": "2025-01-07T10:00:00Z",
      "contributions": {
        "total_deposited": 25000,
        "last_deposit": "2025-01-08T12:00:00Z",
        "weekly_deposits": 3000
      },
      "activity": {
        "last_seen": "2025-01-08T15:45:00Z",
        "commands_used": 89,
        "event_participations": 3
      }
    }
  },
  
  "bank": {
    "balance": 750000,
    "total_deposits": 1200000,
    "total_withdrawals": 450000,
    "weekly_deposits": 75000,
    "last_transaction": "2025-01-08T15:30:00Z"
  },
  
  "level": {
    "current_level": 5,
    "experience": 12500,
    "experience_to_next": 2500,
    "perks_unlocked": [
      "increased_member_limit",
      "reduced_cooldowns",
      "bonus_daily_gems"
    ]
  },
  
  "stats": {
    "total_net_worth": 2500000,
    "member_count": 25,
    "max_members": 30,
    "events_won": 3,
    "missions_completed": 8,
    "battles_won": 2,
    "battles_lost": 1
  },
  
  "current_event": {
    "event_id": "event_12345",
    "name": "Clan Trader War",
    "points": 120000,
    "member_contributions": {
      "user_id_12345": 50000,
      "user_id_67890": 30000
    },
    "started_at": "2025-01-08T00:00:00Z",
    "ends_at": "2025-01-15T00:00:00Z"
  },
  
  "missions": {
    "active": [
      {
        "mission_id": "mission_wealth_10m",
        "name": "Reach $10M Total Balance",
        "description": "Accumulate $10,000,000 in combined clan net worth",
        "target": 10000000,
        "current_progress": 2500000,
        "reward": {
          "clan_xp": 5000,
          "clan_bank_bonus": 100000,
          "perk_unlock": "passive_income_boost"
        },
        "deadline": "2025-02-08T00:00:00Z"
      }
    ],
    "completed": [
      {
        "mission_id": "mission_members_20",
        "name": "Recruit 20 Members",
        "completed_at": "2025-01-05T14:30:00Z",
        "reward_claimed": true
      }
    ]
  },
  
  "battle_data": {
    "current_battle": null,
    "battle_history": [
      {
        "battle_id": "battle_12345",
        "opponent": "clan_67890",
        "result": "victory",
        "points_earned": 15000,
        "rewards_received": {
          "clan_bank": 50000,
          "clan_xp": 2000
        },
        "completed_at": "2025-01-07T20:00:00Z"
      }
    ]
  },
  
  "settings": {
    "is_recruiting": true,
    "auto_accept_invites": false,
    "min_net_worth_requirement": 10000,
    "max_daily_withdrawals": 50000,
    "officer_permissions": {
      "can_invite": true,
      "can_kick": false,
      "can_withdraw": true,
      "withdraw_limit": 25000
    }
  }
}
```

### 2. Clan Events Collection (`clan_events/{event_id}`)

```json
{
  "event_id": "event_12345",
  "name": "Clan Trader War",
  "description": "Compete for highest combined stock profits this week",
  "type": "weekly_competition",
  "status": "active",
  "created_at": "2025-01-08T00:00:00Z",
  "starts_at": "2025-01-08T00:00:00Z",
  "ends_at": "2025-01-15T00:00:00Z",
  
  "rules": {
    "objective": "highest_stock_profit",
    "measurement": "combined_member_profits",
    "min_participants": 5,
    "max_participants": 1000
  },
  
  "rewards": {
    "first_place": {
      "clan_bank": 200000,
      "clan_xp": 10000,
      "special_nft": "golden_trophy",
      "gems_per_member": 100
    },
    "second_place": {
      "clan_bank": 100000,
      "clan_xp": 5000,
      "gems_per_member": 50
    },
    "third_place": {
      "clan_bank": 50000,
      "clan_xp": 2500,
      "gems_per_member": 25
    }
  },
  
  "participating_clans": {
    "clan_12345": {
      "points": 120000,
      "member_count": 25,
      "last_updated": "2025-01-08T15:30:00Z"
    },
    "clan_67890": {
      "points": 95000,
      "member_count": 20,
      "last_updated": "2025-01-08T15:25:00Z"
    }
  },
  
  "leaderboard": [
    {
      "rank": 1,
      "clan_id": "clan_12345",
      "clan_name": "Sapphire Syndicate",
      "points": 120000
    },
    {
      "rank": 2,
      "clan_id": "clan_67890",
      "clan_name": "Diamond Dynasty",
      "points": 95000
    }
  ]
}
```

### 3. Clan Missions Collection (`clan_missions/{mission_id}`)

```json
{
  "mission_id": "mission_wealth_10m",
  "name": "Reach $10M Total Balance",
  "description": "Accumulate $10,000,000 in combined clan net worth",
  "type": "wealth_accumulation",
  "difficulty": "hard",
  "target": 10000000,
  "duration_days": 30,
  "created_at": "2025-01-08T00:00:00Z",
  
  "requirements": {
    "min_clan_level": 3,
    "min_members": 15,
    "prerequisite_missions": ["mission_members_20"]
  },
  
  "rewards": {
    "clan_xp": 5000,
    "clan_bank_bonus": 100000,
    "perk_unlock": "passive_income_boost",
    "special_badge": "wealth_master"
  },
  
  "progress_tracking": {
    "metric": "total_net_worth",
    "update_frequency": "daily",
    "auto_complete": true
  }
}
```

### 4. Clan Battles Collection (`clan_battles/{battle_id}`)

```json
{
  "battle_id": "battle_12345",
  "challenger": "clan_12345",
  "opponent": "clan_67890",
  "status": "completed",
  "created_at": "2025-01-07T12:00:00Z",
  "started_at": "2025-01-07T12:00:00Z",
  "ended_at": "2025-01-07T20:00:00Z",
  
  "battle_type": "wealth_accumulation",
  "duration_hours": 48,
  "stakes": {
    "entry_fee": 25000,
    "winner_takes": 0.6,
    "loser_keeps": 0.4
  },
  
  "phases": {
    "preparation": {
      "duration_hours": 24,
      "completed": true,
      "challenger_deposits": 50000,
      "opponent_deposits": 45000
    },
    "execution": {
      "duration_hours": 48,
      "completed": true,
      "challenger_points": 75000,
      "opponent_points": 65000
    }
  },
  
  "results": {
    "winner": "clan_12345",
    "loser": "clan_67890",
    "point_difference": 10000,
    "rewards_distributed": {
      "winner_reward": 57000,
      "loser_consolation": 38000
    }
  },
  
  "participant_contributions": {
    "clan_12345": {
      "user_id_12345": 30000,
      "user_id_67890": 25000,
      "user_id_11111": 20000
    },
    "clan_67890": {
      "user_id_22222": 35000,
      "user_id_33333": 30000
    }
  }
}
```

### 5. Global Data Collection (`clan_global_data/system`)

```json
{
  "leaderboard": {
    "by_net_worth": [
      {
        "rank": 1,
        "clan_id": "clan_12345",
        "clan_name": "Sapphire Syndicate",
        "net_worth": 2500000,
        "member_count": 25,
        "last_updated": "2025-01-08T16:00:00Z"
      }
    ],
    "by_level": [
      {
        "rank": 1,
        "clan_id": "clan_12345",
        "clan_name": "Sapphire Syndicate",
        "level": 5,
        "experience": 12500
      }
    ]
  },
  
  "active_events": [
    {
      "event_id": "event_12345",
      "name": "Clan Trader War",
      "ends_at": "2025-01-15T00:00:00Z",
      "participant_count": 15
    }
  ],
  
  "system_stats": {
    "total_clans": 150,
    "total_members": 2500,
    "total_clan_wealth": 50000000,
    "active_battles": 3,
    "events_completed": 25,
    "last_updated": "2025-01-08T16:00:00Z"
  }
}
```

## Security Rules Example

```javascript
// Firestore Security Rules
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // Clan documents
    match /clans/{clanId} {
      allow read: if true; // Anyone can read clan info
      allow write: if request.auth != null && 
                      (resource.data.leader == request.auth.uid || 
                       request.auth.uid in resource.data.officers);
    }
    
    // Events are read-only for users
    match /clan_events/{eventId} {
      allow read: if true;
      allow write: if false; // Only server can modify events
    }
    
    // Global data is read-only
    match /clan_global_data/{document} {
      allow read: if true;
      allow write: if false; // Only server can modify
    }
  }
}
```

## Indexing Requirements

```javascript
// Composite indexes needed for efficient queries
{
  "indexes": [
    {
      "collectionGroup": "clans",
      "fields": [
        {"fieldPath": "stats.total_net_worth", "order": "DESCENDING"},
        {"fieldPath": "last_active", "order": "DESCENDING"}
      ]
    },
    {
      "collectionGroup": "clans",
      "fields": [
        {"fieldPath": "level.current_level", "order": "DESCENDING"},
        {"fieldPath": "level.experience", "order": "DESCENDING"}
      ]
    },
    {
      "collectionGroup": "clan_events",
      "fields": [
        {"fieldPath": "status", "order": "ASCENDING"},
        {"fieldPath": "ends_at", "order": "ASCENDING"}
      ]
    }
  ]
}
```

This structure provides:
- ✅ Scalable clan management
- ✅ Event and competition tracking
- ✅ Member role management
- ✅ Battle system support
- ✅ Mission progression
- ✅ Comprehensive leaderboards
- ✅ Security and anti-cheat measures
- ✅ Efficient querying capabilities
