#!/usr/bin/env python3
"""Stage the owner's picks of the later meme homages (Strix Halo runs, 2026-12-06) for docs/memes.html, homage only.
For each pick: a 3-loop MP4 and poster rendered from Qwen's page (no caption, no label), the live page (index.html, its
own .js files and vendor/ only: never source/, the clip, compare.png, look.png or README.md), and the chat GIF for the
pack. Writes docs/assets/memes/more/manifest.json, which build-memes.py reads."""
import json, re, shutil, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]; D = R / "docs"; H = Path.home() / "bench-iso"; G = Path.home() / "Desktop/qwen-x-posts"
RENDER = R / "skills/meme-gif-maker/scripts/render.py"
BENCH = "results/runs/q4nimo-meme-{}-S4r-high/showcase"
# slug, page dir, chat GIF, how it was made, scene text (neutral: the original is never named)
PICKS = [
 ("leo", R / BENCH.format("leo"), G / "meme-gifs-nimo/leo.gif", "bench",
  "A man in a yellow shirt lounging in an armchair with a drink suddenly leans forward and points excitedly at something off-screen."),
 ("spiderman", R / BENCH.format("spiderman"), G / "meme-gifs-nimo/spiderman.gif", "bench",
  "Two identical costumed superheroes in red-and-blue suits stand facing each other on a street and point accusingly at one another."),
 ("mindblown", R / BENCH.format("mindblown"), G / "meme-gifs-nimo/mindblown.gif", "bench",
  "A man raises both hands beside his head and flings his fingers outward as a glowing ring bursts around his head: mind blown."),
 ("dealwithit", H / "m11-dealwithit-nimo", G / "meme-gifs-nimo-4/dealwithit.gif", "skill",   # owner 2026-12-07: the puppy clip replaces the m9 pixel dog
  "A chubby orange-and-cream puppy stares straight at the camera while a pair of black pixel sunglasses slides down onto its face."),
 ("micdrop", H / "m9-micdrop-nimo", G / "meme-gifs-nimo/micdrop.gif", "skill",
  "A man in a tuxedo at a podium before gold curtains finishes his speech, touches his lips, then swings the microphone out at arm's length to drop it."),
 ("rollsafe", H / "m9-rollsafe-nimo/meme", G / "meme-gifs-nimo/rollsafe.gif", "skill",
  "A man in a leather jacket on a city street turns to the camera with a knowing grin and taps a finger against his temple."),
 ("ohhh", H / "m10-ohhh-nimo", G / "meme-gifs-nimo-3/ohhh.gif", "skill",
  "Friends outdoors erupt in excitement around the one calm guy in the middle, until one of them rushes the camera with his hands on his head."),
]

# Radiance homages that were in the pack but never got cards (owner 2026-12-06: "I want them all up"); pack versions
RAD = "results/runs/q4rad-meme-{}-S4r-high/showcase"; MG = G / "meme-gifs"
for slug, run, scene in [
 ("fine", "fine-round2", "A calmly smiling animal sits at a table with a mug, seemingly unbothered by a room on fire."),
 ("kombucha", "kombucha-round2", "A person reacts to a surprising taste, shifting from disgust to reluctant consideration."),
 ("popcorn", "popcorn-fix", "A person in a dark theater watches with amusement while eating popcorn."),
 ("sideeye", "sideeye-fix", "A puppet glances awkwardly sideways and back with guilty comic timing."),
 ("flames", "flames-round3", "A furry red puppet stands with both arms raised high and a wide-open mouth while a wall of flames roars and flickers behind it."),
 ("vibe", "vibe-round3", "A white cat, seen side-on against a dark background, bobs its head up and down to a beat with half-closed eyes, completely in the groove."),
 ("squint", "squint", "A suspicious narrowing of the eyes and a slow lean toward the camera."),   # replaced below by the skill redo
 ("harold", "harold", "A fixed smile slowly gives way to an uneasy glance."),
 ("boyfriend", "boyfriend", "One character turns to look back while their companion reacts in disbelief."),
 ("nod", "nod-fix", "A quiet pause followed by an approving nod and smile."),
 ("catyell", "catyell", "An indignant character gestures while a bewildered cat sits at a table."),
]:
    PICKS.append((slug, R / RAD.format(run), MG / f"{slug}.gif", "rad", scene))

