# API Profile: firo

- Input file: data\raw\firo_sports_lottery_odds.json
- Is JSON: True
- Top-level JSON shape: object

## Endpoint Metadata

- provider: firo
- request_name: firo_sports_lottery_odds
- method: GET
- url: https://www.firoapi.com/firo/sports-lottery/odds?matchId=2039992
- status_code: 200
- fetched_at: 2026-05-27T06:50:31.705660+00:00
- elapsed_ms: 1306.89
- content_type: application/json;charset=UTF-8

## Entity Summary

- unknown: 4
- odds: 129
- match: 2
- player: 1

## Timing Summary

- ambiguous: 66
- post_match: 70

## Potential Model Features

- None

## Label-only Fields

- None

## Ambiguous Fields Needing Manual Review

- $ (unknown, ambiguous)
- code (unknown, ambiguous)
- data (unknown, ambiguous)
- data.crsOddsList (odds, ambiguous)
- data.crsOddsList[] (odds, ambiguous)
- data.crsOddsList[].drawOtherFlag (odds, ambiguous)
- data.crsOddsList[].drawOtherOdds (odds, ambiguous)
- data.crsOddsList[].loseOtherFlag (odds, ambiguous)
- data.crsOddsList[].loseOtherOdds (odds, ambiguous)
- data.crsOddsList[].updateDate (odds, ambiguous)
- data.crsOddsList[].updateTime (odds, ambiguous)
- data.crsOddsList[].winOtherFlag (odds, ambiguous)
- data.crsOddsList[].winOtherOdds (odds, ambiguous)
- data.hadOddsList (odds, ambiguous)
- data.hadOddsList[] (odds, ambiguous)
- data.hadOddsList[].awayWinFlag (odds, ambiguous)
- data.hadOddsList[].awayWinOdds (odds, ambiguous)
- data.hadOddsList[].drawFlag (odds, ambiguous)
- data.hadOddsList[].drawOdds (odds, ambiguous)
- data.hadOddsList[].homeWinFlag (odds, ambiguous)
- data.hadOddsList[].homeWinOdds (odds, ambiguous)
- data.hadOddsList[].updateDate (odds, ambiguous)
- data.hadOddsList[].updateTime (odds, ambiguous)
- data.hafuOddsList (odds, ambiguous)
- data.hafuOddsList[] (odds, ambiguous)

## Field Inventory

