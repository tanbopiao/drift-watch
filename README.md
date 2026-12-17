# Drift Watch

> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
Your diagnostic report is a snapshot. **Drift Watch turns it into a
monitoring loop**: store a baseline, re-run the diagnostic on a schedule,
and diff the new report against the baseline — what is new, what was fixed,
what changed severity, what persists. A new HIGH finding exits non-zero, so
a cron job can alert you the moment your deployment drifts.

Works with any diagnostic report whose findings carry a stable `id` and
`severity` — including all of our packages (environment, memory persistence,
answer trust, cost, retrieval quality, SOP).


## Agent 一键接入

给智能体/Agent 用的最短路径：

```bash
# 1. 安装
git clone https://github.com/tanbopiao/drift-watch.git && cd drift-watch

# 2. 验证（从源码克隆本仓后）
# 见 README 快速开始
```

完整自装手册（环境确认 → 安装 → 接入方式 → 验证 → 常见问题）见 **[docs/agent-setup.md](docs/agent-setup.md)**；何时用哪个组件见根目录 `SKILL.md`。
## Quick start

Requires Python 3.8+. **No dependencies** — standard library only.

1. **Store the baseline** (right after the first clean-up):

   ```bash
   python drift_watch.py baseline --report /srv/agent/env_diag_reports/env_diagnostic_report.json
   ```

2. **Re-run and diff** (manually, or from cron):

   ```bash
   python drift_watch.py check \
       --cmd "python env_diagnose.py /srv/agent" \
       --report-dir /srv/agent/env_diag_reports
   ```

   Exit code `1` = new HIGH finding(s) — investigate. Exit code `0` = no
   new high findings.

## Scheduled monitoring (the subscription model, self-hosted)

Typical crontab — re-run daily at 07:05, accept the new state only when
there are no new high findings:

```cron
5 7 * * * cd /srv/ops && python drift_watch.py check \
    --cmd "python env_diagnose.py /srv/agent" \
    --report-dir /srv/agent/env_diag_reports --update \
    || mail -s "drift alert: new high findings" you@example.com
```

`--update` accepts the new report as the baseline **only when there are no
new HIGH findings** — an alert run never silently resets the baseline.

## Commands

| Command | What it does |
|---|---|
| `baseline --report R.json [--name N]` | Store a report as the drift baseline |
| `check --cmd "..." --report-dir D [--update]` | Re-run the tool, diff vs baseline, alert on new high |
| `status` | List stored baselines |

## Sharing

Send the diff output or both reports to **195162494@qq.com** — we will help
you interpret the drift and, if you want, take over the monitoring as a
managed service.

## License

MIT — see [LICENSE](LICENSE).

## MCP / Skill 封装

- **MCP**：`pip install mcp && python mcp_server.py`（stdio 传输），暴露只读体检工具；门面依赖 `mcp>=1.0`，诊断内核保持纯标准库。
- **Skill**：仓库根目录带 `SKILL.md`（Agent Skills 格式），可直接挂入支持技能的智能体。

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">
  🌐 <a href="https://www.huodouai.com">火斗云智AIOS · 官网</a> ｜
  🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">魔搭 · ModelScope</a> ｜
  🧭 <a href="https://github.com/tanbopiao#从这里开始--start-here">更多作品 · 门面导航</a>
</p>

<p align="center"><sub>Portal links auto-appended · 只增不覆盖 · Powered by 火斗云智AIOS</sub></p>
<!-- PORTAL:END -->


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is drift-watch?**
Drift Watch (drift-watch) — Your diagnostic report is a snapshot. Drift Watch turns it into a monitoring loop: store a baseline, re-run the diagnost. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.
