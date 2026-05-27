# API Profile: firo

- Input file: data\raw\firo_text_match_results.json
- Is JSON: True
- Top-level JSON shape: object

## Endpoint Metadata

- provider: firo
- request_name: firo_text_match_results
- method: GET
- url: https://www.firoapi.com/firo/text/match-results?startDate=2026-05-27&endDate=2026-05-27
- status_code: 200
- fetched_at: 2026-05-27T06:50:34.213039+00:00
- elapsed_ms: 898.501
- content_type: application/json;charset=UTF-8

## Entity Summary

- unknown: 4
- match: 3
- result: 23
- odds: 11
- player: 1

## Timing Summary

- ambiguous: 8
- post_match: 34

## Potential Model Features

- None

## Label-only Fields

- data.results (result, post_match)
- data.results[] (result, post_match)
- data.results[].a (result, post_match)
- data.results[].allAwayTeam (result, post_match)
- data.results[].allHomeTeam (result, post_match)
- data.results[].awayTeam (result, post_match)
- data.results[].awayTeamId (result, post_match)
- data.results[].d (result, post_match)
- data.results[].h (result, post_match)
- data.results[].homeTeam (result, post_match)
- data.results[].homeTeamId (result, post_match)
- data.results[].leagueId (result, post_match)
- data.results[].leagueName (result, post_match)
- data.results[].leagueNameAbbr (result, post_match)
- data.results[].matchDate (result, post_match)
- data.results[].matchId (result, post_match)
- data.results[].matchNum (result, post_match)
- data.results[].matchNumStr (result, post_match)
- data.results[].matchResultStatus (result, post_match)
- data.results[].poolStatus (result, post_match)
- data.results[].sectionsNo1 (result, post_match)
- data.results[].sectionsNo999 (result, post_match)
- data.results[].winFlag (result, post_match)

## Ambiguous Fields Needing Manual Review

- $ (unknown, ambiguous)
- code (unknown, ambiguous)
- data (unknown, ambiguous)
- data.endDate (match, ambiguous)
- data.startDate (match, ambiguous)
- message (player, ambiguous)
- success (unknown, ambiguous)
- timestamp (match, ambiguous)

## Field Inventory

| path | types | count | nulls | entity | timing | usage | examples |
| --- | --- | ---: | ---: | --- | --- | --- | --- |
| $ | object | 1 | 0 | unknown | ambiguous | exclude_until_verified |  |
| code | integer | 1 | 0 | unknown | ambiguous | exclude_until_verified | 200 |
| data | object | 1 | 0 | unknown | ambiguous | exclude_until_verified |  |
| data.endDate | string | 1 | 0 | match | ambiguous | metadata | '2026-05-27' |
| data.results | array | 1 | 0 | result | post_match | label_only |  |
| data.results[] | object | 7 | 0 | result | post_match | label_only |  |
| data.results[].a | string | 7 | 0 | result | post_match | label_only | '3.35', '4.85', '' |
| data.results[].allAwayTeam | string | 7 | 0 | result | post_match | label_only | '托利马体育', '科金博联', '库斯科' |
| data.results[].allHomeTeam | string | 7 | 0 | result | post_match | label_only | '大学生体育', '蒙得维的亚国民', '弗拉门戈' |
| data.results[].awayTeam | string | 7 | 0 | result | post_match | label_only | '托利马', '科金博联', '库斯科' |
| data.results[].awayTeamId | integer | 7 | 0 | result | post_match | label_only | 1492, 2230, 1776 |
| data.results[].d | string | 7 | 0 | result | post_match | label_only | '2.60', '3.55', '' |
| data.results[].goalLine | string | 7 | 0 | odds | post_match | evaluation_only | '-1', '-1', '-2' |
| data.results[].h | string | 7 | 0 | result | post_match | label_only | '2.24', '1.56', '' |
| data.results[].homeTeam | string | 7 | 0 | result | post_match | label_only | '大学体育', '蒙国民', '弗拉门戈' |
| data.results[].homeTeamId | integer | 7 | 0 | result | post_match | label_only | 1204, 633, 571 |
| data.results[].leagueId | integer | 7 | 0 | result | post_match | label_only | 49, 49, 49 |
| data.results[].leagueName | string | 7 | 0 | result | post_match | label_only | '南美解放者杯', '南美解放者杯', '南美解放者杯' |
| data.results[].leagueNameAbbr | string | 7 | 0 | result | post_match | label_only | '解放者杯', '解放者杯', '解放者杯' |
| data.results[].matchDate | string | 7 | 0 | result | post_match | label_only | '2026-05-27', '2026-05-27', '2026-05-27' |
| data.results[].matchId | integer | 7 | 0 | result | post_match | label_only | 2039991, 2039990, 2039989 |
| data.results[].matchNum | string | 7 | 0 | result | post_match | label_only | '2007', '2006', '2005' |
| data.results[].matchNumStr | string | 7 | 0 | result | post_match | label_only | '周二007', '周二006', '周二005' |
| data.results[].matchResultStatus | string | 7 | 0 | result | post_match | label_only | '2', '2', '2' |
| data.results[].oddsResults | array | 7 | 0 | odds | post_match | evaluation_only |  |
| data.results[].oddsResults[] | object | 34 | 0 | odds | post_match | evaluation_only |  |
| data.results[].oddsResults[].code | string | 34 | 0 | odds | post_match | evaluation_only | 'CRS', 'HAD', 'HAFU' |
| data.results[].oddsResults[].combination | string | 34 | 0 | odds | post_match | evaluation_only | '0:0', 'D', 'D:D' |
| data.results[].oddsResults[].combinationDesc | string | 34 | 0 | odds | post_match | evaluation_only | '0:0', '平', '平平' |
| data.results[].oddsResults[].goalLine | string | 34 | 0 | odds | post_match | evaluation_only | '', '', '' |
| data.results[].oddsResults[].odds | number | 34 | 0 | odds | post_match | evaluation_only | 7.5, 2.6, 3.4 |
| data.results[].oddsResults[].oddsGoalLine | string | 34 | 0 | odds | post_match | evaluation_only | '', '', '' |
| data.results[].oddsResults[].poolId | integer | 34 | 0 | odds | post_match | evaluation_only | 2190474, 2190509, 2190488 |
| data.results[].oddsResults[].poolTotals | string | 34 | 0 | odds | post_match | evaluation_only | '0', '0', '0' |
| data.results[].poolStatus | string | 7 | 0 | result | post_match | label_only | 'Payout', 'Payout', '' |
| data.results[].sectionsNo1 | string | 7 | 0 | result | post_match | label_only | '0:0', '1:0', '0:0' |
| data.results[].sectionsNo999 | string | 7 | 0 | result | post_match | label_only | '0:0', '1:0', '3:0' |
| data.results[].winFlag | string | 7 | 0 | result | post_match | label_only | 'D', 'H', '' |
| data.startDate | string | 1 | 0 | match | ambiguous | metadata | '2026-05-27' |
| message | string | 1 | 0 | player | ambiguous | metadata | '操作成功' |
| success | boolean | 1 | 0 | unknown | ambiguous | exclude_until_verified | True |
| timestamp | integer | 1 | 0 | match | ambiguous | metadata | 1779864634939 |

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
