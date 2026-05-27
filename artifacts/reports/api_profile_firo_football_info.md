# API Profile: firo

- Input file: data\raw\firo_football_info.json
- Is JSON: True
- Top-level JSON shape: object

## Endpoint Metadata

- provider: firo
- request_name: firo_football_info
- method: GET
- url: https://www.firoapi.com/firo/sports-lottery/football-info?matchId=2039992
- status_code: 200
- fetched_at: 2026-05-27T06:50:33.040217+00:00
- elapsed_ms: 1145.362
- content_type: application/json;charset=UTF-8

## Entity Summary

- unknown: 12
- result: 26
- standing: 13
- odds: 13
- injury: 8
- match: 2
- player: 12
- lineup: 1
- team: 2

## Timing Summary

- ambiguous: 37
- post_match: 32
- pre_match: 20

## Potential Model Features

- data.feature.awayTeamAwayDraws (standing, pre_match)
- data.feature.awayTeamAwayLosses (standing, pre_match)
- data.feature.awayTeamAwayWins (standing, pre_match)
- data.feature.homeTeamHomeDraws (standing, pre_match)
- data.feature.homeTeamHomeLosses (standing, pre_match)
- data.feature.homeTeamHomeWins (standing, pre_match)
- data.injuries (injury, ambiguous)
- data.injuries[] (injury, ambiguous)
- data.injuries[].isInjured (injury, ambiguous)
- data.injuries[].isSuspended (injury, ambiguous)
- data.injuries[].jerseyNumber (injury, ambiguous)
- data.injuries[].playerName (injury, ambiguous)
- data.injuries[].position (injury, ambiguous)
- data.injuries[].teamType (injury, pre_match)
- data.players[].substitutes (lineup, ambiguous)
- data.tables.awayTeamAwayPoints (standing, pre_match)
- data.tables.awayTeamAwayRank (standing, pre_match)
- data.tables.awayTeamAwayWinRate (team, pre_match)
- data.tables.homeTeamHomePoints (standing, pre_match)
- data.tables.homeTeamHomeRank (standing, pre_match)
- data.tables.homeTeamHomeWinRate (team, pre_match)

## Label-only Fields

- data.feature.awayTeamAvgGoals (result, post_match)
- data.feature.awayTeamAvgLossGoals (result, post_match)
- data.feature.awayTeamAwayScoreRatio (result, post_match)
- data.feature.homeTeamAvgGoals (result, post_match)
- data.feature.homeTeamAvgLossGoals (result, post_match)
- data.feature.homeTeamHomeScoreRatio (result, post_match)
- data.history.netGoals (result, post_match)
- data.players[].goals (result, post_match)
- data.result (result, post_match)
- data.result.awayTeamDraws (result, post_match)
- data.result.awayTeamLosses (result, post_match)
- data.result.awayTeamWinRate (result, post_match)
- data.result.awayTeamWins (result, post_match)
- data.result.homeTeamDraws (result, post_match)
- data.result.homeTeamLosses (result, post_match)
- data.result.homeTeamWinRate (result, post_match)
- data.result.homeTeamWins (result, post_match)
- data.resultDetails (result, post_match)
- data.resultDetails[] (result, post_match)
- data.resultDetails[].awayTeamName (result, post_match)
- data.resultDetails[].fullScore (result, post_match)
- data.resultDetails[].halfScore (result, post_match)
- data.resultDetails[].homeTeamName (result, post_match)
- data.resultDetails[].matchDate (result, post_match)
- data.resultDetails[].tournamentName (result, post_match)

## Ambiguous Fields Needing Manual Review

- $ (unknown, ambiguous)
- code (unknown, ambiguous)
- data (unknown, ambiguous)
- data.feature (unknown, ambiguous)
- data.futureDetails (unknown, ambiguous)
- data.history (unknown, ambiguous)
- data.history.drawRate (unknown, ambiguous)
- data.history.draws (standing, ambiguous)
- data.history.lossRate (unknown, ambiguous)
- data.history.losses (standing, ambiguous)
- data.history.totalMatches (odds, ambiguous)
- data.history.winRate (unknown, ambiguous)
- data.history.wins (standing, ambiguous)
- data.historyDetails (unknown, ambiguous)
- data.injuries (injury, ambiguous)
- data.injuries[] (injury, ambiguous)
- data.injuries[].isInjured (injury, ambiguous)
- data.injuries[].isSuspended (injury, ambiguous)
- data.injuries[].jerseyNumber (injury, ambiguous)
- data.injuries[].playerName (injury, ambiguous)
- data.injuries[].position (injury, ambiguous)
- data.matchId (match, ambiguous)
- data.players (player, ambiguous)
- data.players[] (player, ambiguous)
- data.players[].appearances (player, ambiguous)

## Field Inventory