| path | types | count | nulls | entity | timing | usage | examples |
| --- | --- | ---: | ---: | --- | --- | --- | --- |
| $ | object | 1 | 0 | unknown | ambiguous | exclude_until_verified |  |
| code | integer | 1 | 0 | unknown | ambiguous | exclude_until_verified | 200 |
| data | object | 1 | 0 | unknown | ambiguous | exclude_until_verified |  |
| data.crsOddsList | array | 1 | 0 | odds | ambiguous | market_probability |  |
| data.crsOddsList[] | object | 2 | 0 | odds | ambiguous | market_probability |  |
| data.crsOddsList[].drawOtherFlag | integer | 2 | 0 | odds | ambiguous | market_probability | 0, -1 |
| data.crsOddsList[].drawOtherOdds | number | 2 | 0 | odds | ambiguous | market_probability | 550.0, 300.0 |
| data.crsOddsList[].loseOtherFlag | integer | 2 | 0 | odds | ambiguous | market_probability | 0, 0 |
| data.crsOddsList[].loseOtherOdds | number | 2 | 0 | odds | ambiguous | market_probability | 80.0, 80.0 |
| data.crsOddsList[].score00Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score00Odds | number | 2 | 0 | odds | post_match | evaluation_only | 9.0, 9.0 |
| data.crsOddsList[].score01Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score01Odds | number | 2 | 0 | odds | post_match | evaluation_only | 10.0, 10.0 |
| data.crsOddsList[].score02Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 1 |
| data.crsOddsList[].score02Odds | number | 2 | 0 | odds | post_match | evaluation_only | 20.0, 21.0 |
| data.crsOddsList[].score03Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score03Odds | number | 2 | 0 | odds | post_match | evaluation_only | 55.0, 55.0 |
| data.crsOddsList[].score04Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score04Odds | number | 2 | 0 | odds | post_match | evaluation_only | 175.0, 175.0 |
| data.crsOddsList[].score05Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score05Odds | number | 2 | 0 | odds | post_match | evaluation_only | 650.0, 650.0 |
| data.crsOddsList[].score10Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score10Odds | number | 2 | 0 | odds | post_match | evaluation_only | 5.75, 5.75 |
| data.crsOddsList[].score11Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score11Odds | number | 2 | 0 | odds | post_match | evaluation_only | 6.0, 6.0 |
| data.crsOddsList[].score12Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score12Odds | number | 2 | 0 | odds | post_match | evaluation_only | 11.0, 11.0 |
| data.crsOddsList[].score13Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score13Odds | number | 2 | 0 | odds | post_match | evaluation_only | 34.0, 34.0 |
| data.crsOddsList[].score14Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score14Odds | number | 2 | 0 | odds | post_match | evaluation_only | 120.0, 120.0 |
| data.crsOddsList[].score15Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score15Odds | number | 2 | 0 | odds | post_match | evaluation_only | 450.0, 450.0 |
| data.crsOddsList[].score20Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score20Odds | number | 2 | 0 | odds | post_match | evaluation_only | 8.0, 8.0 |
| data.crsOddsList[].score21Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score21Odds | number | 2 | 0 | odds | post_match | evaluation_only | 7.0, 7.0 |
| data.crsOddsList[].score22Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score22Odds | number | 2 | 0 | odds | post_match | evaluation_only | 14.0, 14.0 |
| data.crsOddsList[].score23Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score23Odds | number | 2 | 0 | odds | post_match | evaluation_only | 45.0, 45.0 |
| data.crsOddsList[].score24Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score24Odds | number | 2 | 0 | odds | post_match | evaluation_only | 175.0, 175.0 |
| data.crsOddsList[].score25Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, -1 |
| data.crsOddsList[].score25Odds | number | 2 | 0 | odds | post_match | evaluation_only | 550.0, 350.0 |
| data.crsOddsList[].score30Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score30Odds | number | 2 | 0 | odds | post_match | evaluation_only | 16.0, 16.0 |
| data.crsOddsList[].score31Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score31Odds | number | 2 | 0 | odds | post_match | evaluation_only | 15.0, 15.0 |
| data.crsOddsList[].score32Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score32Odds | number | 2 | 0 | odds | post_match | evaluation_only | 29.0, 29.0 |
| data.crsOddsList[].score33Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, -1 |
| data.crsOddsList[].score33Odds | number | 2 | 0 | odds | post_match | evaluation_only | 80.0, 75.0 |
| data.crsOddsList[].score40Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score40Odds | number | 2 | 0 | odds | post_match | evaluation_only | 40.0, 40.0 |
| data.crsOddsList[].score41Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score41Odds | number | 2 | 0 | odds | post_match | evaluation_only | 40.0, 40.0 |
| data.crsOddsList[].score42Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score42Odds | number | 2 | 0 | odds | post_match | evaluation_only | 80.0, 80.0 |
| data.crsOddsList[].score50Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score50Odds | number | 2 | 0 | odds | post_match | evaluation_only | 90.0, 90.0 |
| data.crsOddsList[].score51Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score51Odds | number | 2 | 0 | odds | post_match | evaluation_only | 120.0, 120.0 |
| data.crsOddsList[].score52Flag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.crsOddsList[].score52Odds | number | 2 | 0 | odds | post_match | evaluation_only | 250.0, 250.0 |
| data.crsOddsList[].updateDate | string | 2 | 0 | odds | ambiguous | market_probability | '2026-05-26', '2026-05-27' |
| data.crsOddsList[].updateTime | string | 2 | 0 | odds | ambiguous | market_probability | '09:23:23', '13:53:56' |
| data.crsOddsList[].winOtherFlag | integer | 2 | 0 | odds | ambiguous | market_probability | 0, -1 |
| data.crsOddsList[].winOtherOdds | number | 2 | 0 | odds | ambiguous | market_probability | 250.0, 200.0 |
| data.hadOddsList | array | 1 | 0 | odds | ambiguous | market_probability |  |
| data.hadOddsList[] | object | 4 | 0 | odds | ambiguous | market_probability |  |
| data.hadOddsList[].awayWinFlag | integer | 4 | 0 | odds | ambiguous | market_probability | 0, 1, -1 |
| data.hadOddsList[].awayWinOdds | number | 4 | 0 | odds | ambiguous | market_probability | 3.9, 4.05, 3.9 |
| data.hadOddsList[].drawFlag | integer | 4 | 0 | odds | ambiguous | market_probability | 0, 0, 0 |
| data.hadOddsList[].drawOdds | number | 4 | 0 | odds | ambiguous | market_probability | 3.12, 3.12, 3.12 |
| data.hadOddsList[].homeWinFlag | integer | 4 | 0 | odds | ambiguous | market_probability | 0, -1, 1 |
| data.hadOddsList[].homeWinOdds | number | 4 | 0 | odds | ambiguous | market_probability | 1.81, 1.78, 1.81 |
| data.hadOddsList[].updateDate | string | 4 | 0 | odds | ambiguous | market_probability | '2026-05-26', '2026-05-27', '2026-05-27' |
| data.hadOddsList[].updateTime | string | 4 | 0 | odds | ambiguous | market_probability | '09:23:23', '10:37:21', '12:40:59' |
| data.hafuOddsList | array | 1 | 0 | odds | ambiguous | market_probability |  |
| data.hafuOddsList[] | object | 1 | 0 | odds | ambiguous | market_probability |  |
| data.hafuOddsList[].halfAwayFullAwayFlag | integer | 1 | 0 | odds | ambiguous | market_probability | 0 |
| data.hafuOddsList[].halfAwayFullAwayOdds | number | 1 | 0 | odds | ambiguous | market_probability | 6.75 |
| data.hafuOddsList[].halfAwayFullDrawFlag | integer | 1 | 0 | odds | ambiguous | market_probability | 0 |
| data.hafuOddsList[].halfAwayFullDrawOdds | number | 1 | 0 | odds | ambiguous | market_probability | 15.0 |
| data.hafuOddsList[].halfAwayFullHomeFlag | integer | 1 | 0 | odds | ambiguous | market_probability | 0 |
| data.hafuOddsList[].halfAwayFullHomeOdds | number | 1 | 0 | odds | ambiguous | market_probability | 27.0 |
| data.hafuOddsList[].halfDrawFullAwayFlag | integer | 1 | 0 | odds | ambiguous | market_probability | 0 |
| data.hafuOddsList[].halfDrawFullAwayOdds | number | 1 | 0 | odds | ambiguous | market_probability | 8.25 |
| data.hafuOddsList[].halfDrawFullDrawFlag | integer | 1 | 0 | odds | ambiguous | market_probability | 0 |
| data.hafuOddsList[].halfDrawFullDrawOdds | number | 1 | 0 | odds | ambiguous | market_probability | 5.0 |
| data.hafuOddsList[].halfDrawFullHomeFlag | integer | 1 | 0 | odds | ambiguous | market_probability | 0 |
| data.hafuOddsList[].halfDrawFullHomeOdds | number | 1 | 0 | odds | ambiguous | market_probability | 4.25 |
| data.hafuOddsList[].halfHomeFullAwayFlag | integer | 1 | 0 | odds | ambiguous | market_probability | 0 |
| data.hafuOddsList[].halfHomeFullAwayOdds | number | 1 | 0 | odds | ambiguous | market_probability | 45.0 |
| data.hafuOddsList[].halfHomeFullDrawFlag | integer | 1 | 0 | odds | ambiguous | market_probability | 0 |
| data.hafuOddsList[].halfHomeFullDrawOdds | number | 1 | 0 | odds | ambiguous | market_probability | 15.0 |
| data.hafuOddsList[].halfHomeFullHomeFlag | integer | 1 | 0 | odds | ambiguous | market_probability | 0 |
| data.hafuOddsList[].halfHomeFullHomeOdds | number | 1 | 0 | odds | ambiguous | market_probability | 2.8 |
| data.hafuOddsList[].updateDate | string | 1 | 0 | odds | ambiguous | market_probability | '2026-05-26' |
| data.hafuOddsList[].updateTime | string | 1 | 0 | odds | ambiguous | market_probability | '09:23:23' |
| data.hhadOddsList | array | 1 | 0 | odds | ambiguous | market_probability |  |
| data.hhadOddsList[] | object | 2 | 0 | odds | ambiguous | market_probability |  |
| data.hhadOddsList[].awayWinFlag | integer | 2 | 0 | odds | ambiguous | market_probability | 0, -1 |
| data.hhadOddsList[].awayWinOdds | number | 2 | 0 | odds | ambiguous | market_probability | 1.79, 1.76 |
| data.hhadOddsList[].drawFlag | integer | 2 | 0 | odds | ambiguous | market_probability | 0, 0 |
| data.hhadOddsList[].drawOdds | number | 2 | 0 | odds | ambiguous | market_probability | 3.3, 3.3 |
| data.hhadOddsList[].goalLine | string | 2 | 0 | odds | ambiguous | market_probability | '-1', '-1' |
| data.hhadOddsList[].homeWinFlag | integer | 2 | 0 | odds | ambiguous | market_probability | 0, 1 |
| data.hhadOddsList[].homeWinOdds | number | 2 | 0 | odds | ambiguous | market_probability | 3.75, 3.87 |
| data.hhadOddsList[].updateDate | string | 2 | 0 | odds | ambiguous | market_probability | '2026-05-26', '2026-05-27' |
| data.hhadOddsList[].updateTime | string | 2 | 0 | odds | ambiguous | market_probability | '09:23:23', '13:08:45' |
| data.matchId | string | 1 | 0 | match | ambiguous | metadata | '2039992' |
| data.ttgOddsList | array | 1 | 0 | odds | ambiguous | market_probability |  |
| data.ttgOddsList[] | object | 2 | 0 | odds | ambiguous | market_probability |  |
| data.ttgOddsList[].fiveGoalsFlag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.ttgOddsList[].fiveGoalsOdds | number | 2 | 0 | odds | post_match | evaluation_only | 13.0, 13.0 |
| data.ttgOddsList[].fourGoalsFlag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.ttgOddsList[].fourGoalsOdds | number | 2 | 0 | odds | post_match | evaluation_only | 6.1, 6.1 |
| data.ttgOddsList[].oneGoalFlag | integer | 2 | 0 | odds | ambiguous | market_probability | 0, 1 |
| data.ttgOddsList[].oneGoalOdds | number | 2 | 0 | odds | ambiguous | market_probability | 4.0, 4.15 |
| data.ttgOddsList[].sevenPlusGoalsFlag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.ttgOddsList[].sevenPlusGoalsOdds | number | 2 | 0 | odds | post_match | evaluation_only | 45.0, 45.0 |
| data.ttgOddsList[].sixGoalsFlag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.ttgOddsList[].sixGoalsOdds | number | 2 | 0 | odds | post_match | evaluation_only | 27.0, 27.0 |
| data.ttgOddsList[].threeGoalsFlag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, -1 |
| data.ttgOddsList[].threeGoalsOdds | number | 2 | 0 | odds | post_match | evaluation_only | 3.7, 3.6 |
| data.ttgOddsList[].twoGoalsFlag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.ttgOddsList[].twoGoalsOdds | number | 2 | 0 | odds | post_match | evaluation_only | 3.1, 3.1 |
| data.ttgOddsList[].updateDate | string | 2 | 0 | odds | ambiguous | market_probability | '2026-05-26', '2026-05-27' |
| data.ttgOddsList[].updateTime | string | 2 | 0 | odds | ambiguous | market_probability | '09:23:23', '13:39:52' |
| data.ttgOddsList[].zeroGoalsFlag | integer | 2 | 0 | odds | post_match | evaluation_only | 0, 0 |
| data.ttgOddsList[].zeroGoalsOdds | number | 2 | 0 | odds | post_match | evaluation_only | 9.0, 9.0 |
| message | string | 1 | 0 | player | ambiguous | metadata | '操作成功' |
| success | boolean | 1 | 0 | unknown | ambiguous | exclude_until_verified | True |
| timestamp | integer | 1 | 0 | match | ambiguous | metadata | 1779864632843 |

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
