"""
Config loader for loong-kb
"""
import yaml
from pathlib import Path

CONFIG_PATH = Path(__file__).parent.parent / 'config.yaml'

_config = None

def load_config():
    global _config
    if _config is not None:
        return _config
    try:
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            _config = yaml.safe_load(f) or {}
    except Exception:
        _config = {}
    return _config

def reload_config():
    """Force reload config from disk"""
    global _config
    _config = None
    return load_config()

def get_server_config():
    cfg = load_config()
    server = cfg.get('server', {})
    return {
        'host': server.get('host', '0.0.0.0'),
        'port': server.get('port', 5001),
        'max_upload_size': server.get('max_upload_size', 16 * 1024 * 1024),
    }

def get_minimax_config():
    cfg = load_config()
    mm = cfg.get('minimax', {})
    return {
        'api_key': mm.get('api_key', ''),
        'base_url': mm.get('base_url', 'https://api.minimaxi.com/anthropic'),
        'model': mm.get('model', 'MiniMax-M2.7'),
    }

def _get_provider_nodes():
    """获取所有 LLM provider 节点。

    兼容两种 config.yaml 布局：
      旧: 顶层 {minimax: {...}, qwen: {...}, siliflow: {...}}，llm.provider 指向名字
      新: llm: {provider: siliflow, minimax: {...}, qwen: {...}, siliflow: {...}}
    统一返回 {provider名: 节点dict}。
    """
    cfg = load_config()
    llm = cfg.get('llm', {})
    nodes = {}
    # 新布局：provider 节点嵌套在 llm 下面（dict 类型的子键，且声明了 type）
    for k, v in llm.items():
        if isinstance(v, dict) and v.get('type'):
            nodes[k] = v
    # 旧布局：顶层节点
    for k, v in cfg.items():
        if isinstance(v, dict) and v.get('type') and k not in nodes:
            nodes[k] = v
    return nodes


def get_llm_config():
    """返回当前选定的 LLM 提供者配置
    llm.provider 指向 provider 配置名，节点里的 type 字段决定 backend 类型
    """
    cfg = load_config()
    llm = cfg.get('llm', {})
    provider_name = llm.get('provider', 'minimax')   # e.g. 'qwen' 或 'minimax'
    base = {
        'provider': provider_name,
        'max_tokens': llm.get('max_tokens', 2048),
    }
    provider_cfg = _get_provider_nodes().get(provider_name, {})
    backend_type = provider_cfg.get('type', 'minimax')   # type 字段声明 backend 类型
    model = provider_cfg.get('model', '')
    return {**base, 'backend_type': backend_type, 'model': model, **provider_cfg}


def get_qwen_config():
    cfg = load_config()
    nodes = _get_provider_nodes()
    qw = nodes.get('qwen') or nodes.get('siliflow') or {}
    return {
        'base_url': qw.get('base_url', 'http://10.40.65.220:8080/qwen3_5'),
        'model': qw.get('model', 'Qwen3.5-27B-W8A8'),
        'api_key': qw.get('api_key', ''),   # 可选：配置了则 Bearer 鉴权，否则匿名
    }


def get_llm_provider_options():
    """动态生成 LLM provider 下拉选项，供前端使用。

    扫描 config.yaml 中所有声明了 type 字段的 provider 节点（兼容顶层/嵌套两种布局），
    返回 [(provider名, 显示标签), ...]，标签格式为 'provider名 (model名)'。
    配置不完整的 provider（缺 model）不纳入列表。
    """
    nodes = _get_provider_nodes()
    options = []
    for name, node in nodes.items():
        model = (node.get('model') or '').strip()
        if not model:
            # 未配置 model 的 provider 不可用，跳过
            continue
        options.append((name, f'{name} ({model})'))
    return options




def get_embedding_config():
    cfg = load_config()
    emb = cfg.get('embedding', {})
    return {
        'provider': emb.get('provider', 'ollama'),
        'ollama': emb.get('ollama', {'url': 'http://127.0.0.1:11434/api/embeddings', 'model': 'bge-m3:latest'}),
        'openai': emb.get('openai', {'api_key': '', 'base_url': 'https://api.openai.com/v1', 'model': 'text-embedding-3-small'}),
        'siliconflow': emb.get('siliconflow', {'api_key': '', 'model': 'BAAI/bge-m3', 'base_url': 'https://api.siliconflow.cn'}),
        'llamacpp': emb.get('llamacpp', {'base_url': 'http://127.0.0.1:8123', 'model': 'qwen3-embedding-0.6b'}),
    }


def get_reranker_config():
    cfg = load_config()
    rer = cfg.get('reranker', {})
    provider = rer.get('provider')
    if not provider:
        return {'enabled': False}
    sf = rer.get(provider, {})
    return {
        'enabled': True,
        'provider': provider,
        'score_threshold': rer.get('score_threshold', 0.3),
        'base_url': sf.get('base_url', ''),
        provider: sf,
    }

def get_rag_server_config():
    cfg = load_config()
    rag = cfg.get('rag_server', {})
    port = rag.get('port', 5002)
    return {
        'enabled': rag.get('enabled', True),
        'base_url': rag.get('base_url', f'http://localhost:{port}').rstrip('/'),
        'local_mode': rag.get('local_mode', False),
        'port': port,
    }


def get_wx_bot_config():
    """读取微信 Bot 配置"""
    cfg = load_config()
    wx = cfg.get('wx_bot', {})
    return {
        'enabled': wx.get('enabled', False),
        'ilink_token': wx.get('ilink_token', ''),
        'ilink_base_url': wx.get('ilink_base_url', 'https://ilinkai.weixin.qq.com'),
    }