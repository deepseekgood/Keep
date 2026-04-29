"""红笔 - 小红书批量内容生产工具"""

import click

from .wenan import wenan
from .cover import cover
from .tags import tags
from .yijian import yijian
from ..utils.config import config_cmd


@click.group()
@click.version_option(version="0.1.0", prog_name="红笔")
def cli():
    """红笔 - 小红书批量内容生产工具"""


cli.add_command(wenan)
cli.add_command(cover)
cli.add_command(tags)
cli.add_command(yijian)
cli.add_command(config_cmd)


if __name__ == "__main__":
    cli()
