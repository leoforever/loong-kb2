"""Gunicorn config for loong-kb — reads server from config.yaml"""

import os
import sys
from pathlib import Path

# Ensure config_loader can be imported
sys.path.insert(0, str(Path(__file__).parent))

# ⚠ 不要在这里 import app.config——master 进程一旦加载并把 _config 缓存住，
# 之后 SIGHUP 换 worker 都是 fork 自 master，会继承这份陈旧缓存（12-14 实锤：
# config 已改 llamacpp，页面上仍是启动时的 BAAI/siliconflow）。
# 这里用最原始的方式读 yaml，与 app 的模块缓存彻底隔离。
try:
    import yaml
    with open(Path(__file__).parent / 'config.yaml', 'r', encoding='utf-8') as f:
        _raw = yaml.safe_load(f) or {}
    _srv = _raw.get('server', {})
    bind = f"{_srv.get('host', '0.0.0.0')}:{_srv.get('port', 5001)}"
except Exception:
    # Fallback to defaults if config.yaml not found
    bind = "0.0.0.0:5001"

workers = 1
worker_class = "gevent"
worker_connections = 1000
max_requests = 0
timeout = 300
keepalive = 65
accesslog = "-"
errorlog = "-"
loglevel = "info"