import asyncio
from pathlib import Path
from typing import List

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from pydantic import BaseModel

from ..core.orchestrator import run_job


app = FastAPI(title="舆情系统 - 最小Web前端")


INDEX_HTML = """
<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="utf-8"/>
    <meta name="viewport" content="width=device-width, initial-scale=1"/>
    <title>舆情系统 · 最小前端</title>
    <style>
      body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, 'Noto Sans', sans-serif; margin: 2rem; }
      input[type=text] { width: 420px; padding: 8px; }
      button { padding: 8px 12px; }
      .log { white-space: pre-wrap; background: #f7f7f7; padding: 8px; border-radius: 6px; }
      .reports a { display: block; margin: 4px 0; }
    </style>
  </head>
  <body>
    <h1>舆情系统 · 最小前端</h1>
    <div>
      <label>查询：</label>
      <input id="q" type="text" value="武汉大学 舆情" />
      <label><input id="overwrite" type="checkbox" checked />覆盖旧报告</label>
      <label style="margin-left:12px"><input id="trust_all" type="checkbox" />信任所有证书(受限网络临时用)</label>
      <button onclick="runJob()">运行</button>
    </div>
    <h2>状态</h2>
    <div id="log" class="log">等待运行...</div>
    <h2>报告列表</h2>
    <div id="reports" class="reports"></div>

    <script>
    async function loadReports() {
      const r = await fetch('/reports');
      const j = await r.json();
      const box = document.getElementById('reports');
      box.innerHTML = '';
      j.files.forEach(name => {
        const a = document.createElement('a');
        a.href = '/reports/' + encodeURIComponent(name);
        a.textContent = name;
        box.appendChild(a);
      });
    }

    async function runJob() {
      const q = document.getElementById('q').value;
      const overwrite = document.getElementById('overwrite').checked;
      const trust_all = document.getElementById('trust_all').checked;
      document.getElementById('log').textContent = '正在运行...';
      try {
        const r = await fetch('/run', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ query: q, overwrite, trust_all })
        });
        const txt = await r.text();
        let j;
        try { j = JSON.parse(txt); } catch(e) {
          document.getElementById('log').textContent = '错误: 返回的不是JSON: ' + txt.slice(0, 120);
          return;
        }
        if (!j.ok) {
          document.getElementById('log').textContent = '运行失败: ' + (j.error || '未知错误');
          return;
        }
        document.getElementById('log').textContent = '完成: ' + j.report_path;
        await loadReports();
      } catch (e) {
        document.getElementById('log').textContent = '错误: ' + e;
      }
    }

    loadReports();
    </script>
  </body>
</html>
"""


class RunPayload(BaseModel):
    query: str
    overwrite: bool = True
    trust_all: bool = False


@app.get("/", response_class=HTMLResponse)
async def index():
    return INDEX_HTML


@app.get("/reports")
async def list_reports():
    p = Path("reports")
    p.mkdir(parents=True, exist_ok=True)
    files: List[str] = []
    for f in sorted(p.glob("*.md")):
        files.append(f.name)
    return JSONResponse({"files": files})


@app.get("/reports/{name}")
async def get_report(name: str):
    path = Path("reports") / name
    if path.exists():
        return FileResponse(path)
    return JSONResponse({"error": "not_found"}, status_code=404)


@app.post("/run")
async def run(payload: RunPayload):
    # 清理旧报告（如选择覆盖）
    out_dir = Path("reports")
    out_dir.mkdir(parents=True, exist_ok=True)
    if payload.overwrite:
        for f in out_dir.glob("*.md"):
            try:
                f.unlink()
            except Exception:
                pass

    # SSL 证书策略：允许通过前端开关暂时信任所有证书（企业网关场景）
    import os as _os
    if payload.trust_all:
        _os.environ["TRUST_ALL_CERTS"] = "1"
    else:
        if "TRUST_ALL_CERTS" in _os.environ:
            del _os.environ["TRUST_ALL_CERTS"]

    report_path = out_dir / "report_latest.md"
    try:
        await run_job(query=payload.query, report_path=str(report_path))
        return JSONResponse({"ok": True, "report_path": str(report_path)})
    except Exception as e:
        # 返回 JSON 错误，避免前端解析失败
        return JSONResponse({"ok": False, "error": str(e)}, status_code=500)