# owner 2026-12-06: two door peeks from the meme skill on Radiance ("not accurate but still funny")
PEEK = "A big round-headed figure with little ear stalks slowly leans in from behind a door frame and peeks into the dark room."
PICKS += [("peek-kit", H / "m8-peek-rad", G / "meme-gifs/peek-kit.gif", "skill", PEEK),
          ("peek-7c", H / "human-meme7c", G / "meme-gifs/peek-7c.gif", "skill", PEEK)]
RADIANCE_SKILL = {"peek-kit", "peek-7c"}

# owner 2026-12-06 night: "shaq and pizza are great" (both needed follow-up messages)
G3 = G / "meme-gifs-nimo-3"
PICKS += [("shaq", H / "m10-shaq-nimo", G3 / "shaq.gif", "skill",
           "A big bald man in a salmon T-shirt looks at the camera with a sly face and does a quick shoulder shimmy."),
          ("pizzafire", H / "m10-pizzafire-nimo", G3 / "pizzafire.gif", "skill",
           "A man walks in through a door carrying pizza boxes, smiling; the shot cuts to the room behind him on fire, then back to him screaming with his hands up.")]
NOTES = {"shaq": "one follow-up: make the shimmy bigger", "pizzafire": "two follow-ups: add the room-on-fire shot, give him a face"}

# owner 2026-12-06 night: "Pikachu and absolute cinema, yes!"; cinema keeps its caption ("that's part of the meme")
PICKS += [("pikachu", H / "m10-pikachu-nimo", G3 / "pikachu.gif", "skill",
           "A round yellow cartoon creature with pointed ears and red cheeks stares straight ahead, its mouth open in a small shocked O."),
          ("cinema", H / "m10-cinema-nimo", G3 / "cinema.gif", "skill",
           "A man in glasses and a black T-shirt, in black and white, slowly raises both hands beside his head in awe.")]
CAPTIONS = {"cinema": ("", "ABSOLUTE CINEMA"), "dealwithit": ("", "DEAL WITH IT")}

# owner 2026-12-07: "deal with it, facepalm good"; squint v2 and the temple-tap Roll Safe swapped in
PICKS.append(("facepalm", H / "m11-facepalm-nimo", G / "meme-gifs-nimo-4/facepalm.gif", "skill",
              "A tired bald man in a dark uniform, in front of a glowing panel wall, closes his eyes, bows his head and slowly presses his palm over his face."))
# owner 2026-12-07: "we'll upload hand rubbing" (after one follow-up putting him behind the tree)
PICKS.append(("rubbing", H / "m11-rubbing-nimo", G / "meme-gifs-nimo-4/rubbing.gif", "skill",
              "A man in a bright yellow jacket leans out from behind a tree trunk in a sunny autumn park, rubbing his hands together with a scheming look."))
NOTES["rubbing"] = "two follow-ups: behind the tree, then narrower and angled"
PICKS = [(sl, src, G / "meme-gifs-nimo-4/rubbing-v3.gif", how, sc) if sl == "rubbing" else (sl, src, gif, how, sc) for sl, src, gif, how, sc in PICKS]
# owner 2026-12-07: "put the cat up, and drummer and yellow guy"
PICKS += [("cat", H / "m10-cat-nimo", G3 / "cat.gif", "skill",
           "A black cat with white paws sits at a wooden table with its paws on an open laptop and taps the keys like a person typing, dead serious."),
          ("whiplash", H / "m13-whiplash-nimo", G / "meme-gifs-nimo-5/whiplash-v2.gif", "skill",
           "In a dim rehearsal room a bald conductor in black leans in and cues the beat with a clenched fist; cut to a young drummer hunched over his kit, playing hard with a strained grin.")]
NOTES["cat"] = "resumed once after a dropped connection"
NOTES["whiplash"] = "one follow-up: make the drummer drum"
# owner 2026-12-07: giggle follow-up approved for the site
PICKS.append(("giggle", H / "m11-giggle-nimo", G / "meme-gifs-nimo-4/giggle-v2.gif", "skill",
              "A man in a black turtleneck, head tilted and eyes squinting down, loses the fight not to laugh: the grin keeps breaking through and he clamps it shut again."))
