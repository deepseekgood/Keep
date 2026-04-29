"""封面子命令 - 批量生成封面图"""

import click
from rich.console import Console

from ..image.cover_gen import generate_cover
from ..utils.output import ensure_dir

console = Console()


@click.command(name="封面")
@click.option("-t", "--title", prompt="封面标题", help="封面标题文字")
@click.option("-s", "--subtitle", default="", help="副标题（可选）")
@click.option("-n", "--template", default=1, type=int,
              help="模板编号 (1-5)", show_default=True)
@click.option("--image", default=None, help="背景图片路径（传本地图片文件，不传则用渐变色）")
@click.option("-o", "--output", default="./output", help="输出目录", show_default=True)
def cover(title, subtitle, template, image, output):
    """生成小红书风格封面图"""

    out_dir = ensure_dir(output)

    console.print(f"\n[bold yellow]🖼️  正在生成封面图...[/bold yellow]")
    console.print(f"   标题: {title}")
    console.print(f"   模板: #{template}")

    if image:
        console.print(f"   背景图片: {image}")
    else:
        console.print(f"   背景: 渐变色（可用 --image 指定图片）")

    try:
        path = generate_cover(
            title=title,
            subtitle=subtitle,
            template_id=template,
            output_dir=out_dir,
            background_image=image,
        )
        console.print(f"\n[bold green]✅ 封面已保存: {path}[/bold green]")
    except Exception as e:
        console.print(f"\n[bold red]❌ 生成失败: {e}[/bold red]")
