# API Profile: firo

- Input file: data\raw\firo_sports_lottery_all_list.json
- Is JSON: True
- Top-level JSON shape: object

## Endpoint Metadata

- provider: firo
- request_name: firo_sports_lottery_all_list
- method: GET
- url: https://www.firoapi.com/firo/sports-lottery/all-list?date=2026-05-27
- status_code: 200
- fetched_at: 2026-05-27T06:50:30.667146+00:00
- elapsed_ms: 1011.001
- content_type: application/json;charset=UTF-8

## Entity Summary

- unknown: 5
- match: 24
- news: 2
- team: 5
- odds: 10
- player: 1

## Timing Summary

- ambiguous: 38
- pre_match: 9

## Potential Model Features

- data[].matchMain.awayTeamBadgeUrl (news, pre_match)
- data[].matchMain.awayTeamId (team, pre_match)
- data[].matchMain.awayTeamName (team, pre_match)
- data[].matchMain.homeTeamBadgeUrl (news, pre_match)
- data[].matchMain.homeTeamId (team, pre_match)
- data[].matchMain.homeTeamName (team, pre_match)
- data[].matchMain.leagueId (match, pre_match)
- data[].matchMain.leagueName (team, pre_match)
- data[].matchMain.leagueShort (match, pre_match)

## Label-only Fields

- None

## Ambiguous Fields Needing Manual Review

- $ (unknown, ambiguous)
- code (unknown, ambiguous)
- data (unknown, ambiguous)
- data[] (unknown, ambiguous)
- data[].matchMain (match, ambiguous)
- data[].matchMain.createTime (match, ambiguous)
- data[].matchMain.matchDate (match, ambiguous)
- data[].matchMain.matchId (match, ambiguous)
- data[].matchMain.matchNum (match, ambiguous)
- data[].matchMain.matchNumStr (match, ambiguous)
- data[].matchMain.matchStartDate (match, ambiguous)
- data[].matchMain.matchStatus (match, ambiguous)
- data[].matchMain.matchTime (match, ambiguous)
- data[].matchMain.sellStatus (match, ambiguous)
- data[].matchMain.sportType (match, ambiguous)
- data[].matchMain.totalMatches (odds, ambiguous)
- data[].matchMain.updateTime (match, ambiguous)
- data[].matchMain.weekday (match, ambiguous)
- data[].matchOddsList (odds, ambiguous)
- data[].matchOddsList[] (odds, ambiguous)
- data[].matchOddsList[].awayOdds (odds, ambiguous)
- data[].matchOddsList[].drawOdds (odds, ambiguous)
- data[].matchOddsList[].goalLine (odds, ambiguous)
- data[].matchOddsList[].homeOdds (odds, ambiguous)
- data[].matchOddsList[].matchId (odds, ambiguous)

## Field Inventory

