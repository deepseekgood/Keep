"""封面图生成 - 小红书风格封面"""

import os
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

# 小红书封面推荐尺寸：竖屏 3:4
COVER_WIDTH = 1242
COVER_HEIGHT = 1660

# 配色方案
COLORS = [
    ("#FF6B6B", "#EE5A24", "#FFFFFF", "#FFEAA7"),   # 红橙
    ("#A29BFE", "#6C5CE7", "#FFFFFF", "#DFE6E9"),   # 紫
    ("#FD79A8", "#E84393", "#FFFFFF", "#FDCB6E"),   # 粉
    ("#00CEC9", "#00B894", "#FFFFFF", "#FDCB6E"),   # 青
    ("#FDCB6E", "#F39C12", "#2D3436", "#FFFFFF"),   # 金
    ("#636E72", "#2D3436", "#FFFFFF", "#FDCB6E"),   # 黑灰
]

# 半透明遮罩层颜色
OVERLAY_COLORS = [
    (0, 0, 0, 100),     # 黑色半透明
    (0, 0, 0, 140),     # 黑色更深
    (255, 255, 255, 80), # 白色半透明
]

FONT_PATHS = [
    "C:/Windows/Fonts/msyhbd.ttc",
    "C:/Windows/Fontmsyh.ttc",
    "C:/Windows/Fonts/simhei.ttf",
    "C:/Windows/Fonts/simsun.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
]


def _find_font(size=80):
    for path in FONT_PATHS:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def _hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def _draw_gradient(draw, width, height, color1, color2):
    r1, g1, b1 = _hex_to_rgb(color1)
    r2, g2, b2 = _hex_to_rgb(color2)
    for y in range(height):
        ratio = y / height
        r = int(r1 * (1 - ratio) + r2 * ratio)
        g = int(g1 * (1 - ratio) + g2 * ratio)
        b = int(b1 * (1 - ratio) + b2 * ratio)
        draw.line([(0, y), (width, y)], fill=(r, g, b))


def _draw_decorative_circles(draw, width, height, color):
    c_r, c_g, c_b = _hex_to_rgb(color)
    seed = random.randint(0, 9999)
    rand = random.Random(seed)
    for _ in range(8):
        cx = rand.randint(50, width - 50)
        cy = rand.randint(50, height - 50)
        r = rand.randint(20, 120)
        draw.ellipse(
            [(cx - r, cy - r), (cx + r, cy + r)],
            fill=(c_r, c_g, c_b, 60),
            outline=None,
        )


def _draw_text_with_shadow(draw, text, position, font, fill_color, shadow_offset=4):
    x, y = position
    if isinstance(fill_color, tuple) and len(fill_color) == 3:
        draw.text((x + shadow_offset, y + shadow_offset), text, font=font,
                  fill=(0, 0, 0, 160))
    else:
        draw.text((x + shadow_offset, y + shadow_offset), text, font=font,
                  fill=(0, 0, 0, 160))
    draw.text((x, y), text, font=font, fill=fill_color)


def _auto_wrap_text(text, font, max_width, draw):
    words = list(text)
    lines = []
    current_line = ""
    for char in words:
        test_line = current_line + char
        bbox = draw.textbbox((0, 0), test_line, font=font)
        if bbox[2] - bbox[0] <= max_width:
            current_line = test_line
        else:
            lines.append(current_line)
            current_line = char
    if current_line:
        lines.append(current_line)
    return lines


def _load_background_image(image_path, width, height):
    """加载本地图片并裁剪为封面尺寸"""
    img = Image.open(image_path).convert("RGBA")
    # 等比缩放裁剪
    img_ratio = img.width / img.height
    target_ratio = width / height
    if img_ratio > target_ratio:
        new_w = int(img.height * target_ratio)
        new_h = img.height
        offset = (img.width - new_w) // 2
        img = img.crop((offset, 0, offset + new_w, new_h))
    else:
        new_w = img.width
        new_h = int(img.width / target_ratio)
        offset = (img.height - new_h) // 2
        img = img.crop((0, offset, new_w, offset + new_h))
    img = img.resize((width, height), Image.LANCZOS)
    return img


def generate_cover(title, subtitle="", template_id=1, output_dir=".", background_image=None):
    """生成小红书封面图

    Args:
        title: 标题文字
        subtitle: 副标题
        template_id: 配色模板编号 (1-6)，有背景图时控制遮罩样式
        output_dir: 输出目录
        background_image: 背景图片路径，传 None 则用渐变色背景
    """

    color_idx = (template_id - 1) % len(COLORS)
    bg_start, bg_end, text_color, accent_color = COLORS[color_idx]

    if background_image and os.path.exists(background_image):
        # 使用本地图片作为背景
        img = _load_background_image(background_image, COVER_WIDTH, COVER_HEIGHT)
        draw = ImageDraw.Draw(img, "RGBA")
        # 加半透明遮罩，确保文字可读
        overlay_alpha = [80, 120, 160, 200][(template_id - 1) % 4]
        overlay_color = (0, 0, 0, overlay_alpha)
        draw.rectangle([(0, 0), (COVER_WIDTH, COVER_HEIGHT)], fill=overlay_color)
        # 底部渐变遮罩（让底部文字更清晰）
        for y in range(COVER_HEIGHT - 300, COVER_HEIGHT):
            ratio = (y - (COVER_HEIGHT - 300)) / 300
            alpha = int(ratio * 180)
            draw.line([(0, y), (COVER_WIDTH, y)], fill=(0, 0, 0, alpha))
        t_color = _hex_to_rgb(text_color)
    else:
        # 渐变色背景
        img = Image.new("RGBA", (COVER_WIDTH, COVER_HEIGHT))
        draw = ImageDraw.Draw(img)
        _draw_gradient(draw, COVER_WIDTH, COVER_HEIGHT, bg_start, bg_end)
        _draw_decorative_circles(draw, COVER_WIDTH, COVER_HEIGHT, accent_color)
        t_color = _hex_to_rgb(text_color)

    # 加载字体
    title_font = _find_font(120)
    subtitle_font = _find_font(56)

    # 绘制标题
    title_y = COVER_HEIGHT // 2 - 200
    title_lines = _auto_wrap_text(title, title_font, COVER_WIDTH - 160, draw)

    for i, line in enumerate(title_lines):
        bbox = draw.textbbox((0, 0), line, font=title_font)
        tw = bbox[2] - bbox[0]
        x = (COVER_WIDTH - tw) // 2
        y = title_y + i * 150
        _draw_text_with_shadow(draw, line, (x, y), title_font, t_color)

    # 绘制副标题
    if subtitle:
        sub_y = title_y + len(title_lines) * 150 + 60
        bbox = draw.textbbox((0, 0), subtitle, font=subtitle_font)
        sw = bbox[2] - bbox[0]
        sx = (COVER_WIDTH - sw) // 2
        draw.text((sx, sub_y), subtitle, font=subtitle_font,
                  fill=(t_color[0], t_color[1], t_color[2], 200))

    # 保存
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    safe_title = "".join(c for c in title if c.isalnum() or c in " _-")[:10] or "cover"
    filepath = output_path / f"cover_{template_id}_{safe_title}.png"

    img = img.convert("RGB")
    img.save(filepath, "PNG")
    return str(filepath)
