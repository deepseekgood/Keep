"""输出和文件保存"""

import json
import os
from datetime import datetime
from pathlib import Path


def ensure_dir(path):
    """确保输出目录存在"""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def save_wenan(results, output_dir="."):
    """保存文案到文件"""
    out = ensure_dir(output_dir)
    saved = 0

    for i, r in enumerate(results, 1):
        filepath = out / f"draft_{i}.md"
        content = _format_wenan_md(r)
        filepath.write_text(content, encoding="utf-8")
        saved += 1

    # 保存 JSON 记录
    record = {
        "type": "wenan",
        "time": datetime.now().isoformat(),
        "count": len(results),
        "results": results,
    }
    record_path = out / f"红笔记录_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    record_path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")

    return saved


def _format_wenan_md(item):
    """格式化为小红书风格 markdown"""
    title = item.get("title", "")
    body = item.get("body", "")
    tags = item.get("tags", [])

    # 正文排版优化
    body = _format_body(body)

    # 标签
    tags_text = " ".join(f"#{t}" for t in tags)

    md = f"# {title}\n\n"
    md += f"{body}\n\n"
    md += f"---\n{tags_text}\n"

    return md


def _format_body(body):
    """排版美化：确保段落之间有空格，优化 emoji 间距"""
    lines = body.split("\n")
    formatted = []
    for line in lines:
        line = line.strip()
        if line:
            formatted.append(line)
        else:
            formatted.append("")
    return "\n\n".join(formatted) if not any(l == "" for l in formatted) else "\n".join(formatted)


def save_tags(results, topic, output_dir="."):
    """保存标签到文件"""
    out = ensure_dir(output_dir)
    filepath = out / f"tags_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"

    md = f"# 标签推荐：{topic}\n\n"
    for g in results:
        md += f"## {g.get('style', '组合')}\n\n"
        tags_text = " ".join(f"#{t}" for t in g.get("tags", []))
        md += f"{tags_text}\n\n"

    filepath.write_text(md, encoding="utf-8")
    return str(filepath)
