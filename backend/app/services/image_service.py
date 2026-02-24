import os
import uuid
from pathlib import Path
from typing import List
from fastapi import UploadFile
from PIL import Image
from app.config import settings


class ImageService:
    """图片处理服务"""

    def __init__(self):
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    async def save_image(self, file: UploadFile) -> str:
        """
        保存上传的图片
        返回相对路径
        """
        # 生成唯一文件名
        ext = Path(file.filename).suffix.lower()
        if ext not in settings.ALLOWED_EXTENSIONS:
            raise ValueError(f"不支持的文件格式: {ext}")

        filename = f"{uuid.uuid4()}{ext}"
        file_path = self.upload_dir / filename

        # 保存文件
        content = await file.read()
        with open(file_path, 'wb') as f:
            f.write(content)

        # 压缩图片（可选）
        self._compress_image(file_path)

        return str(filename)

    async def save_images(self, files: List[UploadFile]) -> List[str]:
        """批量保存图片"""
        paths = []
        for file in files:
            path = await self.save_image(file)
            paths.append(path)
        return paths

    def _compress_image(self, file_path: Path, max_size: int = 1920):
        """压缩图片"""
        try:
            img = Image.open(file_path)
            if img.width > max_size or img.height > max_size:
                img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
                img.save(file_path, optimize=True, quality=85)
        except Exception as e:
            print(f"图片压缩失败: {str(e)}")

    def get_full_path(self, relative_path: str) -> Path:
        """获取图片完整路径"""
        return self.upload_dir / relative_path

    def delete_image(self, relative_path: str):
        """删除图片"""
        try:
            file_path = self.get_full_path(relative_path)
            if file_path.exists():
                file_path.unlink()
        except Exception as e:
            print(f"删除图片失败: {str(e)}")


# 创建全局实例
image_service = ImageService()
