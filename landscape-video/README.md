# Cinematic Landscape Shorts Pipeline

A reusable production pipeline for original 15–30 second vertical environmental videos inspired by two user-provided visual references. It does **not** copy their exact frames, footage, or soundtrack.

## Target looks

- **Mist & Ruins:** misty tree-lined countryside, wet stone paths and steps, railway through green hills, distant stone monument, layered storm clouds.
- **Stormfield:** deep teal storm front over green fields, wind moving crops and trees, occasional airborne leaves/debris, muddy path, dramatic cloud movement.

Both looks share a naturalistic cinematic treatment: restrained teal-green grade, deep but readable shadows, atmospheric depth, realistic wind and cloud movement, slow motivated camera motion.

## Output

- 9:16 vertical
- 1080 × 1920
- 30 fps
- 15–30 seconds (the assembly script checks the final duration)
- H.264 MP4, AAC audio, 48 kHz stereo
- Original generated/created ambience; never reuse the reference soundtrack

## Workflow

1. Generate original footage with a video model that supports reference-video guidance. The two source clips have already been imported into the connected HeyGen workspace:
   - Style A reference asset: `8b29eeaf2d7645bb90ba215052a2e99f`
   - Style B reference asset: `5edd2dde122a43e085fe90e0169a373c`
2. For a new production, choose one look or combine both. Use the matching reference asset(s) as visual guidance only.
3. Generate 2–4 coherent shots. Keep the prompt's camera path, weather, landscape palette and physical motion consistent. Generate without copied soundtrack; sound is built separately.
4. Download the generated MP4 clips into a working folder.
5. Assemble them with `python assemble.py --style mixed --output final.mp4 shot1.mp4 shot2.mp4 shot3.mp4`.
6. Inspect the output at full size and listen before publishing.

## Assembly

Requires Python 3.10+ and FFmpeg/ffprobe on PATH.

```bash
python assemble.py --help
python assemble.py --style mist --output final.mp4 clips/mist-01.mp4 clips/steps-02.mp4 clips/ruins-03.mp4
python assemble.py --style storm --output final.mp4 clips/field-01.mp4 clips/trees-02.mp4
python assemble.py --style mixed --output final.mp4 clips/mist-01.mp4 clips/storm-02.mp4 clips/path-03.mp4
```

The assembler center-crops consistently to 9:16, conforms frame rate, applies a restrained look-specific grade, crossfades shots, and creates an original wind/low-rumble ambience bed. It does not invent missing footage or stretch the timeline to hit a duration.

## Generation prompts

See `prompts/mist-and-ruins.txt` and `prompts/stormfield.txt`. Treat these as starting prompts, then customize the location and shot action for each new video.

## Important limits

- Video generation may consume HeyGen/provider credits. Do not launch a generation batch without checking the current quote/credit cost and getting the user's approval.
- The imported reference assets are workspace-specific; they are not public URLs or portable API credentials.
- The current implementation provides reusable prompts and an offline assembly stage. A hands-off remote generation queue requires an API credential stored as a server secret and a provider endpoint/model that supports video generation. Never commit API keys to this repository.
- Generated clips can differ in visual continuity. Review subject consistency, motion, and transitions before delivery.