| path | types | count | nulls | entity | timing | usage | examples |
| --- | --- | ---: | ---: | --- | --- | --- | --- |
| $ | object | 1 | 0 | unknown | ambiguous | exclude_until_verified |  |
| code | integer | 1 | 0 | unknown | ambiguous | exclude_until_verified | 200 |
| data | object | 1 | 0 | unknown | ambiguous | exclude_until_verified |  |
| data.feature | object | 1 | 0 | unknown | ambiguous | exclude_until_verified |  |
| data.feature.awayTeamAvgGoals | number | 1 | 0 | result | post_match | label_only | 1.4 |
| data.feature.awayTeamAvgLossGoals | number | 1 | 0 | result | post_match | label_only | 0.9 |
| data.feature.awayTeamAwayDraws | integer | 1 | 0 | standing | pre_match | feature_candidate | 6 |
| data.feature.awayTeamAwayLosses | integer | 1 | 0 | standing | pre_match | feature_candidate | 4 |
| data.feature.awayTeamAwayScoreRatio | string | 1 | 0 | result | post_match | label_only | '60' |
| data.feature.awayTeamAwayWins | integer | 1 | 0 | standing | pre_match | feature_candidate | 10 |
| data.feature.homeTeamAvgGoals | number | 1 | 0 | result | post_match | label_only | 1.3 |
| data.feature.homeTeamAvgLossGoals | number | 1 | 0 | result | post_match | label_only | 1.3 |
| data.feature.homeTeamHomeDraws | integer | 1 | 0 | standing | pre_match | feature_candidate | 7 |
| data.feature.homeTeamHomeLosses | integer | 1 | 0 | standing | pre_match | feature_candidate | 6 |
| data.feature.homeTeamHomeScoreRatio | string | 1 | 0 | result | post_match | label_only | '47' |
| data.feature.homeTeamHomeWins | integer | 1 | 0 | standing | pre_match | feature_candidate | 7 |
| data.futureDetails | array | 1 | 0 | unknown | ambiguous | exclude_until_verified |  |
| data.history | object | 1 | 0 | unknown | ambiguous | exclude_until_verified |  |
| data.history.drawRate | string | 1 | 0 | unknown | ambiguous | exclude_until_verified | '0%' |
| data.history.draws | integer | 1 | 0 | standing | ambiguous | metadata | 0 |
| data.history.lossRate | string | 1 | 0 | unknown | ambiguous | exclude_until_verified | '0%' |
| data.history.losses | integer | 1 | 0 | standing | ambiguous | metadata | 0 |
| data.history.netGoals | integer | 1 | 0 | result | post_match | label_only | 0 |
| data.history.totalGoals | integer | 1 | 0 | odds | post_match | evaluation_only | 0 |
| data.history.totalLossGoals | integer | 1 | 0 | odds | post_match | evaluation_only | 0 |
| data.history.totalMatches | integer | 1 | 0 | odds | ambiguous | market_probability | 0 |
| data.history.winRate | string | 1 | 0 | unknown | ambiguous | exclude_until_verified | '0%' |
| data.history.wins | integer | 1 | 0 | standing | ambiguous | metadata | 0 |
| data.historyDetails | array | 1 | 0 | unknown | ambiguous | exclude_until_verified |  |
| data.injuries | array | 1 | 0 | injury | ambiguous | feature_candidate |  |
| data.injuries[] | object | 3 | 0 | injury | ambiguous | feature_candidate |  |
| data.injuries[].isInjured | boolean | 3 | 0 | injury | ambiguous | feature_candidate | True, True, True |
| data.injuries[].isSuspended | boolean | 3 | 0 | injury | ambiguous | feature_candidate | False, False, False |
| data.injuries[].jerseyNumber | string | 3 | 0 | injury | ambiguous | feature_candidate | '9', '5', '12' |
| data.injuries[].playerName | string | 3 | 0 | injury | ambiguous | feature_candidate | 'E·兰基亚', 'Luiz Felipe', '伊利亚斯 查库尔' |
| data.injuries[].position | string | 3 | 0 | injury | ambiguous | feature_candidate | '前锋', '后卫', '前锋' |
| data.injuries[].teamType | string | 3 | 0 | injury | pre_match | feature_candidate | 'home', 'away', 'away' |
| data.matchId | integer | 1 | 0 | match | ambiguous | metadata | 2039992 |
| data.players | array | 1 | 0 | player | ambiguous | exclude_until_verified |  |
| data.players[] | object | 32 | 0 | player | ambiguous | exclude_until_verified |  |
| data.players[].appearances | integer | 32 | 0 | player | ambiguous | metadata | 5, 11, 13 |
| data.players[].assists | integer | 32 | 0 | player | ambiguous | metadata | 1, 3, 4 |
| data.players[].goals | integer | 32 | 0 | result | post_match | label_only | 2, 1, 1 |
| data.players[].isInjured | boolean | 32 | 0 | player | ambiguous | metadata | True, False, False |
| data.players[].isSuspended | boolean | 32 | 0 | player | ambiguous | metadata | False, False, False |
| data.players[].jerseyNumber | string | 32 | 0 | player | ambiguous | metadata | '9', '14', '18' |
| data.players[].playerName | string | 32 | 0 | player | ambiguous | metadata | 'E·兰基亚', 'J. Mateta', '镰田大地' |
| data.players[].position | string | 32 | 0 | player | ambiguous | metadata | '前锋', '前锋', '中场' |
| data.players[].starts | integer | 32 | 0 | player | ambiguous | metadata | 1, 8, 10 |
| data.players[].substitutes | integer | 32 | 0 | lineup | ambiguous | feature_candidate | 4, 3, 3 |
| data.players[].teamType | string | 32 | 0 | player | pre_match | metadata | 'home', 'home', 'home' |
| data.result | object | 1 | 0 | result | post_match | label_only |  |
| data.result.awayTeamDraws | integer | 1 | 0 | result | post_match | label_only | 6 |
| data.result.awayTeamLosses | integer | 1 | 0 | result | post_match | label_only | 4 |
| data.result.awayTeamTotalGoals | integer | 1 | 0 | odds | post_match | evaluation_only | 28 |
| data.result.awayTeamTotalLossGoals | integer | 1 | 0 | odds | post_match | evaluation_only | 18 |
| data.result.awayTeamWinRate | string | 1 | 0 | result | post_match | label_only | '50%' |
| data.result.awayTeamWins | integer | 1 | 0 | result | post_match | label_only | 10 |
| data.result.homeTeamDraws | integer | 1 | 0 | result | post_match | label_only | 7 |
| data.result.homeTeamLosses | integer | 1 | 0 | result | post_match | label_only | 6 |
| data.result.homeTeamTotalGoals | integer | 1 | 0 | odds | post_match | evaluation_only | 26 |
| data.result.homeTeamTotalLossGoals | integer | 1 | 0 | odds | post_match | evaluation_only | 25 |
| data.result.homeTeamWinRate | string | 1 | 0 | result | post_match | label_only | '35%' |
| data.result.homeTeamWins | integer | 1 | 0 | result | post_match | label_only | 7 |
| data.resultDetails | array | 1 | 0 | result | post_match | label_only |  |
| data.resultDetails[] | object | 41 | 0 | result | post_match | label_only |  |
| data.resultDetails[].awayTeamName | string | 41 | 0 | result | post_match | label_only | '水晶宫', '水晶宫', '阿森纳' |
| data.resultDetails[].fullScore | string | 41 | 0 | result | post_match | label_only | '2:2', '3:0', '1:2' |
| data.resultDetails[].halfScore | string | 41 | 0 | result | post_match | label_only | '1:1', '2:0', '0:1' |
| data.resultDetails[].homeTeamName | string | 41 | 0 | result | post_match | label_only | '布伦特', '伯恩茅斯', '水晶宫' |
| data.resultDetails[].matchDate | string | 41 | 0 | result | post_match | label_only | '2026-05-17', '2026-05-03', '2026-05-24' |
| data.resultDetails[].tournamentName | string | 41 | 0 | result | post_match | label_only | '英超', '英超', '英超' |
| data.resultDetails[].winner | string | 41 | 0 | result | post_match | label_only | 'draw', 'home', '' |
| data.tables | object | 1 | 0 | unknown | ambiguous | exclude_until_verified |  |
| data.tables.awayTeamAwayPoints | string | 1 | 0 | standing | pre_match | feature_candidate | '4' |
| data.tables.awayTeamAwayRank | string | 1 | 0 | standing | pre_match | feature_candidate | '9' |
| data.tables.awayTeamAwayWinRate | string | 1 | 0 | team | pre_match | feature_candidate | '33%' |
| data.tables.awayTeamTotalPoints | string | 1 | 0 | odds | pre_match | market_probability | '13' |
| data.tables.awayTeamTotalRank | string | 1 | 0 | odds | pre_match | market_probability | '5' |
| data.tables.awayTeamTotalWinRate | string | 1 | 0 | odds | pre_match | market_probability | '67%' |
| data.tables.homeTeamHomePoints | string | 1 | 0 | standing | pre_match | feature_candidate | '4' |
| data.tables.homeTeamHomeRank | string | 1 | 0 | standing | pre_match | feature_candidate | '24' |
| data.tables.homeTeamHomeWinRate | string | 1 | 0 | team | pre_match | feature_candidate | '33%' |
| data.tables.homeTeamTotalPoints | string | 1 | 0 | odds | pre_match | market_probability | '10' |
| data.tables.homeTeamTotalRank | string | 1 | 0 | odds | pre_match | market_probability | '10' |
| data.tables.homeTeamTotalWinRate | string | 1 | 0 | odds | pre_match | market_probability | '50%' |
| message | string | 1 | 0 | player | ambiguous | metadata | '操作成功' |
| success | boolean | 1 | 0 | unknown | ambiguous | exclude_until_verified | True |
| timestamp | integer | 1 | 0 | match | ambiguous | metadata | 1779864633777 |

## Suggested Internal Entities

### Match

- external_match_id
- competition_id
- season
- kickoff_time
- home_team_id
- away_team_id
- status

### Team

- external_team_id
- name
- country
- logo_url

### OddsSnapshot

- external_match_id
- bookmaker
- market_type
- outcome
- decimal_odds
- line
- observed_at
- is_live

### Result

- external_match_id
- home_goals
- away_goals
- result_label
- final_status

### SourceMetadata

- provider
- endpoint
- fetched_at
- raw_payload_path
- source_reliability
