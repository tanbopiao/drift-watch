#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Drift Watch — MCP facade (stdio).

Exposes the drift baseline/check/status workflow as MCP tools. The
drift-watch kernel stays pure-stdlib; only this facade needs mcp>=1.0.

Run:
    pip install mcp
    python mcp_server.py          # stdio transport
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "drift_watch.py")

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("drift-watch")


def _run(args):
    proc = subprocess.run([sys.executable, SCRIPT] + args,
                          capture_output=True, text=True, timeout=900)
    return {"ok": proc.returncode == 0,
            "stdout": proc.stdout[-4000:], "stderr": proc.stderr[-1000:]}


@mcp.tool()
def baseline(report: str) -> dict:
    """把一份诊断报告 JSON 存为漂移基线。report 为报告文件路径。"""
    if not os.path.isfile(report):
        return {"ok": False, "error": f"report not found: {report}"}
    return _run(["baseline", "--report", report])


@mcp.tool()
def check(report: str) -> dict:
    """用一份新的诊断报告与基线对比，返回漂移差异（新增/解决/持续）。

    report 为新报告 JSON 文件路径；也可先用 run_diagnostic 生成报告。
    """
    if not os.path.isfile(report):
        return {"ok": False, "error": f"report not found: {report}"}
    return _run(["check", "--report", report])


@mcp.tool()
def status() -> dict:
    """查看当前已存基线列表。"""
    return _run(["status"])


if __name__ == "__main__":
    mcp.run()
