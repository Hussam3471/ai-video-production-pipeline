# Reusable pre-rendered clips (not included)

Four "retired" shots reuse the same clip in every episode instead of being regenerated.
They are not committed (binary video). Place your own clips here with these names:

| Shot | Expected file |
| --- | --- |
| `2a` | `2a retired video.mp4` |
| `2c` | `2c retired video.mp4` |
| `2e` | `2e retired video.mp4` |
| `12a` | `12a retired video.mp4` |

1280×720 is fine — `assemble_episode.py` upscales them to 1920×1080 with Lanczos + AMD CAS
sharpening so they match the native 1080p Flow clips.

For a quick smoke test you can generate test-pattern stand-ins:

```bash
python scripts/make_demo_episode.py demo-episode --short --with-pre-videos
```
