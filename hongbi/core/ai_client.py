"""AI API 调用封装"""

import json
import os
from pathlib import Path

import httpx

from .templates import WENAN_TEMPLATE, TAGS_TEMPLATE
from .styles import get_style_prompt


def _get_config():
    """获取 API 配置"""
    config_path = Path.home() / ".hongbi" / "config.toml"
    if not config_path.exists():
        raise ConfigError(
            "未找到配置，请先设置 API Key：\n"
            f"  红笔 配置 --key your-api-key\n"
            f"  配置文件路径：{config_path}"
        )

    import tomllib
    with open(config_path, "rb") as f:
        config = tomllib.load(f)

    api_key = config.get("api", {}).get("key", "")
    api_url = config.get("api", {}).get("url", "https://api.anthropic.com/v1/messages")
    api_model = config.get("api", {}).get("model", "claude-sonnet-4-6")

    if not api_key:
        raise ConfigError("API Key 未设置，请运行：红笔 配置 --key your-key")

    return api_key, api_url, api_model


class ConfigError(Exception):
    pass


def _call_llm(system_prompt, user_prompt, max_tokens=4096):
    """调用 LLM API（兼容 OpenAI 和 Claude 格式）"""

    api_key, api_url, model = _get_config()

    headers = {
        "Content-Type": "application/json",
    }

    # 尝试检测是 OpenAI 兼容 API 还是 Claude API
    if "anthropic" in api_url:
        headers["x-api-key"] = api_key
        headers["anthropic-version"] = "2023-06-01"
        body = {
            "model": model,
            "max_tokens": max_tokens,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
        }
    else:
        headers["Authorization"] = f"Bearer {api_key}"
        body = {
            "model": model,
            "max_tokens": max_tokens,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }

    try:
        with httpx.Client(timeout=120) as client:
            resp = client.post(api_url, headers=headers, json=body)
            resp.raise_for_status()
            data = resp.json()
    except httpx.HTTPError as e:
        raise RuntimeError(f"API 请求失败: {e}")

    # 解析响应（兼容不同格式）
    if "anthropic" in api_url:
        content = data["content"][0]["text"]
    else:
        content = data["choices"][0]["message"]["content"]

    return content


def generate_wenan(input_text, count=3, style="默认"):
    """生成小红书文案"""

    style_desc = get_style_prompt(style)
    system_prompt = "你是一个专业的小红书文案写手。只输出 JSON，不要有多余内容。"
    user_prompt = WENAN_TEMPLATE.format(
        input_text=input_text,
        style_desc=style_desc,
        count=count,
    )

    content = _call_llm(system_prompt, user_prompt)
    return _parse_wenan_response(content, count)


def _parse_wenan_response(content, expected_count):
    """解析 LLM 返回的文案 JSON"""

    # 尝试提取 JSON
    content = content.strip()
    if content.startswith("```"):
        # 去掉 markdown 代码块标记
        lines = content.split("\n")
        content = "\n".join(lines[1:-1])

    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        # 尝试找到 JSON 部分
        start = content.find("{")
        end = content.rfind("}") + 1
        if start >= 0 and end > start:
            try:
                data = json.loads(content[start:end])
            except json.JSONDecodeError:
                raise RuntimeError(f"AI 返回格式异常，无法解析。原始内容：\n{content[:200]}")
        else:
            raise RuntimeError(f"AI 返回格式异常，未找到 JSON。原始内容：\n{content[:200]}")

    versions = data.get("versions", data.get("data", []))

    if not versions:
        raise RuntimeError("AI 返回内容为空")

    results = []
    for v in versions[:expected_count]:
        results.append({
            "title": v.get("title", ""),
            "body": v.get("body", v.get("content", "")),
            "tags": v.get("tags", []),
        })

    return results


def generate_tags(topic, count=3):
    """生成话题标签组合"""

    system_prompt = "你是一个小红书运营专家。只输出 JSON，不要有多余内容。"
    user_prompt = TAGS_TEMPLATE.format(topic=topic, count=count)

    content = _call_llm(system_prompt, user_prompt, max_tokens=2048)
    return _parse_tags_response(content)


def _parse_tags_response(content):
    """解析 LLM 返回的标签 JSON"""

    content = content.strip()
    if content.startswith("```"):
        lines = content.split("\n")
        content = "\n".join(lines[1:-1])

    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        start = content.find("{")
        end = content.rfind("}") + 1
        if start >= 0 and end > start:
            data = json.loads(content[start:end])
        else:
            raise RuntimeError(f"标签生成返回格式异常：\n{content[:200]}")

    return data.get("groups", data.get("data", []))