NOTES["giggle"] = "one follow-up: the held-in laugh"
# owner 2026-12-07: "math, ham, kaby, jonah can ship"
PICKS += [("jonah", H / "m14-jonah-nimo", G / "meme-gifs-nimo-6/jonah.gif", "skill",
           "A heavyset young man in a light-blue shirt and a loose black tie stands in a sunny kitchen, throws both palms up by his ears and screams with excitement."),
          ("khaby", H / "m14-khaby-nimo", G / "meme-gifs-nimo-6/khaby.gif", "skill",
           "A young man in a purple hoodie faces the camera with a deadpan look, presents both palms up as if to say it couldn't be simpler, then leans in."),
          ("hamm", H / "m16-hamm-rad", G / "meme-gifs-rad-6/hamm.gif", "skill",
           "A man in a packed club sways with his eyes closed and his head tipped back, lit only by bursts of red strobe light, a crowd behind him."),
          ("math", H / "m15-math-rad", G / "meme-gifs-rad-6/math.gif", "skill",
           "A blonde woman stares off to the side in skeptical concentration while chalk geometry (a triangle, then a cone, then a sphere, each with its formula) floats across the frame.")]
NOTES["khaby"] = "resumed once in a fresh session after a dropped connection"
NOTES["math"] = "asked to keep the floating math"
RADIANCE_SKILL |= {"hamm", "math"}
# owner 2026-12-07: "the two newest chappelle and nicholson are good" (first pass on the Strix Halo, follow-ups on two R9700s)
PICKS += [("nicholson", H / "m15-nicholson-nimo", G / "meme-gifs-nimo-6/nicholson-v3.gif", "skill",
           "A grinning older man with a goatee, head turned and tilted, nods hard and fast at the camera while his smile widens into a manic grin."),
          ("chappelle", H / "m15-chappelle-nimo", G / "meme-gifs-nimo-6/chappelle-v3.gif", "skill",
           "A man in a red beanie, head turned and tilted, scratches at his neck and collar with a sly, toothy grin.")]
NOTES["nicholson"] = "two follow-ups: the intense nod, then the head angle"
NOTES["chappelle"] = "two follow-ups: the neck scratch, then the head angle"
BOTH = {"nicholson", "chappelle"}
NOTES["rollsafe"] = "one follow-up, on two R9700s: tap the temple, don't wave"
# owner 2026-12-08: "It's science is close enough we got his look, ship it" (Ciru Ultra on the Strix Halo, qwenscaler measurements, keeps its text)
PICKS.append(("science", H / "m24-science-ultra", G / "batch5/science-ultra.gif", "skill",
              "A man with a thick moustache, a helmet of side-parted hair and a blue suit, in front of a wood-panelled wall, looks at the camera and says two words with total confidence."))
NOTES["science"] = "built against qwenscaler measurements of the clip"
CAPTIONS["science"] = ("", "IT'S SCIENCE")
QS_PAGES = {"science"}   # pages that load ./qwenscaler/qwenscaler.js and scene.json
# owner 2026-12-08: "Chad is good, I think you can tell, it can ship" (after one follow-up; Ciru Ultra with qwenscaler measurements, inlined in the page)
PICKS.append(("jawline", H / "m24-gigachad-ultra", G / "batch5/gigachad-ultra-turn2.gif", "skill",
              "In black and white, a bearded man with a chiselled square jaw and swept-back hair turns his head with a confident smirk that widens into a grin; a cut to his bare muscular torso, then to him in a dark suit."))
NOTES["jawline"] = "one follow-up: the square jaw and the grin"
RENAME = {"jawline": [(r"\bmakeChad\b", "makeHero"), (r"\bchad\b", "hero")]}   # code identifiers that carried the meme name
# owner 2026-12-08: "Kids is good now" (Ciru Ultra, one follow-up: a blink)
PICKS.append(("smug", H / "m24-ks-ultra", G / "batch5/ks-ultra-turn2.gif", "skill",
              "A boy with messy brown hair and a yellow T-shirt, posed for a school photo in front of a blurred garden, gives the camera a smug, heavy-lidded look with a closed one-sided smirk, then blinks."))
NOTES["smug"] = "one follow-up: add a blink"
# owner 2026-12-08: "Confused girl and forest can ship" (both with qwenscaler; follow-ups partly on two R9700s)
PICKS += [("unsure", H / "m24-confused-ultra", G / "batch5/confused-turn4.gif", "skill",
           "A little blonde girl in a purple top, strapped into a car seat, turns her head away but keeps glancing back sideways, eyebrows raised, with an awkward, uncertain grimace."),
          ("wave", H / "m29-wave-rad", G / "batch5/wave-turn4.gif", "skill",
           "On a shrimp boat at sea, a lean man in a bucket hat and a dirty white tank top stands with one hand on his hip and gives a big, cheerful wave.")]
