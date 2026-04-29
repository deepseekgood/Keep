"""一键命令 - 完整流程：文案+封面+标签全搞定"""

import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from ..core.ai_client import generate_wenan, generate_tags
from ..image.cover_gen import generate_cover
from ..utils.output import save_wenan, save_tags, ensure_dir

console = Console()


@click.command(name="一键")
@click.option("-i", "--input", prompt="内容主题", help="文案主题或参考内容")
@click.option("-t", "--title", help="封面标题（不传则用文案标题）")
@click.option("-c", "--count", default=3, help="生成数量", show_default=True)
@click.option("-s", "--style", default="默认",
              type=click.Choice(["默认", "吐槽", "温柔", "干货", "情绪"]),
              help="文案风格", show_default=True)
@click.option("--cover-image", default=None, help="封面背景图片路径（不传则用渐变色）")
@click.option("--no-cover", is_flag=True, help="跳过封面生成")
@click.option("-o", "--output", default="./output", help="输出目录", show_default=True)
def yijian(input, title, count, style, cover_image, no_cover, output):
    """一键生成完整图文：文案 + 封面 + 标签"""

    out_dir = ensure_dir(output)
    console.print(f"\n[bold yellow]🚀 一键生成启动：{count} 篇 {style} 风格内容[/bold yellow]")

    # 1. 生成文案
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        progress.add_task(description="✏️  生成文案中...", total=None)
        try:
            wenan_results = generate_wenan(input, count, style)
        except Exception as e:
            console.print(f"\n[bold red]❌ 文案生成失败: {e}[/bold red]")
            return

    # 打印文案预览
    table = Table(title="文案预览", show_lines=True)
    table.add_column("#", style="cyan")
    table.add_column("标题", style="green")
    table.add_column("正文预览", style="white", width=40)
    for i, r in enumerate(wenan_results, 1):
        preview = r["body"][:50] + "..."
        table.add_row(str(i), r["title"], preview)
    console.print(table)

    # 2. 生成封面
    if not no_cover:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            progress.add_task(description="🖼️  生成封面图中...", total=None)
            try:
                cover_title = title or wenan_results[0]["title"]
                cover_path = generate_cover(
                    title=cover_title,
                    subtitle=style,
                    template_id=1,
                    output_dir=out_dir,
                    background_image=cover_image,
                )
                console.print(f"   封面: {cover_path}")
            except Exception as e:
                console.print(f"   [yellow]⚠️  封面生成跳过: {e}[/yellow]")

    # 3. 生成标签
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        progress.add_task(description="🏷️  生成标签中...", total=None)
        try:
            tag_results = generate_tags(input, 2)
            for g in tag_results:
                tags_text = "  ".join(f"#{t}" for t in g["tags"])
                console.print(f"   [{g['style']}] {tags_text}")
        except Exception as e:
            console.print(f"   [yellow]⚠️  标签生成跳过: {e}[/yellow]")

    # 4. 保存
    saved_wenan = save_wenan(wenan_results, out_dir)
    console.print(f"\n[bold green]✅ 完成！{saved_wenan} 篇文案已保存到 {output}/[/bold green]")
