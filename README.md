# 世界杯预测与投注决策系统

这是一个可回测、可解释、可扩展的足球 1X2 预测与投注决策项目。当前主线包括：

- Version 1：本地 CSV/YAML 驱动的投注决策与回测引擎
- Version 2：历史数据训练、多分类概率模型与概率校准
- Version 2.5：训练前数据质量审计、泄漏检查、异常检查与质量评分
- Version 3.0：API Discovery & Raw Data Profiling
- Version 3.1：Firo raw JSON 标准化为内部 CSV schema

## 安装依赖

```powershell
python -m pip install -r requirements.txt
```

## Version 1：手动概率回测

使用本地 `predictions.csv` 概率跑回测：

```powershell
python -m world_cup_agent.app.main --config examples/config.yaml
```

输出目录：

```text
reports/backtest_v1/
```

主要输出：

- `bets.csv`：实际下注明细、最终下注额、盈亏、ROI、CLV
- `decisions.csv`：每场比赛每个 outcome 的市场概率、去水概率、edge、下注决策
- `summary.json` / `summary.md`：回测汇总、Brier Score、Log Loss、最大回撤

## Version 2：历史训练与概率校准

训练 baseline 模型：

```powershell
python -m world_cup_agent.training.train --config examples/training_config.yaml
```

训练输出：

```text
artifacts/models/version2_baseline.joblib
artifacts/reports/training_report.json
artifacts/reports/training_report.md
artifacts/reports/missing_values.csv
artifacts/reports/feature_importance.csv
artifacts/reports/feature_importance.md
```

使用训练好的模型接入 Version 1 回测：

```powershell
python -m world_cup_agent.app.main --config examples/config.yaml --model artifacts/models/version2_baseline.joblib
```

如果不传 `--model`，系统仍然使用 `examples/predictions.csv`，保持 Version 1 手动概率流程不变。

## Version 2.5：数据质量与审计

独立运行历史数据质量审计：

```powershell
python -m world_cup_agent.data_quality.audit --config examples/data_quality_config.yaml
```

也可以覆盖配置里的数据路径：

```powershell
python -m world_cup_agent.data_quality.audit --data examples/historical_matches.csv --config examples/data_quality_config.yaml
```

审计输出：

```text
artifacts/reports/data_quality_report.md
artifacts/reports/data_quality_report.json
artifacts/reports/data_quality_issues.csv
```

审计内容包括字段完整性、重复比赛、时间戳、来源可靠性、泄漏风险、异常值和每场比赛 `data_quality_score`。

训练配置已经支持数据质量过滤：

```yaml
data_quality:
  filter_training_data: true
  min_quality_score: 80
  exclude_critical: true
```

默认发现 critical 泄漏问题时会阻断训练：

```yaml
data_quality:
  block_on_critical: true
  allow_leakage_override: false
```

## Version 3.0：API Discovery & Raw Data Profiling

Version 3.0 只做 API 探索和字段画像，不会把 API 数据直接接入训练或回测。

先在 PowerShell 设置密钥环境变量，不要把真实 key 写进配置文件：

```powershell
$env:FIRO_API_KEY="your_api_key_here"
$env:FIRO_PRIVATE_KEY="your_private_key_here"
```

抓取 Firo raw sample：

```powershell
python -m world_cup_agent.api_discovery.fetch_sample --config examples/api_discovery_config.yaml
```

只抓取某一个 request：

```powershell
python -m world_cup_agent.api_discovery.fetch_sample --config examples/api_discovery_config.yaml --request firo_football_info
```

生成字段画像报告：

```powershell
python -m world_cup_agent.api_discovery.profiler --input data/raw/firo_football_info.json --output artifacts/reports/api_profile_firo_football_info
```

安全规则：

- 配置文件只写环境变量名，例如 `FIRO_API_KEY`
- raw response 只用于探索，不直接进模型
- API key、private key、signature 会从 metadata、报告和可解析 raw body 中脱敏
- `data/raw/*.json`、`data/raw/*.html`、`data/raw/*.txt` 已被 `.gitignore` 忽略
- 字段分类只是初步建议，需要人工审查 profile report 后再设计 normalized schema

## Version 3.1：Firo Normalization Layer

把 Firo raw JSON 转成内部统一 CSV：

```powershell
python -m world_cup_agent.integrations.firo.cli --raw-dir data/raw --output-dir data/normalized/firo
```

输出目录：

```text
data/normalized/firo/
```

主要输出：

- `matches.csv`：比赛主数据，包含 `match_id`、开赛时间、主客队、赛事、来源信息
- `odds_snapshots.csv`：赔率快照，一行一个 outcome；HAD 映射为 `1x2`，HHAD 映射为 `handicap_1x2`
- `match_features.csv`：赛前特征候选字段，不混入赛后赛果
- `injuries.csv`：伤停信息
- `results.csv`：赛后标签，只用于评估或训练标签，不可作为赛前特征
- `source_metadata.csv`：接口来源、抓取时间、raw 文件和 profile 报告路径

对 normalized matches 做数据质量审计：

```powershell
python -m world_cup_agent.data_quality.audit --config examples/firo_normalized_data_quality_config.yaml
```

注意：

- raw JSON 仍然不提交到 git
- normalized CSV 可以作为后续审计、建模和回测的数据准备层
- `results.csv` 是赛后标签，不能进入赛前特征
- `odds_snapshots.csv` 后续可用于市场隐含概率、CLV 和赔率波动分析

## 示例输入

`examples/` 下包含 demo 配置和样例数据：

- `matches.csv`：比赛基础信息
- `predictions.csv`：手动模型概率和 `confidence_factor`
- `odds.csv`：decimal odds 和可选 closing odds
- `results.csv`：赛果
- `historical_matches.csv`：Version 2 训练样例
- `training_config.yaml`：训练、校准、数据质量配置
- `api_discovery_config.yaml`：Firo API discovery 配置
- `firo_normalized_data_quality_config.yaml`：normalized Firo 数据质量审计配置

`confidence_factor` 不会修改模型概率本身，只影响 adjusted edge 和 fractional Kelly 下注强度。

## 运行测试

```powershell
python -m unittest discover -s tests -p "test_*.py"
```
