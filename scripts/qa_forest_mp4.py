"""Independent acceptance checks for the rendered 5-second forest MP4."""
import json, subprocess, sys
p=sys.argv[1]
raw=subprocess.check_output(["ffprobe","-v","error","-count_frames","-select_streams","v:0","-show_entries","stream=width,height,r_frame_rate,nb_read_frames","-show_entries","format=duration","-of","json",p],text=True)
d=json.loads(raw); s=d["streams"][0]; duration=float(d["format"]["duration"])
assert (s["width"],s["height"])==(512,910),s
assert s["r_frame_rate"]=="30/1",s
assert int(s["nb_read_frames"])==150,s
assert 4.95<=duration<=5.05,duration
# Check that the animation is not a single repeated still.
md5=subprocess.check_output(["ffmpeg","-v","error","-i",p,"-f","framemd5","-"],text=True)
hashes=[line.split(",")[-1].strip() for line in md5.splitlines() if line and not line.startswith("#")]
assert len(set(hashes))>=100, f"Too few unique frames: {len(set(hashes))}"
print("FOREST_MP4_QA_PASS",json.dumps({"width":s["width"],"height":s["height"],"fps":s["r_frame_rate"],"frames":int(s["nb_read_frames"]),"duration":duration,"unique_frames":len(set(hashes))}))
