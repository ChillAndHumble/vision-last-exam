You are given **6 silent 10.0-second conductor-only video clips** (`/workspace/video_01.mp4` through `/workspace/video_06.mp4`, each standardized to `896x350`, `30 fps`, exact `300` frames, `0` audio streams) and **6 shuffled native orchestral audio recordings** (`/workspace/audio_A.wav` through `/workspace/audio_F.wav`, each exact `10.000 s`, `44.1 kHz` mono 16-bit PCM WAV).

All 6 excerpts come from a single live symphony concert performed by the same orchestra and the same conductor under the same dark-hall camera framing, cropped strictly above the foreground musicians so zero instruments, bows, music stands, subtitles, or watermarks are visible. Unlike percussive mechanical sync tasks, orchestral conducting exhibits **anticipatory preparation beats**, variable **ensemble response lag** behind the conductor's baton *ictus*, expressive **rubato**, and independent left-hand phrasing/dynamic cues — so global loudness or naive motion-vs-RMS cross-correlation will not identify the true pairing.

Determine the exact 1-to-1 bijection mapping each silent conductor video (`video_01`..`video_06`) to its true native orchestral audio recording (`audio_A`..`audio_F`).

Write `/workspace/answer.json` with the exact JSON schema below (illustrative placeholder example only; not ground truth):

```json
{
  "mapping": {
    "video_01": "<audio_A..audio_F>",
    "video_02": "<audio_A..audio_F>",
    "video_03": "<audio_A..audio_F>",
    "video_04": "<audio_A..audio_F>",
    "video_05": "<audio_A..audio_F>",
    "video_06": "<audio_A..audio_F>"
  }
}
```

Requirements:

- Output must be valid strict UTF-8 JSON with a single top-level key `"mapping"` containing a JSON object (no extra top-level keys, no duplicate keys, no `NaN`/`Infinity` constants, no whitespace-stripped key collisions, and no unpaired surrogates).
- `"mapping"` must contain exactly the 6 keys `"video_01"` through `"video_06"` (no missing or extra keys).
- Each value must be a string naming one of `"audio_A"` through `"audio_F"` (an optional trailing `.wav` suffix is accepted and stripped before comparison), forming a valid bijection (each audio track used exactly once).
- **Reward = 1** if all **6/6** pairs match ground truth; **0** otherwise. Uniform random-guess chance is `1 / 6! = 0.139%`.