NOTES["unsure"] = "three follow-ups: where she looks, the straps, the hair, then the expression"
NOTES["wave"] = "three follow-ups: build and hat, no dress, then the pose"
BOTH |= {"unsure"}
MACHINE = {"wave": "radhalo"}   # first pass on two R9700s, last follow-ups on the Strix Halo
QS_PAGES |= {"unsure", "wave"}
# owner 2026-12-08: "I think car is good enough" (fresh run on two R9700s with the older skill and no qwenscaler, then follow-ups)
PICKS.append(("glare", H / "m37-car-oldskill-noqs", G / "batch5/car-A-turn3.gif", "skill",
              "A bald man sits behind the wheel of a parked car and stares straight ahead through the windshield with an intense, angry glare."))
NOTES["glare"] = "two follow-ups: daylight and the car pillar, then the wheel lowered and the stare straight ahead"
MACHINE["glare"] = "radhalo"
# owner 2026-12-08: "Oprah can ship" (first pass on the Strix Halo, older skill, no qwenscaler)
PICKS.append(("giveaway", H / "m39-oprahcar", G / "batch6/oprahcar-ultra.gif", "skill",
              "A talk-show host in a red suit with a microphone jabs her arms up and swings a pointing arm out to the studio audience."))
NOTES["giveaway"] = "first pass, no follow-ups"
RENAME["giveaway"] = [(r"Oprahcar", "Giveaway")]
# owner 2026-12-08: "ship dumpster" (fresh run on the Strix Halo, older skill, no qwenscaler, then two follow-ups on two R9700s)
PICKS.append(("dumpster", H / "m39-dumpster", G / "batch6/dumpster-turn3.gif", "skill",
              "A moustached man at an office desk stares at his computer, then carries it out to the alley and hurls it into a green dumpster before walking off."))
NOTES["dumpster"] = "two follow-ups: the hair and moustache, then a bigger head to hold them"
MACHINE["dumpster"] = "halorad"
# owner 2026-12-08: "Clap can ship" (all turns on two R9700s, older skill, no qwenscaler)
PICKS.append(("slowclap", H / "m39-clapping", G / "batch6/clapping-turn4.gif", "skill",
              "A bearded man in a tuxedo sits alone in a dark, empty theatre and claps slowly at chest height, staring straight ahead."))
NOTES["slowclap"] = "three follow-ups: a slow intense clap and moody light, the hands down to the chest, then the stare and paler skin"
MACHINE["slowclap"] = "rad"
# owner 2026-12-08: "chili 2 can ship" (all on two R9700s, older skill, no qwenscaler)
PICKS.append(("chili", H / "m45-chili", G / "batch7/chili-turn2.gif", "skill",
              "A bald office worker in a brown suit and oven mitts carries a huge steel pot through the lobby, tips it, and spills chili across the carpet."))
NOTES["chili"] = "one follow-up: the body, and the pot actually tipping"
MACHINE["chili"] = "rad"
# owner 2026-12-08: "We can ship waiting and sweat" (waiting: new skill with qwenscaler, two R9700s, then the Strix Halo, then two R9700s; sweat: all on two R9700s, older skill, no qwenscaler)
PICKS.append(("impatient", H / "m38-waiting-newskill-qs", G / "batch7/waiting-turn3.gif", "skill",
              "An older, tanned man with swept-back white hair and a cream shirt stands in front of a packed, smiling crowd, eyes wide, bobbing his head and grinning impatiently."))
NOTES["impatient"] = "two follow-ups: the man, his grin, the head bob and the crowd, then his body position"
MACHINE["impatient"] = "radhalorad"
QS_PAGES |= {"impatient"}
PICKS.append(("nervous", H / "m45-sweating", G / "batch7/sweating-turn5.gif", "skill",
              "A man in a dark cap sits staring off to the side while sweat runs down his face and keeps piling up, from dry to drenched and shiny."))
