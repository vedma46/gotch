# -*- coding: utf-8 -*-
"""
Generates the whole GameMaker project "Gotchi" (classic Tamagotchi with a dog).
Run:  python tools/build_assets.py
Creates sprites (pixel PNGs), sounds (synth WAVs) and all .yy / .yyp metadata.
GML event files are NOT touched here - they are authored by hand.
"""
import os, json, shutil, struct, zlib, wave, uuid, random, math

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
PROJECT_NAME = "Gotchi"

def guid():
    return str(uuid.uuid4())

def sguid(*parts):
    """Deterministic GUID — same inputs produce the same id every run,
    so regenerated files overwrite themselves instead of piling up."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "gotchi:" + ":".join(str(p) for p in parts)))

def ensure(p):
    os.makedirs(p, exist_ok=True)

# ---------------------------------------------------------------- PNG writer
def write_png(path, w, h, pixels):
    """pixels: list of h rows, each row a list of w (r,g,b,a) tuples"""
    raw = bytearray()
    for row in pixels:
        raw.append(0)
        for (r, g, b, a) in row:
            raw += bytes((r, g, b, a))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)

def grid_to_pixels(grid, palette):
    h = len(grid)
    w = len(grid[0])
    for row in grid:
        assert len(row) == w, f"row width mismatch: {row!r} ({len(row)} != {w})"
    px = []
    for row in grid:
        px.append([palette.get(ch, (0, 0, 0, 0)) for ch in row])
    return w, h, px

# ---------------------------------------------------------------- JSON dump
def _reorder(obj):
    """GameMaker VERSIONED readers want fields in canonical order:
    $-model tag first, %Name second, everything else alphabetical."""
    if isinstance(obj, dict):
        tags = [(k, v) for k, v in obj.items() if k.startswith("$")]
        pct = [(k, v) for k, v in obj.items() if k == "%Name"]
        rest = sorted(((k, v) for k, v in obj.items()
                       if not k.startswith("$") and k != "%Name"),
                      key=lambda kv: kv[0].lower())
        return {k: _reorder(v) for k, v in tags + pct + rest}
    if isinstance(obj, list):
        return [_reorder(x) for x in obj]
    return obj

def save_json(path, obj):
    ensure(os.path.dirname(path))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(_reorder(obj), f, indent=4)
        f.write("\n")

# ---------------------------------------------------------------- sprite .yy
def make_sprite(name, frames_grid, palette, w, h):
    sdir = os.path.join(ROOT, "sprites", name)
    ensure(sdir)
    # wipe stale generated art so old runs can't leave orphan PNGs behind
    for f in os.listdir(sdir):
        p = os.path.join(sdir, f)
        if f.endswith(".png") and os.path.isfile(p):
            os.remove(p)
    lroot = os.path.join(sdir, "layers")
    if os.path.isdir(lroot):
        shutil.rmtree(lroot)
    frame_guids = []
    layer_guid = sguid(name, "layer")
    ldir = os.path.join(sdir, "layers", layer_guid)
    ensure(ldir)
    for i, grid in enumerate(frames_grid):
        fg = sguid(name, "frame", i)
        frame_guids.append(fg)
        gw, gh, px = grid_to_pixels(grid, palette)
        assert gw == w and gh == h, f"{name}: {gw}x{gh} != {w}x{h}"
        write_png(os.path.join(sdir, fg + ".png"), w, h, px)
        write_png(os.path.join(ldir, fg + ".png"), w, h, px)

    frames = [{"$GMSpriteFrame": "v1", "%Name": g, "name": g,
               "resourceType": "GMSpriteFrame", "resourceVersion": "2.0"}
              for g in frame_guids]
    keyframes = []
    for i, g in enumerate(frame_guids):
        keyframes.append({
            "$Keyframe<SpriteFrameKeyframe>": "",
            "Channels": {"0": {"$SpriteFrameKeyframe": "",
                               "Id": {"name": g, "path": f"sprites/{name}/{name}.yy"},
                               "resourceType": "SpriteFrameKeyframe",
                               "resourceVersion": "2.0"}},
            "Disabled": False, "id": sguid(name, "kf", i), "IsCreationKey": False,
            "Key": float(i), "Length": 1.0,
            "resourceType": "Keyframe<SpriteFrameKeyframe>",
            "resourceVersion": "2.0", "Stretch": False})
    def empty_ks(kind):
        return {f"$KeyframeStore<{kind}>": "", "Keyframes": [],
                "resourceType": f"KeyframeStore<{kind}>",
                "resourceVersion": "2.0"}
    yy = {
        "$GMSprite": "v2", "%Name": name, "name": name,
        "bboxMode": 0, "bbox_bottom": h - 1, "bbox_left": 0,
        "bbox_right": w - 1, "bbox_top": 0,
        "collisionKind": 1, "collisionTolerance": 0,
        "DynamicTexturePage": False, "edgeFiltering": False, "For3D": False,
        "frames": frames, "gridX": 0, "gridY": 0, "height": h, "HTile": False,
        "layers": [{"$GMImageLayer": "", "%Name": layer_guid, "blendMode": 0,  # v0 tag
                    "displayName": "default", "isLocked": False,
                    "name": layer_guid, "opacity": 100.0,
                    "resourceType": "GMImageLayer", "resourceVersion": "2.0",
                    "visible": True}],
        "nineSlice": None, "origin": 0,
        "parent": {"name": PROJECT_NAME, "path": PROJECT_NAME + ".yyp"},
        "preMultiplyAlpha": False,
        "resourceType": "GMSprite", "resourceVersion": "2.0",
        "sequence": {
            "$GMSequence": "v1", "%Name": name, "name": name,
            "autoRecord": True, "backdropHeight": 768,
            "backdropImageOpacity": 0.5, "backdropImagePath": "",
            "backdropWidth": 1366, "backdropXOffset": 0.0,
            "backdropYOffset": 0.0,
            "events": empty_ks("MessageEventKeyframe"), "eventStubScript": None,
            "eventToFunction": {}, "length": float(len(frame_guids)),
            "lockOrigin": False, "moments": empty_ks("MomentsEventKeyframe"),
            "playback": 1, "playbackSpeed": 8.0, "playbackSpeedType": 0,
            "resourceType": "GMSequence", "resourceVersion": "2.0",
            "showBackdrop": True, "showBackdropImage": False,
            "timeUnits": 1,
            "tracks": [{
                "$GMSpriteFramesTrack": "",
                "builtinName": 0, "events": [], "inheritsTrackColour": True,
                "interpolation": 1, "isCreationTrack": False,
                "keyframes": {"$KeyframeStore<SpriteFrameKeyframe>": "",
                              "Keyframes": keyframes,
                              "resourceType": "KeyframeStore<SpriteFrameKeyframe>",
                              "resourceVersion": "2.0"},
                "modifiers": [], "name": "frames",
                "resourceType": "GMSpriteFramesTrack",
                "resourceVersion": "2.0", "spriteId": None,
                "trackColour": 0, "tracks": [], "traits": 0}],
            "visibleRange": None, "volume": 1.0,
            "xorigin": 0, "yorigin": 0},
        "swatchColours": None, "swfPrecision": 0.5,
        "textureGroupId": {"name": "Default", "path": "texturegroups/Default"},
        "type": 0, "VTile": False, "width": w}
    save_json(os.path.join(sdir, name + ".yy"), yy)

# ---------------------------------------------------------------- WAV synth
RATE = 22050
def synth(path, notes, vol=0.35):
    """notes: list of (freq_hz or 0, dur_sec). Square wave w/ envelope."""
    out = bytearray()
    for freq, dur in notes:
        n = int(RATE * dur)
        for i in range(n):
            env = min(1.0, i / (RATE * 0.004)) * (1.0 - (i / n) * 0.85)
            if freq <= 0:
                v = 0.0
            elif freq < 0.5:   # marker: noise burst
                v = (random.random() * 2 - 1) * dur * -1  # unused
            else:
                v = 1.0 if (i * freq / RATE) % 1.0 < 0.5 else -1.0
            s_val = int(max(-1.0, min(1.0, v * env * vol)) * 32767)
            out += struct.pack("<h", s_val)
    w = wave.open(path, "wb")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
    w.writeframes(bytes(out)); w.close()

def synth_noise(path, dur, vol=0.25):
    out = bytearray()
    n = int(RATE * dur)
    prev = 0.0
    for i in range(n):
        env = (1.0 - i / n)
        prev = prev * 0.7 + (random.random() * 2 - 1) * 0.3
        s_val = int(max(-1.0, min(1.0, prev * 3 * env * vol)) * 32767)
        out += struct.pack("<h", s_val)
    w = wave.open(path, "wb")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
    w.writeframes(bytes(out)); w.close()

def synth_bgm(path):
    """Port of the gg cloud-rap loop: 72 BPM, 32 sixteenth steps, F# minor.
    Lead square + sine bells + triangle 808 + noise kick/clap/hats."""
    tempo = 72.0
    step = 60.0 / tempo / 4.0
    n = int(RATE * 32 * step) + 8
    buf = [0.0] * n
    rng = random.Random(1234)

    lead = [739.99, None, 830.61, None, 880.00, None, 739.99, None,
            554.37, None, 659.25, 739.99, None, 880.00, 830.61, None,
            739.99, None, 659.25, None, 554.37, None, 493.88, None,
            440.00, 493.88, 554.37, None, 659.25, None, 554.37, None]
    bells = [None, None, None, None, 1108.7, None, None, None,
             None, None, None, None, None, None, 1318.5, 1479.9,
             None, None, None, None, 1108.7, None, None, None,
             None, None, 987.77, None, None, None, None, None]
    bass = [46.25, None, None, 46.25, None, None, None, None,
            None, None, 46.25, None, None, None, 58.27, None,
            36.71, None, None, 36.71, None, None, None, None,
            41.20, None, None, 41.20, None, 55.00, None, None]
    clap = [0]*8 + [1] + [0]*15 + [1] + [0]*7
    kick = [1,0,0,1, 0,0,0,0, 0,0,1,0, 0,0,0,0,
            1,0,0,0, 1,0,0,0, 0,0,1,0, 0,1,0,0]
    hat  = [1,1,1,1, 1,1,1,2, 1,1,1,1, 1,2,2,2,
            1,1,1,1, 1,1,1,1, 1,1,1,2, 2,2,1,1]

    def _env(i0, dur, g0, g1):
        return lambda tt: g0 * ((g1 / g0) ** min(1.0, tt / dur))

    def add_tone(freq_fn, i0, dur, g0, g1, wave):
        i1 = min(n, i0 + int(RATE * dur) + 8)
        g = _env(i0, dur, g0, g1)
        ph = 0.0; lp = 0.0
        for i in range(i0, i1):
            tt = (i - i0) / RATE
            ph += freq_fn(tt) / RATE
            p = ph % 1.0
            if wave == "sq":
                v = 1.0 if p < 0.5 else -1.0
                lp += 0.10 * (v - lp); v = lp       # soft lowpass
            elif wave == "tri":
                v = 4.0 * abs(p - 0.5) - 1.0
            else:
                v = math.sin(2 * math.pi * ph)
            buf[i] += v * g(tt)

    def add_noise(i0, dur, g0, g1, hp_f, lp_f):
        i1 = min(n, i0 + int(RATE * dur) + 8)
        g = _env(i0, dur, g0, g1)
        a_lp = 1.0 - math.exp(-2 * math.pi * lp_f / RATE)
        a_hp = math.exp(-2 * math.pi * hp_f / RATE)
        lps = 0.0; py = 0.0; px = 0.0
        for i in range(i0, i1):
            x = rng.uniform(-1, 1)
            lps += a_lp * (x - lps)                  # lowpass
            y = a_hp * (py + lps - px); px = lps; py = y   # highpass
            buf[i] += y * g((i - i0) / RATE)

    for s in range(32):
        i0 = int(RATE * s * step)
        h = hat[s]
        if h == 1:
            add_noise(i0, step * 0.4, 0.12, 0.001, 6000, 10500)
        elif h == 2:
            add_noise(i0, step * 0.25, 0.08, 0.001, 7000, 10800)
            add_noise(i0 + int(RATE * step * 0.5), step * 0.25, 0.08, 0.001,
                      7000, 10800)
        if kick[s]:
            add_tone(lambda tt: 140 * (38 / 140) ** (tt / 0.08),
                     i0, 0.13, 0.32, 0.001, "sin")
        if clap[s]:
            add_noise(i0, 0.13, 0.25, 0.001, 800, 4000)
        if bass[s]:
            f0 = bass[s]
            add_tone(lambda tt: f0 * 1.6 * ((1 / 1.6) ** (tt / 0.04)),
                     i0, step * 3.5, 0.24, 0.001, "tri")
        if lead[s]:
            add_tone(lambda tt, f=lead[s]: f, i0, step * 1.8, 0.08, 0.001, "sq")
        if bells[s]:
            add_tone(lambda tt, f=bells[s]: f, i0, step * 1.4, 0.09, 0.0001, "sin")

    mix = 0.35 * 0.75                                # bgmGain * masterGain
    out = bytearray()
    for v in buf:
        out += struct.pack("<h", int(max(-1, min(1, v * mix)) * 32767))
    w = wave.open(path, "wb")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
    w.writeframes(bytes(out)); w.close()

def make_sound(name, builder):
    sdir = os.path.join(ROOT, "sounds", name)
    ensure(sdir)
    wav_path = os.path.join(sdir, name + ".wav")
    builder(wav_path)
    yy = {
        "$GMSound": "v2", "%Name": name, "name": name,
        "audioGroupId": {"name": "audiogroup_default",
                         "path": "audiogroups/audiogroup_default"},
        "channelFormat": 0, "bitDepth": 1,
        "compression": 0, "compressionQuality": 4, "conversionMode": 0,
        "duration": 0.5, "exportDir": "",
        "parent": {"name": PROJECT_NAME, "path": PROJECT_NAME + ".yyp"},
        "preload": False,
        "resourceType": "GMSound", "resourceVersion": "2.0",
        "sampleRate": RATE,
        "soundFile": name + ".wav", "volume": 1.0}
    save_json(os.path.join(sdir, name + ".yy"), yy)

# ================================================================ PIXEL ART
# toy terrier palette (reddish tan, erect ears)
DOG = {
    'o': (58, 40, 30, 255),      # outline
    'w': (214, 132, 62, 255),    # reddish tan fur
    'b': (156, 88, 44, 255),     # darker rust (ear outer)
    'i': (122, 62, 38, 255),     # inner ear
    'd': (40, 28, 26, 255),      # mouth dark
    'e': (30, 26, 30, 255),      # eye
    'p': (235, 110, 130, 255),   # tongue pink
    'n': (30, 25, 30, 255),      # nose
    'y': (250, 215, 90, 255),    # halo
    'c': (245, 250, 255, 255),   # wing white
}

def _toy(eyes, mouth, r10=None, halo=False, wings=False):
    """16x16 toy terrier frame. eyes/mouth are 8-char interior strings."""
    top = ([".....oyyyyo.....", "....oyyyyyyo...."] if halo
           else ["................", "..oo........oo.."])
    r9 = ("ccwwww" + mouth[2:6] + "wwwwcc") if wings else ".oww" + mouth + "wwo."
    r10 = r10 or ("occ" + "w" * 9 + "cco." if wings else ".owwwwwwwwwwwwo.")
    r11 = "..ccwwwwwwcc...." if wings else ".owwwwwwwwwwwwo."
    return top + [
        ".obbo......obbo.",
        ".obibo....obibo.",
        ".obbbo....obbbo.",
        ".owwwwoooowwwwo.",
        ".owwwwwwwwwwwwo.",
        ".oww" + eyes + "wwo.",
        ".owwwww" + "nn" + "wwwwwo.",
        r9,
        r10,
        r11,
        "..o" + "w" * 10 + "o..",
        "...owwo..owwo...",
        "................",
        "................",
    ]

dog_idle1  = _toy("wewwwwew", "wwwwwwww")
dog_idle2  = _toy("wdwwwwdw", "wwwwddww")
dog_happy1 = _toy("wewwwwew", "dddddddd", r10=".owwppppppppwwo.")
dog_happy2 = _toy("wewwwwew", "wwddddww")
dog_sad    = _toy("wewwwwew", "wdwwwwdw")
dog_eat1   = _toy("wewwwwew", "dddddddd", r10=".owwppppppppwwo.")
dog_eat2   = _toy("wewwwwew", "wwwwddww")
dog_sleep  = _toy("weewweew", "wwwwwwww")
dog_sick   = _toy("weweweww", "wwwwwwpp", r10=".owwwwwwwwppwwo.")
dog_dead   = _toy("weewweew", "wwwwddww",
                  r10="occ" + "w" * 9 + "cco.", halo=True, wings=True)
DOG_FRAMES = [dog_idle1, dog_idle2, dog_happy1, dog_happy2,
              dog_sad, dog_eat1, dog_eat2, dog_sleep, dog_sick, dog_dead]
# frame indices: 0,1 idle | 2,3 happy | 4 sad | 5,6 eat | 7 sleep | 8 sick | 9 dead
DOG_FRAME_NAMES = ["idle1", "idle2", "happy1", "happy2", "sad",
                   "eat1", "eat2", "sleep", "sick", "dead"]

# ---- the original white dog, kept as reference art (NOT a game resource).
# Dumped to art/spr_dog_white/ for hand-editing outside GameMaker.
WHITE_DOG = {
    'o': (58, 40, 30, 255),      # outline
    'w': (255, 242, 210, 255),   # fur
    'b': (168, 108, 58, 255),    # brown patch
    'd': (40, 28, 26, 255),      # mouth dark
    'e': (30, 26, 30, 255),      # eye
    'p': (235, 110, 130, 255),   # tongue pink
    'n': (30, 25, 30, 255),      # nose
    'y': (250, 215, 90, 255),    # halo
    'c': (245, 250, 255, 255),   # wing white
}

wdog_idle1 = [
"................",
"....oooooooo....",
"..oowwwwwwwwoo..",
".owwwwwwwwwwwwo.",
"obbwwwwwwwwwwbbo",
"obbwwwwwwwwwwbbo",
"obbwwewwwwewwbbo",
"obbwwwwnnwwwwbbo",
"obbwwwwwwwwwwbbo",
"obbwwwwwwwwwwbbo",
"obbwwwwwwwwwwbbo",
".bbwwwwwwwwwwbb.",
".owwwwwwwwwwwwo.",
"..owwo..owwo....",
"................",
"................",
]
wdog_idle2 = [
"................",
"....oooooooo....",
"..oowwwwwwwwoo..",
".owwwwwwwwwwwwo.",
"obbwwwwwwwwwwbbo",
"obbwwwwwwwwwwbbo",
"obbwwdwwwwdwwbbo",
"obbwwwwnnwwwwbbo",
"obbwwwwddwwwwbbo",
"obbwwwwwwwwwwbbo",
"obbwwwwwwwwwwbbo",
".bbwwwwwwwwwwbb.",
".owwwwwwwwwwwwo.",
"..owwo..owwo....",
"................",
"................",
]
wdog_happy1 = [
"................",
"....oooooooo....",
"..oowwwwwwwwoo..",
".owwwwwwwwwwwwo.",
"obbwwwwwwwwwwbbo",
"obbwwwwwwwwwwbbo",
"obbwwewwwwewwbbo",
"obbwwwwnnwwwwbbo",
"obbwwddddddwwbbo",
"obbwwwppppwwwbbo",
"obbwwwwwwwwwwbbo",
".bbwwwwwwwwwwbb.",
".owwwwwwwwwwwwo.",
"..owwo..owwo....",
"................",
"................",
]
wdog_happy2 = [
"................",
"....oooooooo....",
"..oowwwwwwwwoo..",
".owwwwwwwwwwwwo.",
"obbwwwwwwwwwwbbo",
"obbwwwwwwwwwwbbo",
"obbwwewwwwewwbbo",
"obbwwwwnnwwwwbbo",
"obbwwddddwwwwbbo",
"obbwwwwwwwwwwbbo",
"obbwwwwwwwwwwbbo",
".bbwwwwwwwwwwbb.",
".owwwwwwwwwwwwo.",
"..owwo..owwo....",
"................",
"................",
]
wdog_sad = [
"................",
"....oooooooo....",
"..oowwwwwwwwoo..",
".owwwwwwwwwwwwo.",
"obbwwwwwwwwwwbbo",
"obbwwwwwwwwwwbbo",
"obbwwewwwwewwbbo",
"obbwwwwnnwwwwbbo",
"obbdwwwwwwwwdbbo",
".bbdwwwwwwwwdbb.",
"obbwwwwwwwwwwbbo",
".bbwwwwwwwwwwbb.",
".owwwwwwwwwwwwo.",
"..owwo..owwo....",
"................",
"................",
]
wdog_eat1 = [
"................",
"....oooooooo....",
"..oowwwwwwwwoo..",
".owwwwwwwwwwwwo.",
"obbwwwwwwwwwwbbo",
"obbwwwwwwwwwwbbo",
"obbwwewwwwewwbbo",
"obbwddddddddwbbo",
"obbwdppppppdwbbo",
"obbwwwwwwwwwwbbo",
"obbwwwwwwwwwwbbo",
".bbwwwwwwwwwwbb.",
".owwwwwwwwwwwwo.",
"..owwo..owwo....",
"................",
"................",
]
wdog_eat2 = [
"................",
"....oooooooo....",
"..oowwwwwwwwoo..",
".owwwwwwwwwwwwo.",
"obbwwwwwwwwwwbbo",
"obbwwwwwwwwwwbbo",
"obbwwewwwwewwbbo",
"obbwwwwnnwwwwbbo",
"obbwwwwddwwwwbbo",
"obbwwwwwwwwwwbbo",
"obbwwwwwwwwwwbbo",
".bbwwwwwwwwwwbb.",
".owwwwwwwwwwwwo.",
"..owwo..owwo....",
"................",
"................",
]
wdog_sleep = [
"................",
"....oooooooo....",
"..oowwwwwwwwoo..",
".owwwwwwwwwwwwo.",
"obbwwwwwwwwwwbbo",
"obbwwwwwwwwwwbbo",
"obbweewwwweewbbo",
"obbwwwwnnwwwwbbo",
"obbwwwwwwwwwwbbo",
"obbwwwwwwwwwwbbo",
"obbwwwwwwwwwwbbo",
".bbwwwwwwwwwwbb.",
".owwwwwwwwwwwwo.",
"..owwo..owwo....",
"................",
"................",
]
wdog_sick = [
"................",
"....oooooooo....",
"..oowwwwwwwwoo..",
".owwwwwwwwwwwwo.",
"obbwwwwwwwwwwbbo",
"obbwwwwwwwwwwbbo",
"obbwewewwewewbbo",
"obbwwwwnnwwwwbbo",
"obbwwwwwwwwwppbo",
".bbwwwwwwwwwppb.",
"obbwwwwwwwwwwbbo",
".bbwwwwwwwwwwbb.",
".owwwwwwwwwwwwo.",
"..owwo..owwo....",
"................",
"................",
]
wdog_dead = [
".....oyyyyo.....",
"....oyyyyyyo....",
"..oowwwwwwwwoo..",
".owwwwwwwwwwwwo.",
"obbwwwwwwwwwwbbo",
"obbwwwwwwwwwwbbo",
"obbweewwwweewbbo",
"obbwwwwnnwwwwbbo",
"obbwwwwddwwwwbbo",
"ccbwwwwwwwwwwbcc",
".ccwwwwwwwwwwcc.",
"..ccwwwwwwwwcc..",
".owwwwwwwwwwwwo.",
"..owwo..owwo....",
"................",
"................",
]
WHITE_DOG_FRAMES = [wdog_idle1, wdog_idle2, wdog_happy1, wdog_happy2,
                    wdog_sad, wdog_eat1, wdog_eat2, wdog_sleep,
                    wdog_sick, wdog_dead]

# ---- poop 14x12
POOP = {'o': (58, 40, 30, 255), 'p': (122, 78, 42, 255), 'h': (186, 140, 92, 255)}
poop1 = [
"..............",
"......oo......",
".....oppo.....",
"....opphpo....",
"...oppppppo...",
"..oppppppppo..",
".oppppppppppo.",
"opppphpppppppo",
"oppppppppppppo",
".oooooooooooo.",
"..............",
"..............",
]

# ---- food 12x12: 0 = drumstick meal, 1 = berry snack
FOOD = {'o': (58, 40, 30, 255), 'm': (190, 90, 50, 255), 'h': (240, 150, 90, 255),
        'w': (245, 240, 225, 255), 'r': (215, 60, 70, 255), 'g': (90, 170, 80, 255),
        'd': (150, 40, 50, 255)}
meal = [
"............",
".......oo...",
"......owwo..",
"..ooooowo...",
".ommmmo.o...",
".omhmmmo....",
".ommmmmmo...",
".ommmmmmo...",
"..ommmmo....",
"...ommmo....",
"....ooo.....",
"............",
]
snack = [
"............",
".....og.....",
"....oggo....",
"..oorrroo...",
".orrrrrrro..",
".orrhrrrro..",
".orrrrrrro..",
".orrrrrrro..",
"..orrrrro...",
"...oorro....",
"............",
"............",
]

# ---- icons 12x12
ICON = {'o': (58, 50, 60, 255), 'w': (250, 246, 235, 255), 'y': (250, 210, 80, 255),
        'r': (215, 60, 70, 255), 'b': (90, 140, 220, 255), 'g': (90, 170, 80, 255),
        'd': (58, 50, 60, 255)}
icon_food = [   # apple
"............",
".....gg.....",
"....ggo.....",
"..oooooo....",
".orrrrrro...",
".orrrrrrro..",
".orrrrrrro..",
".orrrrrrro..",
"..orrrrro...",
"...oooo.....",
"............",
"............",
]
icon_light = [  # bulb
"....oooo....",
"...oyyyyo...",
"..oyyyyyyo..",
"..oyyyyyyo..",
"..oyyyyyyo..",
"...oyyyyo...",
"....oyyo....",
"....owwo....",
"....owwo....",
".....oo.....",
"............",
"............",
]
icon_play = [   # ball
"............",
"...oooooo...",
"..owwwwwwo..",
".owbbwwbbwo.",
".owwwwwwwwo.",
".obwwwwwwbo.",
".owwwwwwwwo.",
".owbbwwbbwo.",
"..owwwwwwo..",
"...oooooo...",
"............",
"............",
]
icon_med = [    # capsule
"............",
"............",
"............",
"..oooooooo..",
".owwwwrrrro.",
".owwwrrrrro.",
".owwwwrrrro.",
"..oooooooo..",
"............",
"............",
"............",
"............",
]
icon_bath = [   # droplet
"............",
".....o......",
"....obo.....",
"....obbo....",
"...obbbo....",
"..obwbbbo...",
"..obbbbo....",
"..obbbbo....",
"...obbbo....",
"....ooo.....",
"............",
"............",
]
icon_stat = [   # bar chart
"............",
"..........g.",
"..........g.",
"......g...g.",
"......g.g.g.",
"..g...g.g.g.",
"..g.g.g.g.g.",
"oooooooooooo",
"............",
"............",
"............",
"............",
]
icon_disc = [   # smiley
"............",
"...oooooo...",
"..owwwwwwo..",
".owdwwwdwo..",
".owwwwwwwwo.",
".owwwwwwwwo.",
".owdwwwwdwo.",
"..owdddwo...",
"...owwwwo...",
"....oooo....",
"............",
"............",
]
icon_attn = [   # !
"....oo......",
"...oooo.....",
"...oooo.....",
"...oooo.....",
"....oo......",
"............",
"....oo......",
"...oooo.....",
"....oo......",
"............",
"............",
"............",
]
ICONS = [icon_food, icon_light, icon_play, icon_med,
         icon_bath, icon_stat, icon_disc, icon_attn]

# ---- hearts 7x6: 0 full, 1 empty
HEART = {'o': (58, 50, 60, 255), 'r': (225, 60, 80, 255)}
heart_full = [
".oo.oo.",
"orrooro",
"orrrrro",
".orrrro",
"..orro.",
"...o...",
]
heart_empty = [
".oo.oo.",
"o..o..o",
"o.....o",
".o...o.",
"..o.o..",
"...o...",
]

# ---- ball 8x8 (fetch mini-game)
BALL = {'o': (58, 50, 60, 255), 'w': (250, 246, 235, 255), 'r': (215, 60, 70, 255)}
ball1 = [
"..oooo..",
".owwwwo.",
"owrwwrwo",
"owwwwwwo",
"owwwwwwo",
"owrwwrwo",
".owwwwo.",
"..oooo..",
]

# ---- arrows 10x8: 0 left, 1 right
ARROW = {'o': (58, 50, 60, 255)}
arrow_l = [
"...oo.....",
"..oo......",
".oo.......",
"oooooooooo",
"oooooooooo",
".oo.......",
"..oo......",
"...oo.....",
]
arrow_r = [
".....oo...",
"......oo..",
".......oo.",
"oooooooooo",
"oooooooooo",
".......oo.",
"......oo..",
".....oo...",
]

# ---- tiny font 4x7 (white -> tinted at draw time)
F_ON = {'#': (255, 255, 255, 255)}
FONT = {
 '0': ["###.", "#..#", "#..#", "#..#", "#..#", "#..#", ".###"],
 '1': ["..#.", ".##.", "..#.", "..#.", "..#.", "..#.", ".###"],
 '2': ["###.", "...#", "...#", "..#.", ".#..", "#...", "####"],
 '3': ["###.", "...#", "..#.", "..#.", "...#", "...#", "###."],
 '4': ["#..#", "#..#", "#..#", "####", "...#", "...#", "...#"],
 '5': ["####", "#...", "###.", "...#", "...#", "#..#", ".##."],
 '6': [".###", "#...", "####", "#..#", "#..#", "#..#", ".##."],
 '7': ["####", "...#", "..#.", "..#.", ".#..", ".#..", ".#.."],
 '8': [".##.", "#..#", "#..#", ".##.", "#..#", "#..#", ".##."],
 '9': [".##.", "#..#", "#..#", ".###", "...#", "...#", "###."],
 '!': ["..#.", "..#.", "..#.", "..#.", "..#.", "....", "..#."],
 '?': ["###.", "...#", "...#", "..#.", "..#.", "....", "..#."],
 'A': [".##.", "#..#", "#..#", "####", "#..#", "#..#", "#..#"],
 'B': ["###.", "#..#", "#..#", "###.", "#..#", "#..#", "###."],
 'C': [".###", "#...", "#...", "#...", "#...", "#...", ".###"],
 'E': ["####", "#...", "###.", "#...", "#...", "#...", "####"],
 'G': [".###", "#...", "#...", "#.##", "#..#", "#..#", ".###"],
 'H': ["#..#", "#..#", "#..#", "####", "#..#", "#..#", "#..#"],
 'I': ["###.", "..#.", "..#.", "..#.", "..#.", "..#.", "###."],
 'K': ["#..#", "#..#", "#.#.", "##..", "#.#.", "#..#", "#..#"],
 'O': [".##.", "#..#", "#..#", "#..#", "#..#", "#..#", ".##."],
 'P': ["###.", "#..#", "#..#", "###.", "#...", "#...", "#..."],
 'R': ["###.", "#..#", "#..#", "###.", "#.#.", "#..#", "#..#"],
 'S': [".###", "#...", "#...", ".##.", "...#", "...#", "###."],
 'T': ["####", "..#.", "..#.", "..#.", "..#.", "..#.", "..#."],
 'W': ["#..#", "#..#", "#..#", "#..#", "####", "#..#", "#..#"],
 'Z': ["####", "...#", "..#.", ".#..", "#...", "#...", "####"],
 'D': ["##..", "#.#.", "#..#", "#..#", "#..#", "#.#.", "##.."],
 'X': ["#..#", "#..#", ".##.", ".##.", ".##.", "#..#", "#..#"],
 'Y': ["#..#", "#..#", ".##.", "..#.", "..#.", "..#.", "..#."],
}
FCHARS = "0123456789!?ABCEGHIKOPRSTWZDXY"
assert all(c in FONT for c in FCHARS)
FONT_FRAMES = [FONT[c] for c in FCHARS]

# ================================================================ build
def dump_reference_art():
    """Render both dog variants to art/ with readable file names —
    reference sheets for hand-editing. These are NOT game resources."""
    for folder_name, frames, palette in (
            ("spr_dog_white", WHITE_DOG_FRAMES, WHITE_DOG),
            ("spr_dog_red", DOG_FRAMES, DOG)):
        adir = os.path.join(ROOT, "art", folder_name)
        if os.path.isdir(adir):
            shutil.rmtree(adir)
        ensure(adir)
        for i, grid in enumerate(frames):
            gw, gh, px = grid_to_pixels(grid, palette)
            write_png(os.path.join(adir, f"{i:02d}_{DOG_FRAME_NAMES[i]}.png"),
                      gw, gh, px)

def main():
    make_sprite("spr_dog", DOG_FRAMES, DOG, 16, 16)
    make_sprite("spr_poop", [poop1], POOP, 14, 12)
    make_sprite("spr_food", [meal, snack], FOOD, 12, 12)
    make_sprite("spr_icons", ICONS, ICON, 12, 12)
    make_sprite("spr_heart", [heart_full, heart_empty], HEART, 7, 6)
    make_sprite("spr_arrow", [arrow_l, arrow_r], ARROW, 10, 8)
    make_sprite("spr_ball", [ball1], BALL, 8, 8)
    make_sprite("spr_font", FONT_FRAMES, F_ON, 4, 7)

    make_sound("snd_move",   lambda p: synth(p, [(1500, 0.035)]))
    make_sound("snd_confirm",lambda p: synth(p, [(2400, 0.06)]))
    make_sound("snd_cancel", lambda p: synth(p, [(700, 0.09)]))
    make_sound("snd_call",   lambda p: synth(p, [(1800, 0.05), (0, 0.06), (1800, 0.05)]))
    make_sound("snd_eat",    lambda p: synth(p, [(800, 0.05), (0, 0.03), (600, 0.05),
                                                 (0, 0.03), (900, 0.06)]))
    make_sound("snd_happy",  lambda p: synth(p, [(1320, 0.08), (1660, 0.08), (1980, 0.14)]))
    make_sound("snd_sad",    lambda p: synth(p, [(660, 0.12), (440, 0.2)]))
    make_sound("snd_sick",   lambda p: synth(p, [(500, 0.07), (400, 0.07), (500, 0.07), (380, 0.12)]))
    make_sound("snd_flush",  lambda p: synth_noise(p, 0.6))
    make_sound("snd_sleep",  lambda p: synth(p, [(880, 0.15), (660, 0.25)]))
    make_sound("snd_death",  lambda p: synth(p, [(880, 0.15), (660, 0.15), (440, 0.15), (220, 0.5)]))
    make_sound("snd_born",   lambda p: synth(p, [(660, 0.08), (880, 0.08), (1100, 0.08), (1320, 0.16)]))
    make_sound("snd_bgm",     synth_bgm)

    dump_reference_art()

    write_object()
    write_script()
    write_room()
    write_options()
    write_yyp()
    print("done ->", ROOT)

def res_entry(name, path):
    return {"id": {"name": name, "path": path}}

RESOURCES = [
    ("spr_dog", "sprites/spr_dog/spr_dog.yy"),
    ("spr_poop", "sprites/spr_poop/spr_poop.yy"),
    ("spr_food", "sprites/spr_food/spr_food.yy"),
    ("spr_icons", "sprites/spr_icons/spr_icons.yy"),
    ("spr_heart", "sprites/spr_heart/spr_heart.yy"),
    ("spr_arrow", "sprites/spr_arrow/spr_arrow.yy"),
    ("spr_ball", "sprites/spr_ball/spr_ball.yy"),
    ("spr_font", "sprites/spr_font/spr_font.yy"),
    ("snd_move", "sounds/snd_move/snd_move.yy"),
    ("snd_confirm", "sounds/snd_confirm/snd_confirm.yy"),
    ("snd_cancel", "sounds/snd_cancel/snd_cancel.yy"),
    ("snd_call", "sounds/snd_call/snd_call.yy"),
    ("snd_eat", "sounds/snd_eat/snd_eat.yy"),
    ("snd_happy", "sounds/snd_happy/snd_happy.yy"),
    ("snd_sad", "sounds/snd_sad/snd_sad.yy"),
    ("snd_sick", "sounds/snd_sick/snd_sick.yy"),
    ("snd_flush", "sounds/snd_flush/snd_flush.yy"),
    ("snd_sleep", "sounds/snd_sleep/snd_sleep.yy"),
    ("snd_death", "sounds/snd_death/snd_death.yy"),
    ("snd_born", "sounds/snd_born/snd_born.yy"),
    ("snd_bgm", "sounds/snd_bgm/snd_bgm.yy"),
    ("scr_ui", "scripts/scr_ui/scr_ui.yy"),
    ("obj_game", "objects/obj_game/obj_game.yy"),
    ("Room1", "rooms/Room1/Room1.yy"),
]

def folder(name):
    return {"$GMFolder": "", "%Name": name, "name": name,
            "folderPath": f"folders/{name}.yy",
            "resourceType": "GMFolder", "resourceVersion": "2.0"}

def write_yyp():
    yyp = {
        "$GMProject": "v1", "%Name": PROJECT_NAME, "name": PROJECT_NAME,
        "AudioGroups": [{"$GMAudioGroup": "v1", "%Name": "audiogroup_default",
                         "exportDir": "", "name": "audiogroup_default",
                         "resourceType": "GMAudioGroup", "resourceVersion": "2.0",
                         "targets": -1}],
        "configs": {"children": [], "name": "Default"},
        "defaultScriptType": 0,
        "Folders": [],
        "ForcedPrefabProjectReferences": [],
        "IncludedFiles": [], "isEcma": False, "LibraryEmitters": [],
        "MetaData": {},
        "resources": [res_entry(n, p) for n, p in RESOURCES],
        "resourceType": "GMProject", "resourceVersion": "2.0",
        "RoomOrderNodes": [{"roomId": {"name": "Room1",
                                     "path": "rooms/Room1/Room1.yy"}}],
        "templateType": None,
        "TextureGroups": [{"$GMTextureGroup": "", "%Name": "Default",
                           "autocrop": True, "border": 4, "compressFormat": "none",
                           "customOptions": "", "directory": "",
                           "groupParent": None, "isScaled": False,
                           "loadType": "default", "mipsToGenerate": 0,
                           "name": "Default", "resourceType": "GMTextureGroup",
                           "resourceVersion": "2.0", "targets": -1}]}
    save_json(os.path.join(ROOT, PROJECT_NAME + ".yyp"), yyp)
    save_json(os.path.join(ROOT, PROJECT_NAME + ".resource_order"),
              {"FolderOrderSettings": [], "ResourceOrderSettings": []})

def gm_event(etype, enum):
    return {"$GMEvent": "v1", "%Name": "", "collisionObjectId": None,
            "eventNum": enum, "eventType": etype, "isDnD": False, "name": "",
            "resourceType": "GMEvent", "resourceVersion": "2.0"}

def write_object():
    yy = {
        "$GMObject": "", "%Name": "obj_game", "name": "obj_game",
        "eventList": [gm_event(0, 0), gm_event(3, 0), gm_event(8, 0)],
        "managed": True, "overriddenProperties": [],
        "parent": {"name": PROJECT_NAME, "path": PROJECT_NAME + ".yyp"},
        "parentObjectId": None, "persistent": False,
        "physicsAngularDamping": 0.1, "physicsDensity": 0.5,
        "physicsFriction": 0.2, "physicsGroup": 1, "physicsKinematic": False,
        "physicsLinearDamping": 0.1, "physicsObject": False,
        "physicsRestitution": 0.1, "physicsSensor": False, "physicsShape": 1,
        "physicsShapePoints": [], "physicsStartAwake": True,
        "properties": [],
        "resourceType": "GMObject", "resourceVersion": "2.0",
        "solid": False,
        "spriteId": {"name": "spr_dog", "path": "sprites/spr_dog/spr_dog.yy"},
        "spriteMaskId": None, "visible": True}
    save_json(os.path.join(ROOT, "objects", "obj_game", "obj_game.yy"), yy)

def write_script():
    yy = {"$GMScript": "v1", "%Name": "scr_ui", "isCompatibility": False,
          "isDnD": False, "name": "scr_ui",
          "parent": {"name": PROJECT_NAME, "path": PROJECT_NAME + ".yyp"},
          "resourceType": "GMScript", "resourceVersion": "2.0"}
    save_json(os.path.join(ROOT, "scripts", "scr_ui", "scr_ui.yy"), yy)

INST = "inst_" + uuid.uuid5(uuid.NAMESPACE_URL, "gotchi:room:inst").hex[:12]

def _view(wv=1366, hv=768, wp=1366, hp=768, vis=False):
    return {"hborder": 32, "hport": hp, "hspeed": -1, "hview": hv,
            "inherit": False, "objectId": None, "vborder": 32,
            "visible": vis, "vspeed": -1, "wport": wp, "wview": wv,
            "xport": 0, "xview": 0, "yport": 0, "yview": 0}

def write_room():
    yy = {
        "$GMRoom": "v1", "%Name": "Room1", "name": "Room1",
        "creationCodeFile": "", "inheritCode": False,
        "inheritCreationOrder": False, "inheritLayers": False,
        "instanceCreationOrder": [{"name": INST, "path": "rooms/Room1/Room1.yy"}],
        "isDnd": False,
        "layers": [
            {"$GMRInstanceLayer": "", "%Name": "Instances", "name": "Instances",
             "depth": 0, "effectEnabled": True, "effectType": None,
             "gridX": 32, "gridY": 32, "hierarchyFrozen": False,
             "inheritLayerDepth": False, "inheritLayerSettings": False,
             "inheritSubLayers": True, "inheritVisibility": True,
             "instances": [{
                 "$GMRInstance": "v4", "%Name": INST, "name": INST,
                 "colour": 4294967295, "frozen": False, "hasCreationCode": False,
                 "ignore": False, "imageIndex": 0, "imageSpeed": 1.0,
                 "inheritCode": False, "inheritedItemId": None,
                 "inheritItemSettings": False, "isDnd": False,
                 "objectId": {"name": "obj_game",
                              "path": "objects/obj_game/obj_game.yy"},
                 "properties": [], "resourceType": "GMRInstance",
                 "resourceVersion": "2.0", "rotation": 0.0,
                 "scaleX": 1.0, "scaleY": 1.0, "x": 0.0, "y": 0.0}],
             "layers": [], "properties": [],
             "resourceType": "GMRInstanceLayer", "resourceVersion": "2.0",
             "userdefinedDepth": False, "visible": True},
            {"$GMRBackgroundLayer": "", "%Name": "Background",
             "animationFPS": 15.0, "animationSpeedType": 0,
             "colour": 4278190080, "depth": 100, "effectEnabled": True,
             "effectType": None, "gridX": 32, "gridY": 32,
             "hierarchyFrozen": False, "hspeed": 0.0, "htiled": False,
             "inheritLayerDepth": False, "inheritLayerSettings": False,
             "inheritSubLayers": True, "inheritVisibility": True,
             "layers": [], "name": "Background", "properties": [],
             "resourceType": "GMRBackgroundLayer", "resourceVersion": "2.0",
             "spriteId": None, "stretch": False, "userdefinedAnimFPS": False,
             "userdefinedDepth": False, "visible": True, "vspeed": 0.0,
             "vtiled": False, "x": 0, "y": 0}],
        "parent": {"name": PROJECT_NAME, "path": PROJECT_NAME + ".yyp"},
        "parentRoom": None,
        "physicsSettings": {
            "inheritPhysicsSettings": False, "PhysicsWorld": False,
            "PhysicsWorldGravityX": 0.0, "PhysicsWorldGravityY": 10.0,
            "PhysicsWorldPixToMetres": 0.1},
        "resourceType": "GMRoom", "resourceVersion": "2.0",
        "roomSettings": {"Height": 280, "inheritRoomSettings": False,
                         "persistent": False, "Width": 240},
        "sequenceId": None,
        "views": [_view(240, 280, 720, 840, True)] + [_view() for _ in range(7)],
        "viewSettings": {"clearDisplayBuffer": True, "clearViewBackground": False,
                         "enableViews": True, "inheritViewSettings": False},
        "volume": 1.0}
    save_json(os.path.join(ROOT, "rooms", "Room1", "Room1.yy"), yy)

def write_options():
    main = {
        "$GMMainOptions": "v5", "%Name": "Main", "name": "Main",
        "option_allow_instance_change": True,
        "option_audio_error_behaviour": False,
        "option_draw_colour": 255,
        "option_gameid": sguid("opt", "gameid"),
        "option_legacy_primitive_drawing": False,
        "option_remove_unused_assets": False,
        "option_author": "", "option_collision_compatibility": False,
        "option_copy_on_write_enabled": False, "option_gameguid": sguid("opt", "gameguid"),
        "option_game_speed": 60, "option_legacy_json_parsing": True,
        "option_legacy_number_conversion": False,
        "option_legacy_other_behaviour": False,
        "option_mips_for_3d_textures": False,
        "option_sci_usesci": False, "option_spine_licence": False,
        "option_steam_app_id": "0", "option_template_description": "",
        "option_template_icon": "${base_options_dir}/main/template_icon.png",
        "option_template_image": "${base_options_dir}/main/template_image.png",
        "option_window_colour": 255,
        "resourceType": "GMMainOptions", "resourceVersion": "2.0"}
    win = {
        "$GMWindowsOptions": "v2", "%Name": "Windows", "name": "Windows",
        "option_windows_allow_fullscreen_switching": False,
        "option_windows_borderless": False,
        "option_windows_company_info": "",
        "option_windows_copyright_info": "",
        "option_windows_copy_exe_to_dest": False,
        "option_windows_d3dswapeffectdiscard": False,
        "option_windows_use_raw_mouse": False,
        "option_windows_description_info": "Classic Tamagotchi - Dog",
        "option_windows_disable_sandbox": False,
        "option_windows_display_cursor": True,
        "option_windows_display_name": "Gotchi - Tamagotchi Dog",
        "option_windows_enable_steam": False,
        "option_windows_executable_name": "${project_name}.exe",
        "option_windows_icon": "${base_options_dir}/windows/icons/icon.ico",
        "option_windows_installer_finished": "${base_options_dir}/windows/installer/finished.bmp",
        "option_windows_installer_header": "${base_options_dir}/windows/installer/header.bmp",
        "option_windows_interpolate_pixels": False,
        "option_windows_license": "${base_options_dir}/windows/installer/license.txt",
        "option_windows_nsis_file": "${base_options_dir}/windows/installer/nsis_script.nsi",
        "option_windows_product_info": "",
        "option_windows_resize_window": False,
        "option_windows_save_location": 0, "option_windows_scale": 0,
        "option_windows_sleep_margin": 10,
        "option_windows_splash_screen": "${base_options_dir}/windows/splash/splash.png",
        "option_windows_start_fullscreen": False,
        "option_windows_steam_use_alternative_launcher": False,
        "option_windows_texture_page": "2048x2048",
        "option_windows_use_splash": False,
        "option_windows_version": "1.0.0.0", "option_windows_vsync": False,
        "resourceType": "GMWindowsOptions", "resourceVersion": "2.0"}
    save_json(os.path.join(ROOT, "options", "main", "options_main.yy"), main)
    save_json(os.path.join(ROOT, "options", "windows", "options_windows.yy"), win)

if __name__ == "__main__":
    main()
