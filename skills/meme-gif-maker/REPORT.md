# Meme GIF maker report

## Built

`SKILL.md` describes the offline workflow and page contract. `assets/template.html` is a three.js r160 starter with deterministic seeking, playback, resizing and caption integration. The bundled three.js includes its MIT license. `scripts/check.py` checks the loop, source duration, repeated seek, motion, captions and browser console. `examples/bounce/` contains a synthetic GIF, extracted frames and contact sheet, and a starter-based demo with a beat sheet.

## Existing-script fixes

- Added the missing Chrome viewport constant and explicit `--disable-gpu`, and bounded the launcher's stderr wait.
- Reject invalid extraction limits rather than dividing by zero.
- `render.py` accepts both bare `--mp4`/`--gif` flags and explicit paths, checks basic numeric arguments, uses a 1:1 device scale and closes its CDP connection and server after capture.

## Tests and results

All media was synthetic; no reference directory was read. GIF creation:

```sh
python3 - <<'PY'
from PIL import Image, ImageDraw
import math
frames=[]
for i in range(24):
    im=Image.new('RGB',(320,180),'#18263a'); d=ImageDraw.Draw(im)
    y=135-90*abs(math.sin(math.pi*(i/24)))
    d.ellipse((142,y-18,178,y+18),fill='#ef9b67'); frames.append(im)
frames[0].save('examples/bounce/input.gif',save_all=True,append_images=frames[1:],duration=100,loop=0)
PY
timeout 120s python3 scripts/extract.py examples/bounce/input.gif examples/bounce/source
```

Passed: 22 decoded frames (Pillow coalesced identical frames), 320×180, 2.4 seconds.

```sh
timeout 30s ffmpeg -v error -y -f lavfi -i 'testsrc2=size=320x180:rate=15:duration=2' -c:v libx264 -pix_fmt yuv420p /tmp/meme-test.mp4
timeout 120s python3 scripts/extract.py /tmp/meme-test.mp4 /tmp/meme-video-source
cat /tmp/meme-video-source/info.json
python3 -m py_compile scripts/*.py
```

Passed: video extraction reported 30 frames, 320×180, 2.01 seconds; Python files compile. The 10 ms difference is from rounding each sampled frame to milliseconds.

```sh
timeout 120s python3 scripts/check.py examples/bounce
timeout 120s python3 scripts/render.py examples/bounce --mp4 examples/bounce/meme.mp4 --gif examples/bounce/meme.gif --top 'WHEN THE BUILD PASSES' --bottom 'ON THE FIRST TRY' --label 'Qwen4-35B-A3B'
```

Both blocked: creating the local HTTP server failed with `PermissionError: [Errno 1] Operation not permitted` at `socket.socket`. Chrome was not launched. Consequently no MP4 or GIF export was produced, and browser behavior, editor interaction, captured captions, loop metadata, label, and output duration remain unverified. Run the commands above in an environment that permits localhost sockets, then inspect output frames and test the editor. The browser-dependent code is not proven by the successful extraction tests.
