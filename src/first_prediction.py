import pandas as pd

# =========================
# 读取数据
# =========================

teams = pd.read_csv("data/teams.csv")
matches = pd.read_csv("data/matches.csv")


# =========================
# 计算球队实力分数
# =========================

def calculate_team_score(team_name):
    """
    计算单支球队的基础实力分数。

    当前模型仍然是简化版本，主要用于跑通完整预测流程。
    后面可以继续升级成 Logistic Regression、Poisson 模型或 XGBoost。
    """

    team = teams[teams["team"] == team_name]

    if team.empty:
        raise ValueError(f"teams.csv 里找不到这支球队：{team_name}")

    team = team.iloc[0]

    score = (
        team["elo_rating"] * 0.5
        + (100 - team["fifa_rank"]) * 3
        + team["recent_10_points"] * 10
        + team["market_value_million"] * 0.1
        + team["host"] * 50
    )

    return score


# =========================
# 预测单场比赛
# =========================

def predict_match(team_a, team_b):
    """
    预测一场比赛的胜 / 平 / 负概率。
    """

    score_a = calculate_team_score(team_a)
    score_b = calculate_team_score(team_b)

    total_score = score_a + score_b

    # 目前先固定平局概率为 25%
    # 后面可以根据两队实力差距、历史平局率、赔率等动态调整
    draw_prob = 0.25

    remaining_prob = 1 - draw_prob

    team_a_win_prob = remaining_prob * score_a / total_score
    team_b_win_prob = remaining_prob * score_b / total_score

    return {
        "team_a": team_a,
        "team_b": team_b,
        "team_a_score": score_a,
        "team_b_score": score_b,
        "team_a_win_prob": team_a_win_prob,
        "draw_prob": draw_prob,
        "team_b_win_prob": team_b_win_prob,
    }


# =========================
# 预测所有比赛
# =========================

def predict_all_matches():
    """
    从 matches.csv 读取所有比赛，并逐场预测。
    """

    results = []

    for _, match in matches.iterrows():
        prediction = predict_match(match["team_a"], match["team_b"])

        results.append({
            "match_id": match["match_id"],
            "stage": match["stage"],
            "team_a": prediction["team_a"],
            "team_b": prediction["team_b"],
            "team_a_score": prediction["team_a_score"],
            "team_b_score": prediction["team_b_score"],
            "team_a_win_prob": prediction["team_a_win_prob"],
            "draw_prob": prediction["draw_prob"],
            "team_b_win_prob": prediction["team_b_win_prob"],
        })

    return pd.DataFrame(results)


# =========================
# 主程序
# =========================

predictions = predict_all_matches()


# =========================
# 终端中文输出
# =========================

print("\n世界杯比赛预测结果")
print("=" * 60)

for _, row in predictions.iterrows():
    print(f"\n第 {row['match_id']} 场：{row['team_a']} vs {row['team_b']}")
    print(f"比赛阶段：{row['stage']}")
    print(f"{row['team_a']} 实力分数：{row['team_a_score']:.2f}")
    print(f"{row['team_b']} 实力分数：{row['team_b_score']:.2f}")
    print(f"{row['team_a']} 获胜概率：{row['team_a_win_prob']:.2%}")
    print(f"平局概率：{row['draw_prob']:.2%}")
    print(f"{row['team_b']} 获胜概率：{row['team_b_win_prob']:.2%}")


# =========================
# 保存中文 CSV 输出
# =========================

predictions_chinese = predictions.rename(columns={
    "match_id": "比赛编号",
    "stage": "比赛阶段",
    "team_a": "球队A",
    "team_b": "球队B",
    "team_a_score": "球队A实力分数",
    "team_b_score": "球队B实力分数",
    "team_a_win_prob": "球队A获胜概率",
    "draw_prob": "平局概率",
    "team_b_win_prob": "球队B获胜概率"
})

predictions_chinese.to_csv(
    "reports/predictions.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n预测完成！")
print("中文预测结果已经保存到：reports/predictions.csv")