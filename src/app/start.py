"""
启动说明与示例（推荐把命令直接复制执行）：

1) 激活虚拟环境
   - source .venv/bin/activate

2) 启动 Web 服务（方式一：通过本文件）
   - python src/app/start.py --port 8000 --reload
   - 如在企业网络遇到证书拦截，可增加：--trust-all

3) 启动 Web 服务（方式二：直接用 uvicorn 模块）
   - python -m uvicorn src.app.server:app --reload --port 8000

4) 启用 LLM（火山引擎 Ark）可选：
   - 在同一终端设置环境变量（让后端进程看得见）：
       export LLM_PROVIDER=volces
       export VOLCES_MODEL="ep-20251030163900-5bp7m"
       export ARK_API_KEY="你的Ark密钥"   # 或 VOLCES_API_KEY
       # 可选，已有默认：
       export VOLCES_BASE_URL="https://ark.cn-beijing.volces.com"
       export VOLCES_API_PATH="/api/v3/chat/completions"
       # 若网络证书受限：
       export TRUST_ALL_CERTS=1

5) 访问前端页面：
   - http://localhost:8000/
   - 输入关键词，勾选“覆盖旧报告”，必要时勾选“信任所有证书(受限网络临时用)”后点击运行。

说明：
- 本文件用于以编程方式启动 uvicorn，也可以传参快速开启“信任证书”与重载等选项。
- 使用方式与直接运行 uvicorn 等价；任选其一即可。
"""

import argparse
import os
import uvicorn


def main():
    parser = argparse.ArgumentParser(description="启动舆情系统最小Web前端")
    parser.add_argument("--host", default="127.0.0.1", help="监听地址")
    parser.add_argument("--port", type=int, default=8000, help="监听端口")
    parser.add_argument("--reload", action="store_true", help="代码热重载(开发模式)")
    parser.add_argument("--trust-all", action="store_true", help="信任所有SSL证书(企业网络临时用)")
    args = parser.parse_args()

    # 可选：信任所有证书，绕过企业网络的自签名证书问题
    if args.trust_all:
        os.environ["TRUST_ALL_CERTS"] = "1"

    # 启动 uvicorn 服务，加载 src.app.server:app
    uvicorn.run(
        "src.app.server:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
    )


if __name__ == "__main__":
    main()