| path | types | count | nulls | entity | timing | usage | examples |
| --- | --- | ---: | ---: | --- | --- | --- | --- |
| $ | object | 1 | 0 | unknown | ambiguous | exclude_until_verified |  |
| code | integer | 1 | 0 | unknown | ambiguous | exclude_until_verified | 200 |
| data | array | 1 | 0 | unknown | ambiguous | exclude_until_verified |  |
| data[] | object | 7 | 0 | unknown | ambiguous | exclude_until_verified |  |
| data[].matchMain | object | 7 | 0 | match | ambiguous | exclude_until_verified |  |
| data[].matchMain.awayTeamBadgeUrl | string | 7 | 0 | news | pre_match | feature_candidate | 'https://static.firoapi.com/sport-team/badge/133728.png', 'https://static.firoapi.com/sport-team/badge/137714.png', 'https://static.firoapi.com/sport-team/badge/141313.png' |
| data[].matchMain.awayTeamId | integer | 7 | 0 | team | pre_match | feature_candidate | 849, 1329, 2072365 |
| data[].matchMain.awayTeamName | string | 7 | 0 | team | pre_match | feature_candidate | '巴列卡诺', '罗萨里奥中央', '委内瑞拉中央大学' |
| data[].matchMain.createTime | integer | 7 | 0 | match | ambiguous | metadata | 1779622803, 1779622803, 1779622803 |
| data[].matchMain.homeTeamBadgeUrl | string | 7 | 0 | news | pre_match | feature_candidate | 'https://static.firoapi.com/sport-team/badge/133632.png', 'https://static.firoapi.com/sport-team/badge/138225.png', 'https://static.firoapi.com/sport-team/badge/00001.jpg' |
| data[].matchMain.homeTeamId | integer | 7 | 0 | team | pre_match | feature_candidate | 8, 1838, 622 |
| data[].matchMain.homeTeamName | string | 7 | 0 | team | pre_match | feature_candidate | '水晶宫', '德尔瓦耶独立', '亚松森自由' |
| data[].matchMain.leagueId | string | 7 | 0 | match | pre_match | feature_candidate | '1033103', '49', '49' |
| data[].matchMain.leagueName | string | 7 | 0 | team | pre_match | feature_candidate | '欧洲协会联赛', '南美解放者杯', '南美解放者杯' |
| data[].matchMain.leagueShort | string | 7 | 0 | match | pre_match | feature_candidate | '欧协联', '解放者杯', '解放者杯' |
| data[].matchMain.matchDate | string | 7 | 0 | match | ambiguous | metadata | '2026-05-27', '2026-05-27', '2026-05-27' |
| data[].matchMain.matchId | integer | 7 | 0 | match | ambiguous | metadata | 2039992, 2039993, 2039994 |
| data[].matchMain.matchNum | integer | 7 | 0 | match | ambiguous | metadata | 3001, 3002, 3003 |
| data[].matchMain.matchNumStr | string | 7 | 0 | match | ambiguous | metadata | '周三001', '周三002', '周三003' |
| data[].matchMain.matchStartDate | string | 7 | 0 | match | ambiguous | metadata | '2026-05-28', '2026-05-28', '2026-05-28' |
| data[].matchMain.matchStatus | string | 7 | 0 | match | ambiguous | metadata | 'Selling', 'Selling', 'Selling' |
| data[].matchMain.matchTime | string | 7 | 0 | match | ambiguous | metadata | '03:00', '06:00', '06:00' |
| data[].matchMain.sellStatus | string | 7 | 0 | match | ambiguous | metadata | '1', '1', '1' |
| data[].matchMain.sportType | string | 7 | 0 | match | ambiguous | metadata | '足球', '足球', '足球' |
| data[].matchMain.totalMatches | integer | 7 | 0 | odds | ambiguous | market_probability | 12, 12, 12 |
| data[].matchMain.updateTime | string | 7 | 0 | match | ambiguous | metadata | '2026-05-27T11:20:02', '2026-05-27T11:20:02', '2026-05-27T11:20:03' |
| data[].matchMain.weekday | string | 7 | 0 | match | ambiguous | metadata | '周三', '周三', '周三' |
| data[].matchOddsList | array | 7 | 0 | odds | ambiguous | market_probability |  |
| data[].matchOddsList[] | object | 13 | 0 | odds | ambiguous | market_probability |  |
| data[].matchOddsList[].awayOdds | number | 13 | 0 | odds | ambiguous | market_probability | 3.85, 1.76, 3.8 |
| data[].matchOddsList[].drawOdds | number | 13 | 0 | odds | ambiguous | market_probability | 3.07, 3.3, 3.07 |
| data[].matchOddsList[].goalLine | string | 13 | 0 | odds | ambiguous | market_probability | '', '-1.00', '' |
| data[].matchOddsList[].homeOdds | number | 13 | 0 | odds | ambiguous | market_probability | 1.84, 3.87, 1.85 |
| data[].matchOddsList[].matchId | integer | 13 | 0 | odds | ambiguous | market_probability | 2039992, 2039992, 2039993 |
| data[].matchOddsList[].poolCode | string | 13 | 0 | odds | ambiguous | market_probability | 'HAD', 'HHAD', 'HAD' |
| data[].matchOddsList[].updateTime | string | 13 | 0 | odds | ambiguous | market_probability | '2026-05-27T13:20:02', '2026-05-27T13:20:02', '2026-05-27T13:20:02' |
| data[].matchPoolList | array | 7 | 0 | match | ambiguous | exclude_until_verified |  |
| data[].matchPoolList[] | object | 34 | 0 | match | ambiguous | exclude_until_verified |  |
| data[].matchPoolList[].cbtAllUp | integer | 34 | 0 | match | ambiguous | metadata | 1, 1, 1 |
| data[].matchPoolList[].cbtSingle | integer | 34 | 0 | match | ambiguous | metadata | 1, 1, 1 |
| data[].matchPoolList[].matchId | integer | 34 | 0 | match | ambiguous | metadata | 2039992, 2039992, 2039992 |
| data[].matchPoolList[].poolCode | string | 34 | 0 | match | ambiguous | metadata | 'CRS', 'HAD', 'HAFU' |
| data[].matchPoolList[].poolStatus | string | 34 | 0 | match | ambiguous | metadata | 'Selling', 'Selling', 'Selling' |
| data[].matchPoolList[].updateTime | string | 34 | 0 | match | ambiguous | metadata | '2026-05-27T11:20:02', '2026-05-27T11:20:02', '2026-05-27T11:20:02' |
| message | string | 1 | 0 | player | ambiguous | metadata | '操作成功' |
| success | boolean | 1 | 0 | unknown | ambiguous | exclude_until_verified | True |
| timestamp | integer | 1 | 0 | match | ambiguous | metadata | 1779864631499 |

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
