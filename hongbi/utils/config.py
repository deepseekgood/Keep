"""配置管理"""

import os
from pathlib import Path

import click

CONFIG_DIR = Path.home() / ".hongbi"
CONFIG_PATH = CONFIG_DIR / "config.toml"


def get_config_path():
    """获取配置文件路径"""
    return str(CONFIG_PATH)


def save_config(api_key, api_url=None, model=None):
    """保存 API 配置"""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    # 读取已有配置
    config = {}
    if CONFIG_PATH.exists():
        import tomllib
        with open(CONFIG_PATH, "rb") as f:
            config = tomllib.load(f)

    # 更新
    if "api" not in config:
        config["api"] = {}
    config["api"]["key"] = api_key
    if api_url:
        config["api"]["url"] = api_url
    if model:
        config["api"]["model"] = model

    # 写入
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        f.write("# 红笔配置\n")
        f.write("[api]\n")
        f.write(f'key = "{config["api"]["key"]}"\n')
        f.write(f'url = "{config["api"].get("url", "https://api.anthropic.com/v1/messages")}"\n')
        f.write(f'model = "{config["api"].get("model", "claude-sonnet-4-6")}"\n')

    return str(CONFIG_PATH)


@click.command(name="配置")
@click.option("--key", prompt="API Key", help="AI API Key")
@click.option("--url", default="https://api.anthropic.com/v1/messages",
              help="API 地址", show_default=True)
@click.option("--model", default="claude-sonnet-4-6",
              help="模型名称", show_default=True)
def config_cmd(key, url, model):
    """配置 API Key 和模型参数"""
    path = save_config(key, url, model)
    click.echo(f"\n✅ 配置已保存到：{path}")
