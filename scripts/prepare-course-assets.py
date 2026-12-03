"""Crop the transparent Blender outputs and encode small WebP textures."""
from pathlib import Path
from PIL import Image
base=Path(__file__).resolve().parents[1]/'xiaotie-studio/course/assets'
for tag in ('pet-rest','pet-happy','pet-sleep'):
    src=base/(tag+'.png')
    image=Image.open(src).convert('RGBA')

    mask=image
    image=image.crop(mask.getbbox())
    image.thumbnail((240,275),Image.Resampling.LANCZOS)
    image.save(base/(tag+'.webp'),format='WEBP',quality=94,method=6)
