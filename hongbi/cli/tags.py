"""标签子命令 - AI 推荐小红书热门标签"""

import click
from rich.console import Console
from rich.panel import Panel

from ..core.ai_client import generate_tags
from ..utils.output import save_tags

console = Console()


@click.command(name="标签")
@click.option("-i", "--input", prompt="内容主题", help="内容主题或关键词")
@click.option("-c", "--count", default=3, help="生成几组标签（组数）", show_default=True)
@click.option("-o", "--output", default="./output", help="输出目录", show_default=True)
def tags(input, count, output):
    """根据内容主题推荐热门话题标签组合"""

    console.print(f"\n[bold yellow]🏷️  正在为「{input}」生成标签组合...[/bold yellow]\n")

    try:
        results = generate_tags(input, count)
    except Exception as e:
        console.print(f"\n[bold red]❌ 生成失败: {e}[/bold red]")
        return

    for i, group in enumerate(results, 1):
        tags_text = "  ".join(f"#{t}" for t in group["tags"])
        console.print(Panel(
            tags_text,
            title=f"组合 {i}（{group['style']}）",
            border_style="yellow"
        ))

    saved = save_tags(results, input, output)
    console.print(f"\n[bold green]✅ 已保存到 {saved}[/bold green]")
