import sys
import asyncio
from datetime import datetime
from pathlib import Path
from core.orchestrator import run_job


def main():
    if len(sys.argv) < 2:
        print("用法: python src/run.py \"关键词或问题\"")
        sys.exit(1)
    query = sys.argv[1]
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = Path("reports")
    out_dir.mkdir(parents=True, exist_ok=True)
    report_path = out_dir / f"report_{ts}.md"
    asyncio.run(run_job(query=query, report_path=str(report_path)))
    print(f"报告生成: {report_path}")


if __name__ == "__main__":
    main()

