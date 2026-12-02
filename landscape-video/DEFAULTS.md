# Permanent video-generation defaults

These defaults apply to future landscape shorts in this repository unless the user changes them.

- **Generation provider:** HeyGen only (HeyGen Video 1).
- **Duration:** 12–18 seconds. Default target: 15 seconds.
- **Orientation:** 9:16 vertical.
- **Resolution:** 1080p where available.
- **Prompt enhancement:** ultraquality where supported.
- **Visual styles:** combine Mist & Ruins and Stormfield as described in `README.md` and the prompt files.
- **Reference videos:** HeyGen workspace asset IDs:
  - Mist / countryside reference: `8b29eeaf2d7645bb90ba215052a2e99f`
  - Storm / field reference: `5edd2dde122a43e085fe90e0169a373c`
- **Preferred soundtrack:** user-supplied audio asset `e757f4c5cd894ef295f392440bb71a99` (MP3, about 20.34 seconds). Use this as the soundtrack reference for every HeyGen generation, trimming or fitting to the selected video duration where the provider supports it.
- **Audio constraint:** no unrelated generated music, no narration, no lyrics. The user's soundtrack is the preferred recurring sound.

## Important implementation note

The HeyGen reference-audio input is a generation reference, not a guarantee that the exact MP3 waveform will be embedded unchanged in the finished MP4. For exact soundtrack reuse, the finished video must receive a post-generation audio replacement/mix using the original MP3. Keep the original user-uploaded MP3 available as a source asset; do not replace it with generated audio.

The asset IDs above are private to the connected HeyGen workspace and may not work in a different workspace. Never put API keys or other credentials in this repository.

## Publishing destination

- Upload-Post profile: `default`
- Facebook Page: `should clips`
- Facebook Page ID: `1456461407547548`
- Default publishing intent: publish the finished short to this Facebook Page when the user explicitly requests publication. Do not publish a pending or unreviewed render.
