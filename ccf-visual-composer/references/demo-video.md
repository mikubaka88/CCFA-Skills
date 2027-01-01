# Research demo videos

Deliver the requested playable movie. For wording, a voiceover script or a storyboard alone, stop at the writer's text. For a prototype or a video dataset, route by the actual task. A presentation edit preserves the supplied project and authorized source clips.

## Choose the honest demonstration

- For a working system, follow one concrete input through the operation and its visible outcome. Use a real authorized capture or record just the relevant local app region. Show the decisive action at ordinary speed when timing matters. Label cuts, replay, accelerated footage or offline steps where they affect interpretation. Inspect all visible content for private paths, accounts, notifications, unreleased inputs and identifying metadata before use.
- For paper results with no interface, produce a clearly identified result walkthrough. Reuse the actual figure and animate the measured sequence, layer reveal or comparison. If the user specifically requires live interaction, name the missing footage or runnable input. Do not substitute a fake UI, fabricated log, invented success or a playback labeled as real time. A method-only explanation can show the supported operation with existing assets. Keep a simulation visibly identified.
- Preserve units, protocol, sample identity, group colors and timing across the paper, poster and film. Never animate interpolation as extra measurements. A comparison needs the same crop, scale and time basis on both sides. Keep the source plot visible long enough to read. A new conceptual illustration alone follows the GPT Image workflow.

## Direct the viewer's attention

Open on the phenomenon or output that raises a question. Keep an object, selection or data series in view as the explanation changes. Use motion to follow the action, then hold the outcome. A cut fits a change of question. One motivated zoom fits an otherwise unreadable control. Show context first and keep important labels visible, especially axes and units. Prefer the full chart to a crop that loses the reference. End when viewers can see what changed and under which condition. Avoid stock intros, typewriter captions, permanent camera drift, decorative transitions and generic promises.

Use the audience's language, the actual output aspect ratio, readable type and short timed captions clear of the action. Use silent delivery for a silent request or when no audio is intended. Reuse authorized narration only within the requested scope. Keep speech synchronized and check the result muted as well.

## Local assembly

Use an existing editor or the [offline renderer](../resources/presentation/demo_video.py) with Python, Pillow, FFmpeg with libx264 and ffprobe. Its default is silent 1920 × 1080 at 30 fps. It takes local PNG, JPEG, WebP, MP4, MOV, WebM and MKV sources, fits each frame without cropping, and reserves a caption strip outside the content. Ask for the target aspect and duration only if they cannot be inferred and change delivery. Reference assets from the current timeline's directory.

```json
{
  "size":[1920,1080], "fps":30,
  "shots":[
    {"asset":"capture.mp4","start":2.1,"seconds":5,"caption":"Select a query and keep its reference visible."},
    {"asset":"response.mp4","seconds":6.5,"focus":[0.58,0.44,1.18]},
    {"asset":"comparison.png","seconds":4.5,"title":"Results on the held-out split","caption":"Read each metric on its own scale."}
  ]
}
```

```bash
python <visual>/resources/presentation/demo_video.py film.json demo.mp4 --font /path/to/local-caption-font.ttf
```

Use `start` in source seconds, `seconds` per shot, and optional `focus` as normalized x, y and ending zoom. Use `--font` with an actual installed font covering all caption characters. Clip audio is omitted. A top-level `narration` path adds an explicitly selected local audio track matching the film's duration. For data animations, a Python iterator can stream actual RGB frames to `encode` directly as in [the numerical study](../resources/presentation/motion_study.py). Keep that source with the data. Never stretch a still into a claim of recorded behavior.

The helper checks H.264, yuv420p, dimensions, frame count, frame rate, duration, expected tracks and complete decode before replacing the destination. Also inspect the first and final frames, representative moments within each shot and both sides of every cut, then play the export at normal speed. Check caption timing, scientific continuity, legibility, lag and identity exposure. Report what was inspected. Retain the current reusable timeline/source, original inputs and requested exports. Stream or reuse temporary frames instead of creating a directory of numbered screenshots.
