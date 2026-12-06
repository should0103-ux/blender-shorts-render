#!/usr/bin/env python3
"""Compose a labelled contact sheet from Blender-rendered asset previews."""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

report_path=Path(sys.argv[1])
preview_dir=Path(sys.argv[2])
output_path=Path(sys.argv[3])
report=json.loads(report_path.read_text(encoding="utf-8"))
items=[x for x in report.get("results",[]) if x.get("status")=="imported" and x.get("preview")]
if not items:
    raise SystemExit("No successful Blender previews to compose")
cols=3
cell_w,cell_h=480,430
rows=(len(items)+cols-1)//cols
header_h=110
canvas=Image.new("RGB",(cols*cell_w,header_h+rows*cell_h),(24,29,37))
draw=ImageDraw.Draw(canvas)
font=ImageFont.load_default()
draw.text((24,18),"DOG THAT LEARNED TO WALK UPRIGHT — BLENDER ASSET IMPORT",font=font,fill=(245,247,250))
draw.text((24,46),f"Blender {report.get('blender_version','unknown')}  |  Imported assets: {len(items)}  |  Render engine: {report.get('render_engine','unknown')}",font=font,fill=(185,198,212))
draw.text((24,72),"Preview renders are actual Blender imports; candidates are not final-approved until visual review.",font=font,fill=(255,210,120))
for i,item in enumerate(items):
    x=(i%cols)*cell_w
    y=header_h+(i//cols)*cell_h
    path=preview_dir/item["preview"]
    if path.exists():
        im=Image.open(path).convert("RGB")
        im.thumbnail((cell_w-24,cell_h-100))
        canvas.paste(im,(x+12,y+10))
    else:
        draw.text((x+16,y+24),"Preview missing",font=font,fill=(255,100,100))
    name=item["file"]
    details=f"{item.get('triangles',0):,} tris | {item.get('mesh_objects',0)} mesh(es) | {item.get('armatures',0)} armature(s)"
    draw.text((x+14,y+cell_h-68),name[:58],font=font,fill=(245,247,250))
    draw.text((x+14,y+cell_h-44),details,font=font,fill=(185,198,212))
canvas.save(output_path)
print(f"CONTACT_SHEET {output_path} {canvas.size}")
