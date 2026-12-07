# meme-gif-maker: a meme skill for Qwen 4

Give Qwen4-35B-A3B a GIF or a short video clip. It rebuilds the moment as a real-time 3D scene in three.js, using its own
characters, the same staging and the same comic timing. You get back:

- `index.html`: the 3D loop as a web page. It has a **Caption** button, so anyone can type their own top and bottom text,
  and the link keeps that text (`index.html?top=HELLO&bottom=WORLD`).
- `meme.gif` and/or `meme.mp4`: exports for chat, with the caption you asked for (or none).
- `README.md`: Qwen's own description of the clip, the differences it found, and what it fixed.

Examples, all made from a single chat message: https://boxwrench.github.io/qwen4-35b-a3b-wrench/memes.html

## What you need

- **The model, served locally.** Qwen4-35B-A3B behind an OpenAI-compatible endpoint, with thinking set to high. We ran it
  on two AMD Radeon R9700s and on an AMD Strix Halo mini PC.
- **An agent harness that loads skills.** We tested [pi](https://github.com/earendil-works/pi) and DeepSeek's dsh.
- **Tools on the same machine:** Python 3 with Pillow (`pip install pillow`), ffmpeg, and Google Chrome or Chromium.
  Chrome only renders frames in the background; no window opens. The scripts look for Chrome in the usual Linux places.
  Anywhere else, point to it with `CHROME_PATH`, for example on macOS:
  `export CHROME_PATH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"`.

## Step by step

1. **Get the skill.** Clone this repo, or download just this folder (`skills/meme-gif-maker`).
2. **Make a working folder and put your clip in it**, for example `~/memes/fry/clip.gif`. A GIF, MP4 or WebM of a few
   seconds works best. Qwen writes all its files into this folder.
3. **Start your harness in that folder with the skill loaded.**
   - pi: `cd ~/memes/fry && pi --skill /path/to/meme-gif-maker --thinking high`
     (or copy the folder to `~/memes/fry/.agents/skills/meme-gif-maker` and add `--approve` so pi trusts project files).
   - dsh: run `git init` in the working folder (dsh looks for skills from the nearest git root), copy the skill to
     `.agents/skills/meme-gif-maker` inside it, then start dsh there.
4. **Ask in plain words**, saying which file to use and what text you want:
   - `make a meme gif from clip.gif, top text SHIPPED ON A FRIDAY, bottom text GOODNIGHT`
   - `turn clip.gif into a meme gif with no text, just put MY NAME small in the corner, and a page people can caption`
   - `make clip.gif into a meme, I need an mp4 for my slides and a gif for discord, bottom text: IT WORKS ON MY MACHINE`
5. **Wait.** Qwen studies the frames, writes a description, builds the scene, then compares its render with the clip in
   about ten close-up rounds before exporting. That took 20 to 100 minutes per meme on our machines. It exports early,
   so a first `meme.gif` usually appears long before the end.
6. **Open the results.** Play `meme.gif`. To view `index.html`, serve the folder (`python3 -m http.server`, then open
   http://localhost:8000), because browsers block the page's modules when it's opened straight from disk.

## Changing the text later

- **On the page:** click **Caption**, type, and share the link.
- **New exports**, without asking Qwen again (run from the working folder):

  ```
  python3 /path/to/meme-gif-maker/scripts/render.py . --gif new.gif --top "NEW TOP" --bottom "NEW BOTTOM"
  python3 /path/to/meme-gif-maker/scripts/render.py . --mp4 new.mp4 --top "" --bottom "" --label "my label"
  ```

## Tips

- **One message is enough.** Say the file, the text (or "no text"), and which outputs you want.
- **Clear motion works best:** a glance, a point, a walk-out, a reaction. Tiny facial changes are the hardest.
- **It's a homage:** Qwen builds its own stylised characters and never copies frames into the page. Expect a recognisable
  3D remake, not a photo.
- **Not happy with something?** Ask a follow-up in the same session, for example "the head is too big, and the
  sunglasses should land lower on the face". Qwen re-checks against the clip.
- **Server cutting long sessions off?** Every image Qwen opens stays in the conversation. The comparison sheets are small
  JPEGs for this reason, but if your server limits request size, start a new session and say "finish the meme in this
  folder". Qwen picks up from the files.

## What's inside

- `SKILL.md`: the instructions Qwen follows.
- `scripts/`: `extract.py` (frames), `check.py` (self-check), `compare.py` (side-by-side and overlay with the clip),
  `render.py` (GIF/MP4 export with captions and label).
- `assets/`: the page template, `caption.js` (editable captions), `kit.js` (smooth heads, limbs, faces and lighting for
  three.js) and a vendored three.js.
