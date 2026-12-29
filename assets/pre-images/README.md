# Reference & series images

## Included

| File | Purpose |
| --- | --- |
| `ref_hashem.jpeg` | Character turnaround sheet for the boy protagonist (tagged into PRIMARY image batches only). |
| `ref_laila.jpg` | Character turnaround sheet for the girl protagonist (tagged into PRIMARY image batches only). |
| `ref_hover_pod.png` | Vehicle reference for the hover-pod flight shots (`3a`, `7b`, `9b`). |

These are original AI-generated reference sheets created for this series (each < 2 MB).

## Not included (supply your own)

The series' reusable start/end keyframes were excluded to keep the repository small. The shot
manifest (`config/shot_manifest.json`) expects these file names in this folder:

```text
1c end frame.jpg          2b start frame.jpg      2b end frame.jpg
2d start frame.jpg        2d end frame.jpg        3c start frame only.jpg
4a start frame only.jpg   5a start frame only.jpg 5b start frame only.jpg
7a start frame only.jpg   7c start frame only.jpg 9a start frame only.jpg
10a start frame only.jpg  11a start frame only.jpg
12b start frame .jpg      12b end frame.jpg       12c start frame.jpg   12c end frame.jpg
```

Any 16:9 JPEG (ideally 1920×1080) works. `scripts/stage_temp_uploads.py` copies them to a temp
folder with upload-safe ASCII names before the agent attaches them in Google Flow.
Run `python scripts/verify_studio_health.py --strict` to confirm everything is in place.
