"""生成演示数据使用的商品封面。

- 出售商品：按商品类型绘制对应的商品插画封面（统一暖调摄影棚风格）。
- 求购 / 交换：参考小红书发帖默认封面风格绘制大字报式默认封面。

生成结果写入 backend/static/uploads/demo_<key>.jpg。
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

WIDTH, HEIGHT = 1000, 750

BOLD_FONT_CANDIDATES = [
    "C:/Windows/Fonts/msyhbd.ttc",
    "C:/Windows/Fonts/simhei.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    "/System/Library/Fonts/PingFang.ttc",
]
REGULAR_FONT_CANDIDATES = [
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/Deng.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    "/System/Library/Fonts/PingFang.ttc",
]

_font_cache: dict[tuple[int, bool], ImageFont.ImageFont] = {}


def _font(size: int, bold: bool = True) -> ImageFont.ImageFont:
    key = (size, bold)
    cached = _font_cache.get(key)
    if cached is not None:
        return cached
    candidates = BOLD_FONT_CANDIDATES if bold else REGULAR_FONT_CANDIDATES
    for candidate in candidates:
        path = Path(candidate)
        if not path.exists():
            continue
        try:
            font = ImageFont.truetype(str(path), size)
            _font_cache[key] = font
            return font
        except OSError:
            continue
    for candidate in BOLD_FONT_CANDIDATES + REGULAR_FONT_CANDIDATES:
        path = Path(candidate)
        if path.exists():
            try:
                font = ImageFont.truetype(str(path), size)
                _font_cache[key] = font
                return font
            except OSError:
                continue
    font = ImageFont.load_default()
    _font_cache[key] = font
    return font


def _mix(color_a, color_b, t: float) -> tuple[int, int, int]:
    return tuple(
        int(round(color_a[i] * (1 - t) + color_b[i] * t)) for i in range(3)
    )


def _rgba(color, alpha: int = 255) -> tuple[int, int, int, int]:
    return (color[0], color[1], color[2], alpha)


def _new_layer() -> Image.Image:
    return Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))


def _vertical_gradient(top, bottom) -> Image.Image:
    image = Image.new("RGBA", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(image)
    for y in range(HEIGHT):
        t = y / (HEIGHT - 1)
        draw.line([(0, y), (WIDTH, y)], fill=_rgba(_mix(top, bottom, t)))
    return image


def _add_glow(
    image: Image.Image,
    center: tuple[int, int],
    radius: int,
    color,
    alpha: int = 140,
    blur: int = 80,
) -> None:
    layer = _new_layer()
    draw = ImageDraw.Draw(layer)
    cx, cy = center
    draw.ellipse(
        [cx - radius, cy - radius, cx + radius, cy + radius],
        fill=_rgba(color, alpha),
    )
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    image.alpha_composite(layer)


def _ground_shadow(
    image: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    alpha: int = 105,
    blur: int = 22,
) -> None:
    layer = _new_layer()
    draw = ImageDraw.Draw(layer)
    draw.ellipse(
        [cx - rx, cy - ry, cx + rx, cy + ry],
        fill=(17, 48, 40, alpha),
    )
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    image.alpha_composite(layer)


def _text_width(draw: ImageDraw.ImageDraw, text: str, font) -> int:
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0]


def _text_height(draw: ImageDraw.ImageDraw, text: str, font) -> int:
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[3] - bbox[1]


# ---------------------------------------------------------------------------
# 出售商品：插画封面
# ---------------------------------------------------------------------------


def _sale_backdrop(base) -> Image.Image:
    top = _mix(base, (255, 255, 255), 0.88)
    bottom = _mix(base, (255, 255, 255), 0.68)
    image = _vertical_gradient(top, bottom)

    plane = _new_layer()
    plane_draw = ImageDraw.Draw(plane)
    plane_color = _mix(base, (255, 255, 255), 0.79)
    plane_draw.ellipse(
        [-300, 566, WIDTH + 300, 1220], fill=_rgba(plane_color, 255)
    )
    plane = plane.filter(ImageFilter.GaussianBlur(3))
    image.alpha_composite(plane)

    _add_glow(image, (160, 78), 220, (255, 255, 255), 190, 95)
    _add_glow(image, (860, 140), 150, _mix(base, (255, 255, 255), 0.42), 80, 85)

    deco = _new_layer()
    deco_draw = ImageDraw.Draw(deco)
    deco_draw.ellipse([74, 92, 134, 152], fill=(255, 255, 255, 105))
    deco_draw.ellipse([858, 560, 914, 616], fill=_rgba(_mix(base, (255, 255, 255), 0.35), 90))
    deco_draw.ellipse([112, 610, 152, 650], fill=(255, 255, 255, 90))
    image.alpha_composite(deco)
    return image


def _draw_bike(image: Image.Image, base) -> None:
    _ground_shadow(image, 506, 668, 342, 34, alpha=110, blur=22)
    draw = ImageDraw.Draw(image)

    frame = (44, 104, 184)
    frame_light = (76, 140, 220)
    dark = (43, 52, 49)

    for cx, cy in ((314, 520), (700, 520)):
        radius = 136
        draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=dark)
        draw.ellipse(
            [cx - radius + 18, cy - radius + 18, cx + radius - 18, cy + radius - 18],
            fill=(230, 238, 235),
        )
        draw.ellipse(
            [cx - radius + 28, cy - radius + 28, cx + radius - 28, cy + radius - 28],
            outline=(160, 176, 170),
            width=3,
        )
        for i in range(8):
            ang = math.radians(i * 45 + 11)
            draw.line(
                [
                    (cx + math.cos(ang) * 26, cy + math.sin(ang) * 26),
                    (
                        cx + math.cos(ang) * (radius - 34),
                        cy + math.sin(ang) * (radius - 34),
                    ),
                ],
                fill=(178, 190, 186),
                width=3,
            )
        draw.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=(90, 102, 98))
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(205, 214, 210))

    draw.line(
        [(314, 520), (410, 330), (520, 505), (314, 520)],
        fill=frame,
        width=18,
        joint="curve",
    )
    draw.line(
        [(410, 330), (652, 305), (520, 505)],
        fill=frame,
        width=18,
        joint="curve",
    )
    draw.line([(652, 305), (700, 520)], fill=frame, width=16)
    draw.line([(652, 305), (622, 238)], fill=dark, width=13)
    draw.line([(566, 228), (684, 238)], fill=dark, width=15)
    draw.line([(410, 330), (396, 274)], fill=dark, width=13)
    draw.rounded_rectangle([338, 250, 462, 288], radius=18, fill=dark)

    draw.line([(404, 332), (652, 309)], fill=frame_light, width=5)
    draw.line([(654, 312), (694, 512)], fill=frame_light, width=5)

    draw.ellipse([492, 477, 548, 533], fill=(120, 132, 128))
    draw.ellipse([502, 487, 538, 523], fill=(56, 65, 62))
    draw.line([(520, 505), (552, 540)], fill=(56, 65, 62), width=10)
    draw.rounded_rectangle([540, 532, 598, 550], radius=6, fill=(40, 47, 45))


def _draw_keyboard(image: Image.Image, base) -> None:
    _ground_shadow(image, 500, 592, 366, 40, alpha=105, blur=22)
    layer = _new_layer()
    draw = ImageDraw.Draw(layer)

    draw.rounded_rectangle([118, 218, 882, 562], radius=42, fill=(42, 38, 56))
    draw.rounded_rectangle([136, 236, 864, 544], radius=30, fill=(58, 53, 76))

    key_w, key_h, step = 34, 38, 41
    start_x, start_y = 168, 264

    def key(col: int, row: int, slots: int = 1, fill=None) -> None:
        x = start_x + col * step
        y = start_y + row * (key_h + 8)
        width = slots * step - 6
        color = fill or (244, 239, 230)
        draw.rounded_rectangle([x, y, x + width, y + key_h], radius=9, fill=color)
        draw.rounded_rectangle(
            [x + 3, y + key_h - 9, x + width - 3, y + key_h - 3],
            radius=4,
            fill=_mix(color, (0, 0, 0), 0.12),
        )

    for row in range(5):
        if row == 4:
            for col in range(3):
                key(col, row)
            key(3, row, 6, fill=(150, 122, 224))
            for col in range(9, 14):
                key(col, row)
        else:
            for col in range(14):
                color = (244, 239, 230)
                if row == 0 and col == 0:
                    color = (238, 112, 92)
                elif row == 0 and col in (1, 2):
                    color = (188, 172, 236)
                elif row == 2 and col == 13:
                    color = (188, 172, 236)
                elif row == 3 and col == 0:
                    color = (240, 201, 122)
                key(col, row, 1, fill=color)

    for row in (1, 2, 3):
        for col in range(3):
            x = 748 + col * (34 + 6)
            y = start_y + row * (key_h + 8)
            draw.rounded_rectangle(
                [x, y, x + 34, y + key_h], radius=9, fill=(232, 226, 216)
            )
            draw.rounded_rectangle(
                [x + 3, y + key_h - 9, x + 31, y + key_h - 3],
                radius=4,
                fill=(196, 189, 178),
            )

    draw.line(
        [(500, 218), (500, 176), (430, 140), (338, 166)],
        fill=(42, 38, 56),
        width=10,
        joint="curve",
    )
    draw.ellipse([324, 152, 352, 180], fill=(58, 53, 76))

    layer = layer.rotate(-6, resample=Image.BICUBIC, center=(500, 390))
    image.alpha_composite(layer)


def _draw_book(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    cover,
    spine,
    title: str | None = None,
    subtitle: str | None = None,
    text_color=(255, 255, 255),
    badge: str | None = None,
    badge_color=(240, 164, 68),
    badge_text_color=(255, 255, 255),
    page_color=(247, 241, 227),
    title_size: int = 52,
) -> None:
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(
        [x0 + 16, y0 + 14, x1 + 18, y1 + 16], radius=16, fill=(216, 202, 180)
    )
    draw.rounded_rectangle(
        [x0 + 16, y0 + 12, x1 + 14, y1 + 12], radius=16, fill=page_color
    )
    for offset in (0, 6):
        draw.line(
            [(x1 + 7 + offset, y0 + 28), (x1 + 7 + offset, y1 - 8)],
            fill=(222, 210, 190),
            width=2,
        )
    draw.rounded_rectangle(box, radius=16, fill=cover)
    draw.rounded_rectangle([x0, y0, x0 + 44, y1], radius=16, fill=spine)
    draw.rectangle([x0 + 26, y0, x0 + 44, y1], fill=spine)
    draw.line(
        [(x0 + 58, y0 + 14), (x1 - 16, y0 + 14)],
        fill=_mix(cover, (255, 255, 255), 0.32),
        width=4,
    )

    cx = (x0 + 52 + x1) / 2
    if title:
        draw.text(
            (cx, y0 + (y1 - y0) * 0.36),
            title,
            font=_font(title_size),
            fill=text_color,
            anchor="mm",
        )
    if subtitle:
        draw.text(
            (cx, y0 + (y1 - y0) * 0.56),
            subtitle,
            font=_font(28),
            fill=_mix(text_color, cover, 0.24),
            anchor="mm",
        )
    if badge:
        font = _font(22)
        width = _text_width(draw, badge, font) + 44
        height = 42
        bx = cx - width / 2
        by = y1 - 82
        draw.rounded_rectangle(
            [bx, by, bx + width, by + height], radius=21, fill=badge_color
        )
        draw.text(
            (cx, by + height / 2 - 1),
            badge,
            font=font,
            fill=badge_text_color,
            anchor="mm",
        )


def _draw_math(image: Image.Image, base) -> None:
    _ground_shadow(image, 500, 660, 300, 36, alpha=105, blur=24)
    layer = _new_layer()
    draw = ImageDraw.Draw(layer)

    _draw_book(
        draw,
        (330, 214, 728, 586),
        cover=(43, 118, 87),
        spine=(33, 96, 70),
        title="高等数学",
        subtitle="下册",
        text_color=(236, 247, 240),
    )

    _draw_book(
        draw,
        (248, 318, 690, 674),
        cover=(64, 154, 112),
        spine=(48, 126, 90),
        title="高等数学",
        subtitle="第七版",
        text_color=(255, 255, 255),
        badge="上册 · 少量笔记",
        badge_color=(246, 196, 96),
        badge_text_color=(80, 54, 12),
    )

    draw.text((604, 426), "∫", font=_font(58), fill=(120, 192, 152), anchor="mm")
    draw.text((322, 596), "π", font=_font(44), fill=(120, 192, 152), anchor="mm")

    # 中性笔
    draw.line([(716, 640), (864, 566)], fill=(60, 74, 82), width=16)
    draw.line([(726, 632), (852, 570)], fill=(96, 112, 120), width=5)
    draw.rounded_rectangle([684, 652, 722, 668], radius=8, fill=(240, 176, 84))
    draw.ellipse([842, 556, 880, 592], fill=(46, 58, 64))

    layer = layer.rotate(-4, resample=Image.BICUBIC, center=(500, 430))
    image.alpha_composite(layer)


def _draw_basketball(image: Image.Image, base) -> None:
    _ground_shadow(image, 500, 628, 196, 30, alpha=120, blur=24)
    draw = ImageDraw.Draw(image)

    cx, cy, radius = 500, 372, 188
    draw.ellipse(
        [cx - radius, cy - radius, cx + radius, cy + radius],
        fill=(198, 100, 32),
    )
    draw.ellipse(
        [cx - radius + 6, cy - radius - 4, cx + radius - 12, cy + radius - 16],
        fill=(224, 122, 46),
    )
    draw.ellipse(
        [cx - radius, cy - radius, cx + radius, cy + radius],
        outline=(150, 72, 20),
        width=8,
    )

    seam = (88, 44, 16)
    draw.line([(cx, cy - radius + 10), (cx, cy + radius - 10)], fill=seam, width=9)
    left_bbox = [cx - 1.9 * radius, cy - 0.85 * radius, cx - 0.2 * radius, cy + 0.85 * radius]
    draw.arc(left_bbox, -55, 55, fill=seam, width=9)
    right_bbox = [cx + 0.2 * radius, cy - 0.85 * radius, cx + 1.9 * radius, cy + 0.85 * radius]
    draw.arc(right_bbox, 125, 235, fill=seam, width=9)
    draw.arc(
        [cx - radius + 22, cy - radius + 22, cx + radius - 22, cy + radius - 22],
        -22,
        40,
        fill=(244, 150, 84),
        width=6,
    )

    highlight = _new_layer()
    hd = ImageDraw.Draw(highlight)
    hd.ellipse([352, 252, 436, 326], fill=(255, 255, 255, 90))
    hd.ellipse([376, 270, 410, 296], fill=(255, 255, 255, 130))
    highlight = highlight.filter(ImageFilter.GaussianBlur(10))
    image.alpha_composite(highlight)


def _draw_speaker(image: Image.Image, base) -> None:
    _ground_shadow(image, 500, 616, 170, 30, alpha=110, blur=20)
    draw = ImageDraw.Draw(image)

    draw.ellipse([355, 544, 645, 632], fill=(41, 104, 166))
    draw.rectangle([355, 282, 645, 588], fill=(63, 130, 198))
    draw.ellipse([355, 210, 645, 302], fill=(104, 166, 224))
    draw.ellipse([376, 222, 624, 288], fill=(148, 199, 240))
    draw.ellipse([410, 240, 590, 270], fill=(176, 216, 247))

    draw.rectangle([355, 420, 645, 444], fill=(54, 117, 182))
    for y in range(336, 548, 14):
        for x in range(386, 614, 14):
            draw.ellipse([x, y, x + 4, y + 4], fill=(118, 174, 224))

    draw.rounded_rectangle([412, 244, 474, 264], radius=10, fill=(238, 247, 255))
    draw.ellipse([498, 244, 520, 266], fill=(238, 247, 255))
    draw.ellipse([536, 244, 558, 266], fill=(238, 247, 255))
    draw.rounded_rectangle([462, 308, 538, 318], radius=5, fill=(188, 220, 248))

    for offset in (0, 28, 56):
        draw.arc(
            [664 + offset, 380 - offset, 764 + offset, 480 + offset],
            -52,
            52,
            fill=(78, 148, 212),
            width=10,
        )
        draw.arc(
            [236 - offset, 380 - offset, 336 - offset, 480 + offset],
            128,
            232,
            fill=(78, 148, 212),
            width=10,
        )

    highlight = _new_layer()
    hd = ImageDraw.Draw(highlight)
    hd.rounded_rectangle([382, 292, 406, 548], radius=12, fill=(255, 255, 255, 52))
    highlight = highlight.filter(ImageFilter.GaussianBlur(6))
    image.alpha_composite(highlight)


def _draw_engbook(image: Image.Image, base) -> None:
    _ground_shadow(image, 500, 654, 286, 34, alpha=105, blur=24)
    layer = _new_layer()
    draw = ImageDraw.Draw(layer)

    # 便签纸
    draw.rounded_rectangle([640, 236, 792, 388], radius=14, fill=(248, 214, 116))
    draw.rounded_rectangle([668, 262, 770, 362], radius=10, outline=(230, 191, 86), width=3)
    draw.polygon([(704, 512), (760, 482), (784, 526), (728, 556)], fill=(244, 160, 146))

    _draw_book(
        draw,
        (252, 246, 676, 648),
        cover=(248, 241, 224),
        spine=(62, 146, 104),
        title="考研英语",
        subtitle="历年真题（近十年）",
        text_color=(39, 95, 70),
        badge="含答案与解析",
        badge_color=(62, 146, 104),
        badge_text_color=(255, 255, 255),
        title_size=56,
    )

    for index, line_width in enumerate((300, 260)):
        y = 432 + index * 34
        draw.rounded_rectangle([326, y, 326 + line_width, y + 10], radius=5, fill=(222, 212, 188))

    # 红色“解析”印章
    stamp_cx, stamp_cy = 590, 572
    draw.ellipse(
        [stamp_cx - 46, stamp_cy - 46, stamp_cx + 46, stamp_cy + 46],
        outline=(212, 78, 56),
        width=5,
    )
    draw.text(
        (stamp_cx, stamp_cy - 2),
        "解析",
        font=_font(28),
        fill=(212, 78, 56),
        anchor="mm",
    )

    # 铅笔
    draw.line([(714, 608), (856, 534)], fill=(242, 178, 66), width=18)
    draw.line([(720, 606), (850, 538)], fill=(252, 205, 112), width=6)
    draw.polygon([(714, 600), (690, 620), (726, 620)], fill=(236, 198, 154))
    draw.polygon([(700, 611), (690, 620), (712, 620)], fill=(64, 62, 58))
    draw.rounded_rectangle([848, 520, 876, 552], radius=8, fill=(240, 138, 138))

    layer = layer.rotate(-4, resample=Image.BICUBIC, center=(500, 440))
    image.alpha_composite(layer)


def _rim_strings_layer(head_bbox, spacing: int, color) -> Image.Image:
    x0, y0, x1, y1 = head_bbox
    strings = _new_layer()
    sd = ImageDraw.Draw(strings)
    for x in range(int(x0), int(x1) + 1, spacing):
        sd.line([(x, y0), (x, y1)], fill=_rgba(color, 210), width=2)
    for y in range(int(y0), int(y1) + 1, spacing):
        sd.line([(x0, y), (x1, y)], fill=_rgba(color, 210), width=2)
    mask = Image.new("L", (WIDTH, HEIGHT), 0)
    ImageDraw.Draw(mask).ellipse([x0 + 8, y0 + 8, x1 - 8, y1 - 8], fill=255)
    alpha = ImageChops.multiply(strings.getchannel("A"), mask)
    strings.putalpha(alpha)
    return strings


def _draw_badminton(image: Image.Image, base) -> None:
    _ground_shadow(image, 500, 628, 250, 32, alpha=95, blur=24)

    racket = _new_layer()
    head = (390, 78, 610, 386)
    frame_color = (31, 127, 122)
    racket.alpha_composite(_rim_strings_layer(head, 22, (200, 222, 218)))
    draw = ImageDraw.Draw(racket)
    draw.ellipse(head, outline=frame_color, width=18)
    draw.line([(500, 382), (500, 556)], fill=(44, 110, 106), width=12)
    draw.line([(500, 382), (500, 556)], fill=(86, 156, 150), width=4)
    draw.line([(470, 372), (500, 418)], fill=frame_color, width=9)
    draw.line([(530, 372), (500, 418)], fill=frame_color, width=9)

    draw.rounded_rectangle([480, 548, 520, 676], radius=16, fill=(31, 52, 52))
    for y in range(566, 666, 16):
        draw.line([(483, y + 4), (517, y - 6)], fill=(190, 214, 208), width=3)
    draw.rounded_rectangle([474, 670, 526, 690], radius=9, fill=(24, 38, 38))

    racket = racket.rotate(32, resample=Image.BICUBIC, center=(500, 384))
    image.alpha_composite(racket)

    # 羽毛球
    shuttle = _new_layer()
    sd = ImageDraw.Draw(shuttle)
    sd.polygon(
        [(690, 505), (566, 426), (544, 478), (618, 536), (676, 566)],
        fill=(250, 247, 238),
    )
    for i in range(4):
        t = i / 3
        sx = 668 - 104 * t
        sy = 512 - 62 * t
        ex = 618 - 74 * t
        ey = 536 - 58 * t
        sd.line([(sx, sy), (ex, ey)], fill=(210, 202, 188), width=3)
    sd.line([(690, 505), (566, 426), (544, 478), (618, 536)], fill=(220, 212, 198), width=4)
    sd.ellipse([668, 500, 732, 564], fill=(238, 228, 210))
    sd.ellipse([668, 500, 732, 564], outline=(210, 198, 176), width=4)
    sd.arc([684, 514, 716, 548], 190, 40, fill=(208, 194, 170), width=4)
    shuttle = shuttle.rotate(-18, resample=Image.BICUBIC, center=(684, 532))
    image.alpha_composite(shuttle)


def _draw_tennis(image: Image.Image, base) -> None:
    _ground_shadow(image, 500, 634, 280, 32, alpha=95, blur=24)
    racket = _new_layer()
    draw = ImageDraw.Draw(racket)

    head = (352, 74, 648, 426)
    frame_color = (193, 118, 54)
    racket.alpha_composite(_rim_strings_layer(head, 20, (218, 208, 190)))
    draw = ImageDraw.Draw(racket)
    draw.ellipse(head, outline=frame_color, width=20)
    draw.ellipse(
        [head[0] + 12, head[1] + 12, head[2] - 12, head[3] - 12],
        outline=(224, 158, 96),
        width=5,
    )

    draw.line([(500, 420), (500, 572)], fill=(150, 86, 36), width=14)
    draw.line([(500, 420), (500, 572)], fill=(216, 152, 88), width=5)
    draw.line([(462, 408), (500, 452)], fill=frame_color, width=11)
    draw.line([(538, 408), (500, 452)], fill=frame_color, width=11)

    draw.rounded_rectangle([474, 560, 526, 692], radius=18, fill=(60, 42, 30))
    for y in range(580, 682, 18):
        draw.line([(478, y + 5), (522, y - 5)], fill=(204, 184, 160), width=3)
    draw.rounded_rectangle([468, 684, 532, 706], radius=10, fill=(40, 29, 22))

    racket = racket.rotate(30, resample=Image.BICUBIC, center=(500, 384))
    image.alpha_composite(racket)

    # 网球
    _ground_shadow(image, 762, 626, 76, 14, alpha=90, blur=14)
    draw = ImageDraw.Draw(image)
    ball_cx, ball_cy, ball_r = 762, 556, 72
    draw.ellipse(
        [ball_cx - ball_r, ball_cy - ball_r, ball_cx + ball_r, ball_cy + ball_r],
        fill=(214, 228, 74),
    )
    draw.ellipse(
        [ball_cx - ball_r, ball_cy - ball_r, ball_cx + ball_r, ball_cy + ball_r],
        outline=(168, 184, 46),
        width=5,
    )
    draw.arc(
        [ball_cx - ball_r * 1.35, ball_cy - ball_r, ball_cx + ball_r * 0.1, ball_cy + ball_r],
        -55,
        55,
        fill=(250, 252, 232),
        width=6,
    )
    draw.arc(
        [ball_cx - ball_r * 0.1, ball_cy - ball_r, ball_cx + ball_r * 1.35, ball_cy + ball_r],
        125,
        235,
        fill=(250, 252, 232),
        width=6,
    )
    draw.ellipse(
        [ball_cx - 42, ball_cy - 44, ball_cx - 16, ball_cy - 24],
        fill=(238, 246, 154),
    )


def _draw_lamp(image: Image.Image, base) -> None:
    _add_glow(image, (500, 440), 250, (255, 214, 120), 150, 110)
    _ground_shadow(image, 500, 628, 172, 26, alpha=105, blur=18)

    cone = _new_layer()
    cd = ImageDraw.Draw(cone)
    cd.polygon(
        [(360, 405), (640, 405), (758, 628), (242, 628)],
        fill=(255, 223, 140, 95),
    )
    cone = cone.filter(ImageFilter.GaussianBlur(24))
    image.alpha_composite(cone)

    draw = ImageDraw.Draw(image)
    draw.ellipse([385, 580, 615, 646], fill=(84, 88, 86))
    draw.ellipse([385, 570, 615, 622], fill=(122, 128, 125))
    draw.ellipse([430, 583, 570, 606], fill=(160, 166, 162))

    draw.rounded_rectangle([482, 398, 518, 592], radius=16, fill=(90, 96, 93))
    draw.rounded_rectangle([489, 400, 500, 590], radius=6, fill=(146, 152, 148))

    draw.polygon([(388, 205), (612, 205), (690, 420), (310, 420)], fill=(238, 186, 95))
    draw.polygon([(388, 205), (470, 205), (430, 420), (310, 420)], fill=(248, 209, 132))
    draw.polygon([(560, 205), (612, 205), (690, 420), (630, 420)], fill=(214, 158, 70))
    draw.rounded_rectangle([404, 190, 596, 220], radius=14, fill=(214, 158, 70))
    draw.rounded_rectangle([304, 408, 696, 436], radius=14, fill=(214, 158, 70))
    draw.ellipse([430, 405, 570, 456], fill=(255, 242, 194))

    draw.line([(640, 434), (654, 522)], fill=(150, 120, 70), width=5)
    draw.ellipse([646, 516, 662, 532], fill=(150, 120, 70))


def _draw_storage_box(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    width: int,
    height: int,
    body,
    lid,
    label: str,
) -> None:
    draw.rounded_rectangle([x, y, x + width, y + height], radius=26, fill=body)
    draw.rounded_rectangle(
        [x + 16, y + height - 30, x + width - 16, y + height - 10],
        radius=10,
        fill=_mix(body, (0, 0, 0), 0.1),
    )
    draw.rounded_rectangle([x - 14, y - 26, x + width + 14, y + 24], radius=20, fill=lid)
    draw.rounded_rectangle(
        [x + 10, y - 18, x + width - 10, y - 8], radius=5, fill=_mix(lid, (255, 255, 255), 0.22)
    )

    handle_w, handle_h = 118, 28
    hx = x + width / 2 - handle_w / 2
    hy = y + 44
    draw.rounded_rectangle([hx, hy, hx + handle_w, hy + handle_h], radius=14, fill=_mix(body, (0, 0, 0), 0.15))
    draw.rounded_rectangle(
        [hx + 10, hy + 8, hx + handle_w - 10, hy + handle_h - 8],
        radius=7,
        fill=_mix(body, (255, 255, 255), 0.18),
    )

    label_w, label_h = 132, 50
    lx = x + width / 2 - label_w / 2
    ly = y + height - 96
    draw.rounded_rectangle([lx, ly, lx + label_w, ly + label_h], radius=12, fill=(255, 253, 248))
    draw.text(
        (x + width / 2, ly + label_h / 2 - 1),
        label,
        font=_font(24),
        fill=(138, 112, 64),
        anchor="mm",
    )


def _draw_box(image: Image.Image, base) -> None:
    _ground_shadow(image, 500, 646, 310, 34, alpha=105, blur=24)
    draw = ImageDraw.Draw(image)

    _draw_storage_box(draw, 262, 452, 480, 168, (250, 243, 226), (246, 229, 190), "收纳箱 01")
    _draw_storage_box(draw, 320, 310, 380, 142, (247, 224, 168), (250, 235, 198), "收纳箱 02")
    _draw_storage_box(draw, 388, 192, 270, 118, (253, 247, 234), (242, 212, 142), "收纳箱 03")

    draw.rounded_rectangle([430, 198, 452, 220], radius=5, fill=(240, 176, 84))
    draw.rounded_rectangle([460, 198, 482, 220], radius=5, fill=(240, 176, 84))


def _draw_mouse(image: Image.Image, base) -> None:
    _ground_shadow(image, 500, 596, 154, 26, alpha=110, blur=20)
    layer = _new_layer()
    draw = ImageDraw.Draw(layer)

    draw.line(
        [(500, 200), (500, 132), (592, 96), (688, 124)],
        fill=(48, 44, 62),
        width=10,
        joint="curve",
    )

    draw.ellipse([370, 188, 630, 602], fill=(45, 42, 58))
    draw.ellipse([388, 206, 612, 572], fill=(64, 60, 84))
    draw.line([(500, 206), (500, 340)], fill=(30, 28, 40), width=6)
    draw.line([(388, 326), (612, 326)], fill=(30, 28, 40), width=5)

    draw.rounded_rectangle([474, 250, 526, 344], radius=22, fill=(34, 32, 46))
    draw.rounded_rectangle([485, 262, 515, 332], radius=14, fill=(157, 123, 255))
    draw.rounded_rectangle([492, 270, 506, 322], radius=7, fill=(214, 198, 255))

    draw.rounded_rectangle([478, 356, 522, 390], radius=9, fill=(38, 36, 52))
    draw.ellipse([470, 376, 482, 388], fill=(20, 18, 28))
    draw.ellipse([518, 376, 530, 388], fill=(20, 18, 28))

    draw.text((500, 472), "G", font=_font(62), fill=(157, 123, 255), anchor="mm")
    draw.arc([408, 408, 592, 570], 26, 154, fill=(157, 123, 255), width=8)

    layer = layer.rotate(-8, resample=Image.BICUBIC, center=(500, 400))
    image.alpha_composite(layer)


def _draw_band(image: Image.Image, base) -> None:
    _ground_shadow(image, 500, 640, 122, 22, alpha=100, blur=16)
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle([446, 86, 554, 674], radius=54, fill=(42, 58, 88))
    for y in (150, 188, 226, 574, 612, 650):
        draw.ellipse([491, y - 7, 509, y + 7], fill=(27, 39, 62))

    draw.rounded_rectangle([390, 260, 610, 530], radius=110, fill=(22, 28, 40))
    draw.rounded_rectangle([402, 272, 598, 518], radius=98, fill=(14, 18, 27))

    screen_grad = _new_layer()
    gd = ImageDraw.Draw(screen_grad)
    for y in range(290, 502):
        t = (y - 290) / 211
        gd.line([(420, y), (580, y)], fill=_rgba(_mix((52, 132, 232), (28, 190, 178), t)))
    mask = Image.new("L", (WIDTH, HEIGHT), 0)
    ImageDraw.Draw(mask).rounded_rectangle([420, 290, 580, 502], radius=80, fill=255)
    screen_grad.putalpha(mask)
    image.alpha_composite(screen_grad)

    draw = ImageDraw.Draw(image)
    draw.text((500, 344), "09:41", font=_font(46), fill=(255, 255, 255), anchor="mm")

    # 心率图标 + 数值
    draw.ellipse([432, 402, 448, 418], fill=(255, 130, 146))
    draw.ellipse([448, 402, 464, 418], fill=(255, 130, 146))
    draw.polygon([(434, 414), (462, 414), (448, 438)], fill=(255, 130, 146))
    draw.text((472, 419), "72", font=_font(24), fill=(255, 255, 255), anchor="lm")
    draw.text(
        (500, 470),
        "6,280 步",
        font=_font(20, bold=False),
        fill=(226, 244, 246),
        anchor="mm",
    )

    shine = _new_layer()
    sd = ImageDraw.Draw(shine)
    sd.polygon([(452, 294), (492, 294), (432, 498), (408, 498)], fill=(255, 255, 255, 42))
    shine = shine.filter(ImageFilter.GaussianBlur(4))
    image.alpha_composite(shine)

    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle([610, 332, 626, 400], radius=8, fill=(30, 38, 52))


def _draw_kettle(image: Image.Image, base) -> None:
    _ground_shadow(image, 512, 650, 208, 28, alpha=110, blur=20)
    draw = ImageDraw.Draw(image)

    # 手柄
    draw.line(
        [(356, 356), (252, 366), (240, 468), (340, 548)],
        fill=(48, 54, 58),
        width=46,
        joint="curve",
    )
    draw.line(
        [(352, 360), (262, 370), (252, 464), (336, 538)],
        fill=(92, 99, 104),
        width=22,
        joint="curve",
    )

    # 电源底座
    draw.rounded_rectangle([330, 606, 682, 656], radius=24, fill=(52, 57, 62))
    draw.rounded_rectangle([350, 596, 662, 624], radius=14, fill=(78, 84, 90))
    draw.ellipse([592, 622, 610, 640], fill=(104, 224, 170))

    # 壶身
    body_points = [
        (416, 300),
        (574, 300),
        (658, 566),
        (638, 608),
        (362, 608),
        (342, 566),
    ]
    draw.polygon(body_points, fill=(198, 206, 212))
    draw.polygon(
        [(424, 306), (468, 306), (408, 574), (370, 574)],
        fill=(234, 239, 242),
    )
    draw.polygon(
        [(540, 306), (566, 306), (622, 566), (588, 566)],
        fill=(160, 170, 178),
    )
    draw.polygon(
        [(468, 306), (540, 306), (588, 566), (408, 574)],
        fill=(210, 218, 223),
    )
    draw.line([(342, 566), (362, 606)], fill=(140, 150, 158), width=5)
    draw.line([(658, 566), (638, 606)], fill=(140, 150, 158), width=5)

    # 壶嘴
    draw.polygon([(566, 330), (714, 290), (706, 352), (610, 398)], fill=(190, 198, 204))
    draw.polygon([(584, 336), (700, 304), (694, 344), (608, 380)], fill=(226, 232, 236))
    draw.line([(692, 302), (714, 292), (706, 352)], fill=(138, 148, 156), width=5)

    # 壶盖
    draw.ellipse([404, 276, 586, 330], fill=(150, 160, 168))
    draw.ellipse([422, 286, 568, 318], fill=(224, 230, 235))
    draw.rounded_rectangle([478, 246, 522, 286], radius=16, fill=(72, 79, 85))

    # 蒸汽
    steam = _new_layer()
    sd = ImageDraw.Draw(steam)
    for x0 in (462, 502, 542):
        points = []
        for step in range(26):
            yy = 232 - step * 4
            xx = x0 + math.sin(step * 0.55) * 12
            points.append((xx, yy))
        sd.line(points, fill=(247, 251, 252, 200), width=8, joint="curve")
    steam = steam.filter(ImageFilter.GaussianBlur(2))
    image.alpha_composite(steam)


def _draw_earbuds(image: Image.Image, base) -> None:
    _ground_shadow(image, 500, 634, 194, 30, alpha=105, blur=20)
    draw = ImageDraw.Draw(image)

    # 打开的充电盒盖
    draw.rounded_rectangle([350, 210, 650, 468], radius=98, fill=(236, 242, 245))
    draw.rounded_rectangle([370, 232, 630, 448], radius=82, fill=(219, 228, 233))

    # 充电盒主体
    draw.rounded_rectangle([340, 366, 660, 626], radius=88, fill=(250, 252, 253))
    draw.rounded_rectangle([356, 382, 644, 610], radius=76, fill=(238, 243, 246))
    draw.rounded_rectangle([398, 392, 602, 502], radius=52, fill=(198, 209, 215))
    draw.rounded_rectangle([410, 404, 590, 490], radius=44, fill=(172, 185, 192))
    draw.ellipse([491, 574, 509, 592], fill=(96, 204, 168))

    def earbud(cx: int, cy: int, angle: int) -> Image.Image:
        layer = _new_layer()
        d = ImageDraw.Draw(layer)
        d.rounded_rectangle([cx - 19, cy + 24, cx + 19, cy + 146], radius=19, fill=(250, 252, 253))
        d.line([(cx - 8, cy + 52), (cx - 8, cy + 126)], fill=(222, 230, 234), width=5)
        d.ellipse([cx - 6, cy + 64, cx + 6, cy + 76], fill=(176, 188, 195))
        d.ellipse([cx - 44, cy - 42, cx + 44, cy + 48], fill=(252, 253, 254))
        d.ellipse([cx - 25, cy - 18, cx + 5, cy + 18], fill=(207, 217, 223))
        d.ellipse([cx - 17, cy - 10, cx - 3, cy + 10], fill=(150, 162, 170))
        d.arc([cx - 36, cy - 34, cx + 36, cy + 40], 200, 318, fill=(255, 255, 255), width=6)
        return layer.rotate(angle, resample=Image.BICUBIC, center=(cx, cy))

    image.alpha_composite(earbud(420, 356, -14))
    image.alpha_composite(earbud(580, 356, 14))


def _draw_prohibition(image: Image.Image, cx: int, cy: int, radius: int) -> None:
    draw = ImageDraw.Draw(image)
    draw.ellipse(
        [cx - radius, cy - radius, cx + radius, cy + radius],
        fill=(235, 91, 78),
    )
    draw.ellipse(
        [cx - radius, cy - radius, cx + radius, cy + radius],
        outline=(255, 255, 255),
        width=10,
    )
    offset = radius * 0.64
    draw.line(
        [(cx - offset, cy - offset), (cx + offset, cy + offset)],
        fill=(255, 255, 255),
        width=14,
    )


def _stamp_badge(image: Image.Image, text: str, center: tuple[int, int], angle: int = -12) -> None:
    layer = _new_layer()
    draw = ImageDraw.Draw(layer)
    font = _font(30)
    width = _text_width(draw, text, font) + 54
    height = 62
    x, y = center
    draw.rounded_rectangle(
        [x - width / 2, y - height / 2, x + width / 2, y + height / 2],
        radius=16,
        fill=(226, 78, 66),
        outline=(255, 255, 255),
        width=4,
    )
    draw.text((x, y - 2), text, font=font, fill=(255, 255, 255), anchor="mm")
    layer = layer.rotate(angle, resample=Image.BICUBIC, center=center)
    image.alpha_composite(layer)


def _draw_answers(image: Image.Image, base) -> None:
    _ground_shadow(image, 500, 630, 286, 30, alpha=95, blur=22)
    layer = _new_layer()
    draw = ImageDraw.Draw(layer)

    draw.rounded_rectangle([336, 132, 716, 606], radius=18, fill=(244, 237, 225))
    draw.rounded_rectangle([282, 186, 672, 650], radius=18, fill=(255, 253, 247))
    draw.rounded_rectangle([282, 186, 672, 650], outline=(231, 221, 204), width=3)

    draw.rounded_rectangle([318, 218, 636, 272], radius=14, fill=(238, 226, 208))
    draw.text((477, 244), "参考答案", font=_font(31), fill=(92, 70, 48), anchor="mm")

    for index in range(8):
        y = 316 + index * 38
        width = 300 if index % 2 == 0 else 240
        draw.rounded_rectangle([326, y, 326 + width, y + 9], radius=5, fill=(214, 206, 190))
        draw.ellipse([308, y - 4, 322, y + 10], fill=(206, 190, 168))

    for index, label in enumerate(("A", "B", "C", "D")):
        x = 352 + index * 66
        y = 600
        draw.ellipse([x - 16, y - 16, x + 16, y + 16], fill=(246, 237, 222))
        draw.text((x, y - 1), label, font=_font(18), fill=(128, 106, 82), anchor="mm")

    layer = layer.rotate(4, resample=Image.BICUBIC, center=(480, 420))
    image.alpha_composite(layer)

    _draw_prohibition(image, 742, 208, 66)
    _stamp_badge(image, "违规示例", (760, 596), -12)


def _draw_essay(image: Image.Image, base) -> None:
    _ground_shadow(image, 500, 632, 280, 30, alpha=95, blur=22)
    layer = _new_layer()
    draw = ImageDraw.Draw(layer)

    # 螺旋笔记本
    draw.rounded_rectangle([286, 148, 686, 642], radius=26, fill=(255, 252, 245))
    draw.rounded_rectangle([286, 148, 686, 642], outline=(231, 219, 201), width=3)
    draw.rounded_rectangle([286, 148, 340, 642], radius=26, fill=(65, 132, 116))
    draw.rectangle([318, 148, 340, 642], fill=(65, 132, 116))
    for y in range(192, 610, 52):
        cx_line = 468
        draw.ellipse([cx_line - 12, y - 12, cx_line + 12, y + 12], outline=(178, 168, 150), width=5)
        draw.arc(
            [cx_line - 22, y - 24, cx_line + 22, y + 14],
            -90,
            90,
            fill=(150, 140, 122),
            width=5,
        )

    draw.text((510, 250), "作文 / 作业", font=_font(34), fill=(96, 74, 52), anchor="mm")
    for index in range(7):
        y = 320 + index * 40
        width = 260 if index % 2 == 0 else 190
        draw.rounded_rectangle([366, y, 366 + width, y + 9], radius=5, fill=(214, 206, 190))

    layer = layer.rotate(-4, resample=Image.BICUBIC, center=(486, 396))
    image.alpha_composite(layer)

    # 铅笔
    draw = ImageDraw.Draw(image)
    draw.polygon([(716, 556), (836, 430), (872, 462), (752, 588)], fill=(242, 190, 76))
    draw.polygon([(730, 564), (830, 456), (848, 472), (748, 580)], fill=(252, 214, 120))
    draw.polygon([(716, 556), (752, 588), (700, 618)], fill=(238, 204, 162))
    draw.polygon([(712, 580), (700, 618), (730, 602)], fill=(60, 58, 54))
    draw.polygon([(836, 430), (858, 408), (888, 436), (872, 462)], fill=(240, 138, 138))

    _draw_prohibition(image, 742, 208, 66)
    _stamp_badge(image, "违规示例", (760, 596), -12)


def _draw_powerbank(image: Image.Image, base) -> None:
    _ground_shadow(image, 500, 600, 214, 28, alpha=110, blur=20)
    layer = _new_layer()
    draw = ImageDraw.Draw(layer)

    draw.rounded_rectangle([310, 250, 690, 570], radius=48, fill=(38, 58, 90))
    draw.rounded_rectangle([324, 264, 676, 556], radius=40, fill=(64, 92, 134))
    draw.rounded_rectangle([340, 276, 660, 300], radius=12, fill=(92, 124, 170))

    draw.rounded_rectangle([358, 334, 456, 432], radius=26, fill=(230, 242, 255))
    draw.polygon(
        [(416, 350), (388, 390), (408, 390), (398, 424), (430, 380), (410, 380)],
        fill=(247, 178, 48),
    )

    draw.text((570, 358), "20000", font=_font(50), fill=(240, 247, 255), anchor="mm")
    draw.text((570, 408), "mAh", font=_font(28, bold=False), fill=(176, 199, 226), anchor="mm")

    for index in range(4):
        x = 370 + index * 38
        color = (104, 224, 190) if index < 3 else (72, 96, 128)
        draw.rounded_rectangle([x, 476, x + 26, 488], radius=6, fill=color)

    draw.rounded_rectangle([624, 468, 668, 522], radius=10, fill=(30, 44, 66))
    draw.rounded_rectangle([634, 478, 658, 512], radius=6, fill=(16, 26, 40))
    draw.text((404, 516), "USB-C", font=_font(18, bold=False), fill=(140, 170, 206), anchor="mm")

    layer = layer.rotate(-6, resample=Image.BICUBIC, center=(500, 410))
    image.alpha_composite(layer)


def _draw_phonecase(image: Image.Image, base) -> None:
    _ground_shadow(image, 500, 622, 172, 28, alpha=105, blur=20)
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle([338, 146, 662, 622], radius=86, fill=(128, 116, 104))
    draw.rounded_rectangle([352, 160, 648, 608], radius=76, fill=(214, 198, 180))
    draw.rounded_rectangle([378, 186, 622, 582], radius=58, fill=(196, 178, 158))

    for y in range(224, 560, 36):
        for x in range(404, 606, 36):
            draw.ellipse([x, y, x + 6, y + 6], fill=(206, 190, 171))

    draw.rounded_rectangle([384, 188, 504, 316], radius=44, fill=(150, 134, 118))
    draw.rounded_rectangle([394, 198, 494, 306], radius=36, fill=(176, 158, 140))

    for lx, ly, rr in ((426, 240, 27), (462, 282, 20)):
        draw.ellipse([lx - rr, ly - rr, lx + rr, ly + rr], fill=(62, 56, 52))
        draw.ellipse([lx - rr + 8, ly - rr + 8, lx + rr - 8, ly + rr - 8], fill=(35, 44, 52))
        draw.ellipse([lx - 8, ly - 10, lx + 4, ly + 2], fill=(120, 142, 158))

    draw.ellipse([454, 218, 474, 238], fill=(247, 241, 220))

    draw.rounded_rectangle([656, 250, 672, 330], radius=8, fill=(128, 116, 104))
    draw.rounded_rectangle([656, 350, 672, 412], radius=8, fill=(128, 116, 104))
    draw.ellipse([608, 528, 622, 542], fill=(120, 106, 92))


SALE_DRAWERS = {
    "bike": _draw_bike,
    "keyboard": _draw_keyboard,
    "math": _draw_math,
    "basketball": _draw_basketball,
    "speaker": _draw_speaker,
    "engbook": _draw_engbook,
    "badminton": _draw_badminton,
    "lamp": _draw_lamp,
    "tennis": _draw_tennis,
    "box": _draw_box,
    "mouse": _draw_mouse,
    "band": _draw_band,
    "kettle": _draw_kettle,
    "earbuds": _draw_earbuds,
    "answers": _draw_answers,
    "essay": _draw_essay,
    "powerbank": _draw_powerbank,
    "phonecase": _draw_phonecase,
}


def _sale_accent(key: str, base):
    accents = {
        "answers": (196, 96, 84),
        "essay": (192, 100, 88),
        "phonecase": (150, 136, 120),
    }
    return accents.get(key, base)


def _make_sale_cover(key: str, base) -> Image.Image:
    color = _sale_accent(key, base)
    image = _sale_backdrop(color)
    drawer = SALE_DRAWERS.get(key)
    if drawer is not None:
        drawer(image, color)
    return image.convert("RGB")


# ---------------------------------------------------------------------------
# 求购 / 交换：小红书风格默认封面
# ---------------------------------------------------------------------------


def _icon_fridge(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float, primary, accent) -> None:
    w, h = size * 0.62, size * 0.94
    x0, y0 = cx - w / 2, cy - h / 2
    draw.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=w * 0.16, fill=primary)
    draw.line(
        [(x0, y0 + h * 0.36), (x0 + w, y0 + h * 0.36)],
        fill=(255, 255, 255),
        width=max(4, int(size * 0.03)),
    )
    draw.rounded_rectangle(
        [x0 + w * 0.16, y0 + h * 0.15, x0 + w * 0.24, y0 + h * 0.31],
        radius=4,
        fill=(255, 255, 255),
    )
    draw.rounded_rectangle(
        [x0 + w * 0.16, y0 + h * 0.43, x0 + w * 0.24, y0 + h * 0.64],
        radius=4,
        fill=(255, 255, 255),
    )
    draw.ellipse(
        [x0 + w * 0.56, y0 + h * 0.49, x0 + w * 0.8, y0 + h * 0.62],
        fill=accent,
    )


def _icon_helmet(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float, primary, accent) -> None:
    r = size * 0.46
    draw.pieslice([cx - r, cy - r * 0.95, cx + r, cy + r * 0.9], 180, 360, fill=primary)
    draw.rectangle([cx - r * 0.98, cy - r * 0.05, cx + r * 0.98, cy + r * 0.14], fill=primary)
    draw.rounded_rectangle(
        [cx - r * 0.86, cy + r * 0.1, cx + r * 1.18, cy + r * 0.32],
        radius=r * 0.13,
        fill=primary,
    )
    for offset in (-0.36, 0.0, 0.36):
        draw.rounded_rectangle(
            [
                cx + offset * r - r * 0.07,
                cy - r * 0.64,
                cx + offset * r + r * 0.07,
                cy - r * 0.12,
            ],
            radius=r * 0.06,
            fill=accent,
        )
    draw.arc(
        [cx - r * 0.6, cy - r * 0.15, cx + r * 0.6, cy + r * 0.65],
        20,
        160,
        fill=accent,
        width=max(4, int(size * 0.028)),
    )


def _icon_laptop(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float, primary, accent) -> None:
    w, h = size * 0.94, size * 0.58
    x0 = cx - w / 2
    y0 = cy - size * 0.44
    draw.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=size * 0.08, fill=primary)
    draw.rounded_rectangle(
        [x0 + size * 0.055, y0 + size * 0.055, x0 + w - size * 0.055, y0 + h - size * 0.055],
        radius=size * 0.05,
        fill=(255, 255, 255),
    )
    pr = size * 0.17
    center_y = y0 + h / 2
    draw.polygon(
        [
            (cx - pr * 0.55, center_y - pr),
            (cx - pr * 0.55, center_y + pr),
            (cx + pr * 0.9, center_y),
        ],
        fill=primary,
    )
    draw.rounded_rectangle(
        [cx - w * 0.6, y0 + h + size * 0.07, cx + w * 0.6, y0 + h + size * 0.19],
        radius=size * 0.05,
        fill=primary,
    )
    draw.rounded_rectangle(
        [cx - w * 0.58, y0 + h + size * 0.09, cx + w * 0.58, y0 + h + size * 0.11],
        radius=size * 0.01,
        fill=accent,
    )
    draw.ellipse(
        [cx + size * 0.36, y0 - size * 0.06, cx + size * 0.56, y0 + size * 0.14],
        fill=accent,
    )


def _icon_tent(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float, primary, accent) -> None:
    ground_y = cy + size * 0.36
    draw.rounded_rectangle(
        [cx - size * 0.48, ground_y, cx + size * 0.48, ground_y + size * 0.07],
        radius=size * 0.035,
        fill=accent,
    )
    draw.polygon(
        [(cx, cy - size * 0.46), (cx - size * 0.46, ground_y), (cx + size * 0.46, ground_y)],
        fill=primary,
    )
    draw.polygon(
        [(cx, cy - size * 0.12), (cx - size * 0.19, ground_y), (cx + size * 0.19, ground_y)],
        fill=(255, 255, 255),
    )
    draw.line(
        [(cx, cy - size * 0.46), (cx, ground_y)],
        fill=accent,
        width=max(3, int(size * 0.025)),
    )
    draw.ellipse([cx + size * 0.3, cy - size * 0.44, cx + size * 0.42, cy - size * 0.32], fill=accent)


def _icon_succulent(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float, primary, accent) -> None:
    def leaf(cx0: float, cy0: float, w: float, h: float, color) -> None:
        draw.ellipse([cx0 - w / 2, cy0 - h / 2, cx0 + w / 2, cy0 + h / 2], fill=color)

    leaf(cx - size * 0.22, cy - size * 0.02, size * 0.28, size * 0.42, accent)
    leaf(cx + size * 0.22, cy - size * 0.02, size * 0.28, size * 0.42, accent)
    leaf(cx, cy - size * 0.16, size * 0.32, size * 0.56, primary)
    leaf(cx, cy + size * 0.02, size * 0.2, size * 0.28, accent)

    draw.polygon(
        [
            (cx - size * 0.27, cy + size * 0.1),
            (cx + size * 0.27, cy + size * 0.1),
            (cx + size * 0.18, cy + size * 0.42),
            (cx - size * 0.18, cy + size * 0.42),
        ],
        fill=accent,
    )
    draw.rounded_rectangle(
        [cx - size * 0.31, cy + size * 0.06, cx + size * 0.31, cy + size * 0.15],
        radius=size * 0.045,
        fill=accent,
    )


def _icon_chair(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float, primary, accent) -> None:
    draw.rounded_rectangle(
        [cx - size * 0.26, cy - size * 0.46, cx + size * 0.26, cy + size * 0.04],
        radius=size * 0.11,
        fill=primary,
    )
    draw.rounded_rectangle(
        [cx - size * 0.32, cy + size * 0.04, cx + size * 0.32, cy + size * 0.2],
        radius=size * 0.075,
        fill=primary,
    )
    draw.rounded_rectangle(
        [cx - size * 0.05, cy + size * 0.2, cx + size * 0.05, cy + size * 0.36],
        radius=size * 0.02,
        fill=accent,
    )
    for dx, dy in ((-0.3, 0.46), (0.3, 0.46), (-0.18, 0.38), (0.18, 0.38)):
        draw.line(
            [(cx, cy + size * 0.35), (cx + dx * size, cy + dy * size)],
            fill=accent,
            width=max(4, int(size * 0.045)),
        )
    for dx, dy in ((-0.3, 0.48), (0.3, 0.48), (-0.18, 0.4), (0.18, 0.4)):
        draw.ellipse(
            [
                cx + dx * size - size * 0.035,
                cy + dy * size - size * 0.035,
                cx + dx * size + size * 0.035,
                cy + dy * size + size * 0.035,
            ],
            fill=accent,
        )


ICON_DRAWERS = {
    "fridge": _icon_fridge,
    "helmet": _icon_helmet,
    "laptop": _icon_laptop,
    "tent": _icon_tent,
    "succulent": _icon_succulent,
    "chair": _icon_chair,
}


XHS_CONFIGS = {
    "fridge": {
        "category": "求购",
        "index": "WANTED 01",
        "headline": ("求购", "宿舍小冰箱"),
        "note": ("预算 ¥100 内", "能制冷就行"),
        "bubble": "蹲一个好物～",
        "icon": "fridge",
        "bg": ((34, 114, 212), (90, 184, 245)),
        "text": (255, 255, 255),
        "soft_text": (214, 234, 252),
        "highlight": (255, 224, 102),
        "highlight_text": (29, 56, 90),
        "tag_bg": (255, 255, 255),
        "tag_text": (28, 99, 186),
        "icon_color": (34, 112, 194),
        "icon_accent": (255, 206, 92),
        "note_text": (30, 52, 74),
        "note_muted": (104, 122, 142),
        "chip_alpha": 56,
        "chip_text": (255, 255, 255),
        "hashtags": ["#校园闲置", "#求购"],
    },
    "helmet": {
        "category": "求购",
        "index": "WANTED 02",
        "headline": ("求购", "自行车头盔"),
        "note": ("预算 ¥50 内", "通勤骑行用"),
        "bubble": "有没有闲置的～",
        "icon": "helmet",
        "bg": ((214, 238, 88), (247, 211, 92)),
        "text": (37, 52, 22),
        "soft_text": (66, 82, 36),
        "highlight": (255, 255, 255),
        "highlight_text": (37, 52, 22),
        "tag_bg": (255, 255, 255),
        "tag_text": (74, 96, 32),
        "icon_color": (64, 88, 36),
        "icon_accent": (242, 190, 68),
        "note_text": (37, 52, 22),
        "note_muted": (108, 122, 72),
        "chip_alpha": 150,
        "chip_text": (37, 52, 22),
        "hashtags": ["#求购", "#校园闲置"],
    },
    "mathcourse": {
        "category": "求购",
        "index": "WANTED 03",
        "headline": ("求购", "考研数学网课"),
        "note": ("要全程班", "可共享账号"),
        "bubble": "蹲网课！",
        "icon": "laptop",
        "bg": ((88, 74, 232), (157, 142, 255)),
        "text": (255, 255, 255),
        "soft_text": (224, 219, 255),
        "highlight": (255, 224, 102),
        "highlight_text": (48, 37, 126),
        "tag_bg": (255, 255, 255),
        "tag_text": (82, 66, 210),
        "icon_color": (88, 74, 218),
        "icon_accent": (255, 211, 92),
        "note_text": (46, 36, 120),
        "note_muted": (120, 110, 168),
        "chip_alpha": 56,
        "chip_text": (255, 255, 255),
        "hashtags": ["#考研", "#校园闲置"],
    },
    "tent": {
        "category": "交换",
        "index": "SWAP 01",
        "headline": ("交换", "露营帐篷"),
        "note": ("想换插线板", "或护眼台灯"),
        "bubble": "以物易物",
        "icon": "tent",
        "bg": ((250, 124, 88), (255, 182, 112)),
        "text": (63, 30, 14),
        "soft_text": (92, 48, 24),
        "highlight": (255, 247, 214),
        "highlight_text": (63, 30, 14),
        "tag_bg": (255, 255, 255),
        "tag_text": (196, 74, 40),
        "icon_color": (194, 82, 44),
        "icon_accent": (63, 128, 98),
        "note_text": (63, 30, 14),
        "note_muted": (136, 92, 66),
        "chip_alpha": 150,
        "chip_text": (63, 30, 14),
        "hashtags": ["#交换", "#校园闲置"],
    },
    "succulent": {
        "category": "交换",
        "index": "SWAP 02",
        "headline": ("交换", "多肉植物"),
        "note": ("想换小盆栽", "或者书"),
        "bubble": "给生活加点绿",
        "icon": "succulent",
        "bg": ((236, 247, 220), (202, 231, 190)),
        "text": (31, 71, 43),
        "soft_text": (58, 94, 66),
        "highlight": (255, 208, 90),
        "highlight_text": (44, 55, 22),
        "tag_bg": (255, 255, 255),
        "tag_text": (38, 104, 62),
        "icon_color": (44, 116, 68),
        "icon_accent": (224, 128, 100),
        "note_text": (31, 71, 43),
        "note_muted": (104, 126, 104),
        "chip_alpha": 170,
        "chip_text": (31, 71, 43),
        "hashtags": ["#交换", "#校园闲置"],
    },
    "chair": {
        "category": "交换",
        "index": "SWAP 03",
        "headline": ("交换", "人体工学椅"),
        "note": ("想换显示器", "或护眼台灯"),
        "bubble": "换个大件～",
        "icon": "chair",
        "bg": ((242, 210, 176), (218, 168, 126)),
        "text": (56, 34, 18),
        "soft_text": (84, 56, 34),
        "highlight": (255, 246, 220),
        "highlight_text": (56, 34, 18),
        "tag_bg": (255, 255, 255),
        "tag_text": (116, 72, 36),
        "icon_color": (122, 74, 38),
        "icon_accent": (255, 216, 150),
        "note_text": (56, 34, 18),
        "note_muted": (124, 94, 68),
        "chip_alpha": 150,
        "chip_text": (56, 34, 18),
        "hashtags": ["#交换", "#校园闲置"],
    },
}


def _sparkle(draw: ImageDraw.ImageDraw, cx: float, cy: float, radius: float, fill) -> None:
    points = []
    for index in range(8):
        angle = math.pi / 4 * index - math.pi / 2
        rad = radius if index % 2 == 0 else radius * 0.28
        points.append((cx + math.cos(angle) * rad, cy + math.sin(angle) * rad))
    draw.polygon(points, fill=fill)


def _make_xhs_cover(config: dict) -> Image.Image:
    bg_top, bg_bottom = config["bg"]
    image = _vertical_gradient(bg_top, bg_bottom)

    # 背景装饰圆形
    deco = _new_layer()
    dd = ImageDraw.Draw(deco)
    dd.ellipse([700, -180, 1180, 300], fill=(255, 255, 255, 36))
    dd.ellipse([-160, 480, 260, 900], fill=(255, 255, 255, 26))
    dd.ellipse([820, 560, 1030, 770], fill=(255, 255, 255, 22))
    image.alpha_composite(deco)

    # 波点装饰
    dots = _new_layer()
    dot_draw = ImageDraw.Draw(dots)
    dot_alpha = 54 if config["category"] == "求购" and config["text"][0] > 200 else 36
    for gy in range(64, 200, 26):
        for gx in range(588, 958, 26):
            dot_draw.ellipse([gx, gy, gx + 5, gy + 5], fill=(255, 255, 255, dot_alpha))
    image.alpha_composite(dots)

    draw = ImageDraw.Draw(image)
    text_color = config["text"]

    # 顶部标签胶囊
    tag_font = _font(27)
    label_text = f"{config['category']}帖"
    pill_w = _text_width(draw, label_text, tag_font) + 82
    pill_h = 56
    pill_x, pill_y = 66, 54

    pill_shadow = _new_layer()
    psd = ImageDraw.Draw(pill_shadow)
    psd.rounded_rectangle(
        [pill_x, pill_y + 8, pill_x + pill_w, pill_y + pill_h + 8],
        radius=28,
        fill=(0, 0, 0, 48),
    )
    pill_shadow = pill_shadow.filter(ImageFilter.GaussianBlur(10))
    image.alpha_composite(pill_shadow)

    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle(
        [pill_x, pill_y, pill_x + pill_w, pill_y + pill_h],
        radius=28,
        fill=config["tag_bg"],
    )
    dot_color = config["tag_text"]
    draw.ellipse(
        [pill_x + 22, pill_y + 20, pill_x + 38, pill_y + 36], fill=dot_color
    )
    draw.text(
        (pill_x + 52, pill_y + pill_h / 2 - 1),
        label_text,
        font=tag_font,
        fill=config["tag_text"],
        anchor="lm",
    )

    # 右上角编号
    draw.text(
        (934, 82),
        config["index"],
        font=_font(19),
        fill=config["soft_text"],
        anchor="rm",
    )

    # 大标题
    first_line = config["headline"][0]
    second_line = config["headline"][1]
    draw.text((74, 190), first_line, font=_font(70), fill=text_color, anchor="lm")

    second_size = 92 if len(second_line) <= 5 else 82
    second_font = _font(second_size)
    second_width = _text_width(draw, second_line, second_font)
    bar_x0, bar_y0 = 56, 250
    bar_w, bar_h = second_width + 68, 144

    bar_shadow = _new_layer()
    bsd = ImageDraw.Draw(bar_shadow)
    bsd.rounded_rectangle(
        [bar_x0 + 2, bar_y0 + 14, bar_x0 + bar_w + 2, bar_y0 + bar_h + 14],
        radius=30,
        fill=(0, 0, 0, 46),
    )
    bar_shadow = bar_shadow.filter(ImageFilter.GaussianBlur(14))
    image.alpha_composite(bar_shadow)

    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle(
        [bar_x0, bar_y0, bar_x0 + bar_w, bar_y0 + bar_h],
        radius=30,
        fill=config["highlight"],
    )
    draw.text(
        (bar_x0 + bar_w / 2, bar_y0 + bar_h / 2 - 4),
        second_line,
        font=second_font,
        fill=config["highlight_text"],
        anchor="mm",
    )

    # 右侧图标贴纸
    sticker_cx, sticker_cy, sticker_r = 812, 286, 142
    sticker_shadow = _new_layer()
    ssd = ImageDraw.Draw(sticker_shadow)
    ssd.ellipse(
        [
            sticker_cx - sticker_r + 4,
            sticker_cy - sticker_r + 20,
            sticker_cx + sticker_r + 4,
            sticker_cy + sticker_r + 20,
        ],
        fill=(0, 0, 0, 55),
    )
    sticker_shadow = sticker_shadow.filter(ImageFilter.GaussianBlur(18))
    image.alpha_composite(sticker_shadow)

    draw = ImageDraw.Draw(image)
    draw.ellipse(
        [
            sticker_cx - sticker_r,
            sticker_cy - sticker_r,
            sticker_cx + sticker_r,
            sticker_cy + sticker_r,
        ],
        fill=(255, 255, 255),
    )
    ring_color = _mix(config["highlight"], config["icon_color"], 0.18)
    draw.ellipse(
        [
            sticker_cx - sticker_r + 16,
            sticker_cy - sticker_r + 16,
            sticker_cx + sticker_r - 16,
            sticker_cy + sticker_r - 16,
        ],
        outline=ring_color,
        width=4,
    )
    icon_drawer = ICON_DRAWERS[config["icon"]]
    icon_drawer(
        draw,
        sticker_cx,
        sticker_cy + 2,
        176,
        config["icon_color"],
        config.get("icon_accent", (255, 255, 255)),
    )

    # 贴纸气泡
    bubble_text = config["bubble"]
    bubble_font = _font(25)
    bubble_w = _text_width(draw, bubble_text, bubble_font) + 50
    bubble_h = 54
    bubble_cx, bubble_cy = 812, 476
    bubble_layer = _new_layer()
    bd = ImageDraw.Draw(bubble_layer)
    bd.rounded_rectangle(
        [
            bubble_cx - bubble_w / 2,
            bubble_cy - bubble_h / 2,
            bubble_cx + bubble_w / 2,
            bubble_cy + bubble_h / 2,
        ],
        radius=27,
        fill=(255, 255, 255),
    )
    bd.text(
        (bubble_cx, bubble_cy - 1),
        bubble_text,
        font=bubble_font,
        fill=config["tag_text"],
        anchor="mm",
    )
    bubble_layer = bubble_layer.rotate(
        4, resample=Image.BICUBIC, center=(bubble_cx, bubble_cy)
    )
    image.alpha_composite(bubble_layer)

    # 左下方信息便签卡
    card_layer = _new_layer()
    cd = ImageDraw.Draw(card_layer)
    cx0, cy0, cx1, cy1 = 66, 478, 520, 650
    cd.rounded_rectangle([cx0, cy0, cx1, cy1], radius=28, fill=(255, 255, 255))
    cd.rounded_rectangle(
        [cx0 + 150, cy0 - 16, cx0 + 300, cy0 + 20],
        radius=9,
        fill=_mix(config["highlight"], (255, 255, 255), 0.08),
    )
    cd.rounded_rectangle(
        [cx0 + 28, cy0 + 48, cx0 + 40, cy1 - 44],
        radius=6,
        fill=config["icon_color"],
    )
    cd.text(
        (cx0 + 64, cy0 + 68),
        config["note"][0],
        font=_font(36),
        fill=config["note_text"],
        anchor="lm",
    )
    cd.text(
        (cx0 + 64, cy0 + 124),
        config["note"][1],
        font=_font(26, bold=False),
        fill=config["note_muted"],
        anchor="lm",
    )
    check_x, check_y = cx1 - 66, cy0 + 56
    cd.ellipse(
        [check_x - 22, check_y - 22, check_x + 22, check_y + 22],
        fill=_mix(config["icon_color"], (255, 255, 255), 0.82),
    )
    cd.line(
        [
            (check_x - 9, check_y),
            (check_x - 2, check_y + 8),
            (check_x + 11, check_y - 8),
        ],
        fill=config["icon_color"],
        width=5,
        joint="curve",
    )
    card_layer = card_layer.rotate(
        -2.5, resample=Image.BICUBIC, center=((cx0 + cx1) / 2, (cy0 + cy1) / 2)
    )
    image.alpha_composite(card_layer)

    # 手绘星星
    star_layer = _new_layer()
    std = ImageDraw.Draw(star_layer)
    highlight = config["highlight"]
    _sparkle(std, 628, 128, 28, _rgba(highlight, 235))
    _sparkle(std, 920, 558, 22, _rgba(highlight, 220))
    _sparkle(std, 590, 664, 16, _rgba(highlight, 190))
    star_layer = star_layer.filter(ImageFilter.GaussianBlur(0.4))
    image.alpha_composite(star_layer)

    # 底部标签
    chips = config.get("hashtags", [])
    chip_font = _font(21)
    chip_layer = _new_layer()
    chip_draw = ImageDraw.Draw(chip_layer)
    text_layer = _new_layer()
    text_draw = ImageDraw.Draw(text_layer)
    x_right = 934
    for tag in reversed(chips):
        width = _text_width(draw, tag, chip_font) + 30
        x0 = x_right - width
        chip_draw.rounded_rectangle(
            [x0, 672, x_right, 708],
            radius=18,
            fill=(255, 255, 255, config["chip_alpha"]),
        )
        text_draw.text(
            (x0 + width / 2, 690),
            tag,
            font=chip_font,
            fill=config["chip_text"],
            anchor="mm",
        )
        x_right = x0 - 10
    image.alpha_composite(chip_layer)
    image.alpha_composite(text_layer)

    # 品牌落款
    draw = ImageDraw.Draw(image)
    mark_x, mark_y, mark_size = 66, 676, 34
    draw.rounded_rectangle(
        [mark_x, mark_y, mark_x + mark_size, mark_y + mark_size],
        radius=10,
        fill=highlight,
    )
    mark_char_color = config["highlight_text"]
    draw.text(
        (mark_x + mark_size / 2, mark_y + mark_size / 2 - 1),
        "闲",
        font=_font(19),
        fill=mark_char_color,
        anchor="mm",
    )
    draw.text(
        (mark_x + mark_size + 12, mark_y + mark_size / 2 - 1),
        "校园闲置集市",
        font=_font(20),
        fill=config["soft_text"],
        anchor="lm",
    )

    return image.convert("RGB")


def _fallback_xhs_config(title: str, subtitle: str, color, item_type: int) -> dict:
    category = "求购" if item_type == 2 else "交换"
    cleaned = title.split("：", 1)[-1]
    half = max(1, len(cleaned) // 2)
    bg_top = _mix(color, (255, 255, 255), 0.18)
    bg_bottom = _mix(color, (255, 255, 255), 0.42)
    return {
        "category": category,
        "index": f"{category} POST",
        "headline": (category, cleaned),
        "note": (subtitle or "校园闲置", "欢迎来聊～"),
        "bubble": "以物易物" if item_type == 3 else "蹲一个好物～",
        "icon": "tent" if item_type == 3 else "laptop",
        "bg": (bg_top, bg_bottom),
        "text": (255, 255, 255),
        "soft_text": (240, 248, 245),
        "highlight": (255, 225, 110),
        "highlight_text": (42, 44, 30),
        "tag_bg": (255, 255, 255),
        "tag_text": bg_top,
        "icon_color": bg_top,
        "icon_accent": (255, 210, 110),
        "note_text": (36, 52, 46),
        "note_muted": (108, 122, 116),
        "chip_alpha": 60,
        "chip_text": (255, 255, 255),
        "hashtags": [f"#{category}", "#校园闲置"],
    }


def make_demo_cover(
    key: str,
    title: str,
    subtitle: str,
    color,
    item_type: int,
    path: Path,
) -> None:
    """按商品类型生成对应的演示封面图片。"""
    if item_type == 1:
        image = _make_sale_cover(key, color)
    else:
        config = XHS_CONFIGS.get(key)
        if config is None:
            config = _fallback_xhs_config(title, subtitle, color, item_type)
        image = _make_xhs_cover(config)
    image.save(path, "JPEG", quality=90, optimize=True)


def regenerate_all(output_dir: Path | None = None) -> int:
    """仅重新生成演示封面文件（不修改数据库）。"""
    tools_dir = Path(__file__).resolve().parent
    if str(tools_dir) not in sys.path:
        sys.path.insert(0, str(tools_dir))
    from seed_demo import ITEMS  # noqa: PLC0415

    target_dir = output_dir or (
        Path(__file__).resolve().parents[1] / "backend" / "static" / "uploads"
    )
    target_dir.mkdir(parents=True, exist_ok=True)
    for spec in ITEMS:
        key, _, title, _, item_type, _, color, subtitle, *_ = spec
        make_demo_cover(key, title, subtitle, color, item_type, target_dir / f"demo_{key}.jpg")
    return len(ITEMS)


if __name__ == "__main__":
    count = regenerate_all()
    print(f"已重新生成 {count} 张演示封面。")
