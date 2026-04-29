"""文案子命令 - 批量生成小红书文案"""

import click
from rich.console import Console
from rich.table import Table

from ..core.ai_client import generate_wenan
from ..utils.output import save_wenan

console = Console()


@click.command(name="文案")
@click.option("-i", "--input", prompt="文案内容", help="参考文案或主题")
@click.option("-c", "--count", default=3, help="生成数量", show_default=True)
@click.option("-s", "--style", default="默认",
              type=click.Choice(["默认", "吐槽", "温柔", "干货", "情绪"]),
              help="文案风格", show_default=True)
@click.option("-o", "--output", default="./output", help="输出目录", show_default=True)
def wenan(input, count, style, output):
    """输入文案或主题，AI 生成多个不同风格版本"""

    console.print(f"\n[bold yellow]✏️  正在生成 {count} 篇 {style} 风格文案...[/bold yellow]\n")

    try:
        results = generate_wenan(input, count, style)
    except Exception as e:
        console.print(f"\n[bold red]❌ 生成失败: {e}[/bold red]")
        return

    # 打印预览
    table = Table(title="生成结果预览", show_lines=True)
    table.add_column("#", style="cyan")
    table.add_column("标题", style="green")
    table.add_column("正文预览", style="white", width=40)
    table.add_column("标签数", style="yellow")

    for i, r in enumerate(results, 1):
        preview = r["body"][:60] + "..." if len(r["body"]) > 60 else r["body"]
        table.add_row(str(i), r["title"], preview, str(len(r["tags"])))

    console.print(table)

    # 保存文件
    saved = save_wenan(results, output)
    console.print(f"\n[bold green]✅ 已保存 {saved} 篇文案到 {output}/[/bold green]")
