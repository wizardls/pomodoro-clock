#!/usr/bin/env python3
"""创建番茄时钟应用所需的图标文件"""

try:
    from PIL import Image, ImageDraw
except ImportError:
    print("需要安装PIL库，请运行: pip install Pillow")
    exit(1)

def create_icon(size, output_path):
    """创建一个番茄图标的PNG文件"""
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 番茄颜色
    tomato_color = (255, 107, 107)
    stem_color = (76, 175, 80)

    # 计算圆形位置和大小
    margin = size // 8
    x1, y1 = margin, margin + size // 12
    x2, y2 = size - margin, size - margin + size // 12

    # 画番茄主体（圆形）
    draw.ellipse([x1, y1, x2, y2], fill=tomato_color)

    # 画叶子/茎
    stem_y = y1 - size // 20
    stem_points = [
        (size // 2, stem_y - size // 8),
        (size // 2 - size // 8, stem_y),
        (size // 2 + size // 8, stem_y),
    ]
    draw.polygon(stem_points, fill=stem_color)

    # 保存
    img.save(output_path)
    print(f"已创建: {output_path}")

def create_tray_icon(size, output_path):
    """创建托盘图标（简化版）"""
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    tomato_color = (255, 107, 107)

    margin = size // 8
    x1, y1 = margin, margin + size // 12
    x2, y2 = size - margin, size - margin + size // 12

    draw.ellipse([x1, y1, x2, y2], fill=tomato_color)

    img.save(output_path)
    print(f"已创建: {output_path}")

if __name__ == '__main__':
    import os

    assets_dir = 'assets'
    os.makedirs(assets_dir, exist_ok=True)

    # 创建各种尺寸的图标
    create_icon(256, f'{assets_dir}/icon.png')
    create_tray_icon(16, f'{assets_dir}/tray-icon.png')

    print("\n图标创建完成！")
