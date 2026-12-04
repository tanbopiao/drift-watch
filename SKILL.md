---
name: drift-watch
description: 模型与行为漂移监测：把诊断报告存为基线，之后用新报告对比，得到新增/解决/持续的漂移差异。
---

# 漂移监测（Drift Watch）

当用户要持续盯一个智能体项目的体检指标是否随时间漂移时使用。先 baseline 存基线，之后 check 出差异，status 看基线列表。

## 用法

```bash
python3 drift_watch.py baseline --report REPORT.json
python3 drift_watch.py check --report NEW.json
python3 drift_watch.py status
```

## 输出说明

baseline 落盘基线；check 输出与基线的差异报告；status 列出已存基线。
