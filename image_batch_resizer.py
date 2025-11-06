"""图片批量缩放工具。

使用 tkinter 让用户选择一个包含图片的文件夹，将其中的所有图片缩放为
1080x1440 的尺寸，并输出到所选目录下的 output 子文件夹中。
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

# tkinter 仅在需要选择目录时才会被导入，避免在没有图形界面的环境中出错。
try:
    from tkinter import Tk, filedialog
except Exception as exc:  # pragma: no cover - 在无 GUI 环境下跳过导入
    raise RuntimeError("无法导入 tkinter，请在支持 GUI 的环境中运行该脚本。") from exc

from PIL import Image

# 目标分辨率常量，便于后续修改。
TARGET_SIZE = (1080, 1440)

# 支持的图片扩展名集合。
SUPPORTED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".bmp",
    ".gif",
    ".tiff",
    ".webp",
}


def select_folder() -> Path | None:
    """弹出目录选择对话框并返回用户选择的路径。"""
    root = Tk()
    # 隐藏主窗口，只显示目录选择对话框。
    root.withdraw()
    # 将对话框置顶，便于用户寻找。
    root.attributes("-topmost", True)
    folder = filedialog.askdirectory(title="请选择包含图片的文件夹")
    root.destroy()
    if not folder:
        return None
    return Path(folder)


def iter_image_files(folder: Path) -> Iterable[Path]:
    """遍历文件夹中的所有图片文件。"""
    for path in folder.iterdir():
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            yield path


def ensure_mode(image: Image.Image, suffix: str) -> Image.Image:
    """根据文件后缀调整图像模式，避免保存时出错。"""
    suffix = suffix.lower()
    if suffix in {".jpg", ".jpeg"} and image.mode not in {"RGB", "L"}:
        return image.convert("RGB")
    if suffix == ".png" and image.mode == "P":
        return image.convert("RGBA")
    if suffix == ".webp" and image.mode == "P":
        return image.convert("RGBA")
    return image


def resize_image(src_path: Path, dst_path: Path) -> None:
    """将单张图片缩放到目标尺寸并保存到指定路径。"""
    with Image.open(src_path) as img:
        # 选择高级插值算法保证图片质量。
        resample = getattr(Image, "Resampling", Image).LANCZOS
        resized = img.resize(TARGET_SIZE, resample=resample)
        resized = ensure_mode(resized, src_path.suffix)
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        # 根据 Pillow 的格式信息保存图片，保持文件名不变。
        save_format = img.format or src_path.suffix.lstrip(".").upper()
        resized.save(dst_path, format=save_format)


def main() -> None:
    """脚本入口，执行批量缩放流程。"""
    folder = select_folder()
    if folder is None:
        print("未选择文件夹，程序已退出。")
        return

    output_folder = folder / "output"
    processed = 0

    for image_path in iter_image_files(folder):
        target_path = output_folder / image_path.name
        try:
            resize_image(image_path, target_path)
        except Exception as error:  # pragma: no cover - 记录异常信息
            print(f"处理 {image_path.name} 时出错：{error}")
        else:
            processed += 1
            print(f"已完成：{image_path.name}")

    if processed:
        print(f"处理完成，共缩放 {processed} 张图片。输出目录：{output_folder}")
    else:
        print("未在所选文件夹中找到支持的图片文件。")


if __name__ == "__main__":
    main()
