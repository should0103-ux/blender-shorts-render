"""Render a contiguous frame range from ant_yogurt.blend with Eevee."""
import bpy,sys,os
a=sys.argv[sys.argv.index("--")+1:]
out,f0,f1,samples=a[0],int(a[1]),int(a[2]),int(a[3])
S=bpy.context.scene
S.render.engine="BLENDER_EEVEE"; S.eevee.taa_render_samples=min(samples,8)
S.render.resolution_x=720; S.render.resolution_y=1280; S.render.resolution_percentage=100
S.render.image_settings.file_format="PNG"; S.render.image_settings.color_mode="RGBA"
os.makedirs(out,exist_ok=True)
for f in range(f0,f1+1):
 p=os.path.join(out,"f%05d.png"%f)
 if os.path.exists(p): continue
 S.frame_set(f); S.render.filepath=p
 bpy.ops.render.render(write_still=True)
 print("FRAME",f,flush=True)

# Pipeline trigger commit: rebuild and render the first-reference short.