NOTES["nervous"] = "four follow-ups: the face and the camera pulled back, sweat that runs, more of it, then big shiny sweat building over a longer loop"
MACHINE["nervous"] = "rad"
# squint keeps pack number 12 and its card slot, but the page, video and GIF now come from the meme-skill redo on Radiance
REDO = {"squint": (H / "m12-squint-rad", G / "meme-gifs/squint-v2.gif", "redone with the meme skill, one follow-up: side profile, slit eyes")}
PICKS = [(sl, *REDO[sl][:2], how, sc) if sl in REDO else (sl, src, gif, how, sc) for sl, src, gif, how, sc in PICKS]
only = set(sys.argv[1:])
out = D / "assets/memes/more"; out.mkdir(parents=True, exist_ok=True)
man = json.loads((out / "manifest.json").read_text()) if (out / "manifest.json").is_file() else {}
for slug, src, gif, how, scene in PICKS:
    if only and slug not in only: continue
    page = src / "index.html"; h = page.read_text()
    code = re.sub(r"(?m)//.*$|/\*.*?\*/", "", h, flags=re.S)   # comments may mention source/info.json; only real loads count
    assert "data:image" not in code and not re.search(r"""["'(]\.?/?source/""", code), f"{slug}: page loads reference frames"
    d = out / slug; d.mkdir(exist_ok=True)
    loop = d / "loop.mp4"
    subprocess.run([sys.executable, str(RENDER), str(src), "--mp4", str(loop), "--top", CAPTIONS.get(slug, ("", ""))[0], "--bottom", CAPTIONS.get(slug, ("", ""))[1]], check=True, timeout=900)   # no caption text: owner wants only the label on chat GIFs, none on the site loops
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "2", "-i", str(loop), "-c:v", "libx264", "-crf", "21", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", str(d / "video.mp4")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.6", "-i", str(loop), "-frames:v", "1", "-q:v", "3", str(d / "poster.jpg")], check=True)
    loop.unlink()
    live = D / "assets/live-evidence" / f"more-{slug}"; shutil.rmtree(live, ignore_errors=True); live.mkdir(parents=True)
    (live / "index.html").write_text(re.sub(r"window\.MEME_DEFAULTS\s*=\s*\{[^}]*\}", lambda _m: "window.MEME_DEFAULTS={top:%s,bottom:%s}" % tuple(json.dumps(x) for x in CAPTIONS.get(slug, ("", ""))), h))   # live page starts blank; viewers add text
    for pat, rep in RENAME.get(slug, []) if "RENAME" in globals() else []:
        (live / "index.html").write_text(re.sub(pat, rep, (live / "index.html").read_text()))
    subprocess.run([sys.executable, str(R / "scripts/scrub_page.py"), str(live / "index.html")], check=True)   # no names of originals in comments or titles
    for js in src.glob("*.js"): shutil.copy2(js, live / js.name)
    shutil.copytree(src / "vendor", live / "vendor")
    if slug in QS_PAGES:   # measurements only: no summary.md, no depth previews (they are drawn from the clip), clip file name dropped
        for sub in ("qwenscaler", "."):   # pages load qwenscaler/scene.json or ./scene.json, depending on where Qwen put them
            if not (src / sub / "scene.json").is_file(): continue
            (live / sub).mkdir(exist_ok=True)
            if (src / sub / "qwenscaler.js").is_file(): shutil.copy2(src / sub / "qwenscaler.js", live / sub / "qwenscaler.js")
            sc = json.loads((src / sub / "scene.json").read_text()); sc.get("clip", {}).pop("file", None)
            for sh in sc.get("shots", []): sh.pop("depth_preview", None)
            (live / sub / "scene.json").write_text(json.dumps(sc, separators=(",", ":")))
    PS = R / "results/meme-pack-src"; PS.mkdir(exist_ok=True); shutil.copy2(gif, PS / f"{slug}.gif")   # pack source, kept out of docs/
    man[slug] = {"scene": scene, "how": how, "video": f"assets/memes/more/{slug}/video.mp4", "poster": f"assets/memes/more/{slug}/poster.jpg",
                 "live": f"assets/live-evidence/more-{slug}/index.html", "gif": f"results/meme-pack-src/{slug}.gif"}
    if slug in NOTES: man[slug]["note"] = NOTES[slug]
    man[slug]["machine"] = "both" if slug in BOTH else ("rad" if (how == "rad" or slug in RADIANCE_SKILL) else "halo")
    if slug in globals().get("MACHINE", {}): man[slug]["machine"] = MACHINE[slug]
    if slug in REDO: man[slug]["note"] = REDO[slug][2]
    elif how == "rad": man[slug]["wall_s"] = json.loads((src / "run.json").read_text()).get("wall_s")
    print("staged", slug)
order = [p[0] for p in PICKS]
cur = json.loads((out / "manifest.json").read_text()) if (out / "manifest.json").is_file() else {}
man = {**cur, **{k: v for k, v in man.items() if not only or k in only}}
(out / "manifest.json").write_text(json.dumps({k: man[k] for k in order if k in man}, indent=1))
subprocess.run([sys.executable, str(R / "scripts/add-gif-export.py"), *only], check=True)   # in-browser "Download GIF" button on the live pages
