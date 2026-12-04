#!/usr/bin/env python3
"""Fix Lambda1VR view models: silent sounds, and a shell left floating on the shotgun.

- The revolver (models/v_357.mdl, the same file in all three games) has no event in its reload animation: the stock
  model plays weapons/357_reload1.wav from it (event 5004 at frame 70), and the game code's own fallback
  (CPython::m_flSoundDelay) never fires because nothing counts it down.
- Opposing Force's Desert Eagle, M40A1 and M249 animations play sounds that exist nowhere (de_*.wav, scout_*.wav,
  SAW_*_new.wav, from the models' original mod). They get the stock Opposing Force sounds, at the stock frames.
  The game code plays these animations by index, so a Lambda sequence stands in for the stock one at the same index.
- Draw sounds: stock Half-Life / Opposing Force draw their weapons silently (Shock Roach aside). Lambda1VR's models
  give some a draw sound, but six point at files that exist nowhere (Desert Eagle draw_medium/de_slidepull, shotgun
  m3_pump, M249 SAW_bolt, egon/gauss_draw, a broken Displacer path). In VR a weapon coming to hand silently feels
  off, so the silent and broken ones get an existing game sound at frame 1 of their draw sequence (Lambda1VR's own
  sound set included: t_m4_boltpull, m3_pump).
- The shotgun (Counter-Strike's M3, v_shotgun.mdl) has a loose shell mesh on the M3_SHELL bone that the hand carried
  into the loading port in CS. Without the CS hands, its parked position between reloads hangs visibly below the grip
  (start_reload/reload/pump move it about 12 units away and back). The shell mesh moves into its own body part with
  an empty alternative (SPLIT_MESH), so the client DLL shows it only while the reload carries it to the port (body
  1 = hidden). (Emptying its mesh, as before, also took it out of the reload.)
- Opposing Force's Spore Launcher (v_spore_launcher.mdl) has the same loose part: the spore the hand carries into the
  gun on reload (body part spore_reference, bone Sphere01) hangs below it. Emptying its mesh also took it out of the
  reload, where it rides into the mouth, so its body part gets a second, empty submodel instead (EMPTY_SUBMODEL):
  the client DLL shows the spore only while reload_load plays (body 1 = hidden, 0 = shown).
- Opposing Force's Shock Roach (a custom kitbash, v_shock.mdl) has a small loose plate (6 triangles) floating below
  the front of the gun. It shares its mesh with the barrel, so only its triangle commands are dropped: the mesh's
  command stream is rewritten without them (shorter, so it fits in place) and numtris lowered.

Usage: patch-weapon-models.py [ROOT]   (default ~/Games/lambda1vr-pc; patches valve, bshift, gearbox)
Run by install-linux-steamvr.sh on every install. Writes MODEL.orig once, then replaces the model via a new file
+ rename (safe while the game runs). Idempotent. A sequence whose events are neither the expected old ones nor the
new ones (a changed model) is left alone and reported."""
import os, struct, sys, wave

ROOT = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else "~/Games/lambda1vr-pc")
DE_OLD = ["weapons/de_clipout.wav", "weapons/de_clipin.wav", "weapons/de_sliderelease.wav"]
SCOUT_OLD = ["weapons/scout_clipout.wav", "weapons/scout_clipin.wav", "weapons/scout_clipin.wav"]
# (games, model) -> sequence -> (sounds it has now, [(frame, sound)] it gets)
RULES = {
    (("valve", "bshift", "gearbox"), "v_357.mdl"): {
        "reload": ([], [(70, "weapons/357_reload1.wav")]),
        "draw": ([], [(1, "items/gunpickup2.wav")]),  # not 357_cock1: that is the empty-gun click
    },
    (("valve", "bshift", "gearbox"), "v_9mmhandgun.mdl"): {"deploy": ([], [(1, "items/gunpickup2.wav")])},
    (("valve", "bshift", "gearbox"), "v_crossbow.mdl"): {
        "draw1": ([], [(1, "items/gunpickup2.wav")]),
        "draw2": ([], [(1, "items/gunpickup2.wav")]),
    },
    (("valve", "bshift", "gearbox"), "v_egon.mdl"): {"draw": (["weapons/egon_draw.wav"], [(1, "items/gunpickup2.wav")])},
    (("valve", "bshift", "gearbox"), "v_gauss.mdl"): {"draw": (["weapons/gauss_draw.wav"], [(1, "items/gunpickup2.wav")])},
    # the model's own pump sound (Lambda1VR ships it), written with a backslash path
    (("valve", "bshift", "gearbox"), "v_shotgun.mdl"): {"draw": (["weapons\\m3_pump.wav"], [(1, "weapons/m3_pump.wav")])},
    (("gearbox",), "v_displacer.mdl"): {
        # its own spin-up hum, shortened (DERIVED_SOUNDS): a mechanical energy gun (alienweap_draw sounded organic)
        "draw": (["../materials/sound/weapons/displancer/draw.wav"], [(1, "weapons/displacer_draw.wav")]),
    },
    (("gearbox",), "v_spore_launcher.mdl"): {"draw1": ([], [(1, "weapons/alienweap_draw.wav")])},
    (("gearbox",), "v_knife.mdl"): {"draw": ([], [(1, "weapons/cbar_draw.wav")])},
    (("gearbox",), "v_pipe_wrench.mdl"): {"draw": ([], [(1, "weapons/cbar_draw.wav")])},
    (("gearbox",), "v_desert_eagle.mdl"): {
        # stock: reload / reload_noshot, desert_eagle_reload.wav at frame 1
        "reload_1": (DE_OLD, [(1, "weapons/desert_eagle_reload.wav")]),
        "reload_2": (DE_OLD, [(1, "weapons/desert_eagle_reload.wav")]),
        "draw2_1": (["weapons/draw_medium.wav", "weapons/de_slidepull.wav"], [(1, "items/gunpickup2.wav")]),
        "draw2_2": (["weapons/draw_medium.wav", "weapons/de_slidepull.wav"], [(1, "items/gunpickup2.wav")]),
    },
    (("gearbox",), "v_m40a1.mdl"): {
        # empty magazine: stock reload1 (first_seq) then reload2 (second_seq); here index 5, the stock reload2, is a
        # 2-frame idle, so reload_1 carries both (second_seq where first_seq, 2.08 s, ends)
        "reload_1": (SCOUT_OLD, [(1, "weapons/sniper_reload_first_seq.wav"), (104, "weapons/sniper_reload_second_seq.wav")]),
        # rounds left: stock reload3, first_seq only
        "reload_2": (SCOUT_OLD, [(1, "weapons/sniper_reload_first_seq.wav")]),
        "draw": ([], [(1, "weapons/t_m4_boltpull.wav")]),  # sniper_bolt1 sounded far away
    },
    (("gearbox",), "v_saw.mdl"): {
        # stock index 2 (M249_LAUNCH) saw_reload.wav at frame 1, index 3 (M249_RELOAD1) saw_reload2.wav at frame 0
        "reload1_1": (["weapons/SAW_reload_new.wav"], [(1, "weapons/saw_reload.wav")]),
        "reload1_2": (["weapons/SAW_reload2_new.wav"], [(0, "weapons/saw_reload2.wav")]),
        "draw": (["weapons/SAW_bolt.wav"], [(1, "weapons/saw_reload2.wav")]),
    },
}
# (games, model) -> [(texture of the mesh to hide, its triangle count[, studio model it is in])]
HIDE = {
}
# (games, model) -> [(studio model name, texture, vertex count, vertex centre in bone space, mesh triangles before)]
# A piece = triangle commands sharing vertices; it is found by its vertices' count and centre.
DROP = {
    (("gearbox",), "v_shock.mdl"): [("shock_ref1", "wpn_gauss.bmp", 8, (6.22, -26.80, -11.78), 1123)],
}
# game -> {new sound: (source sound, seconds kept, fade-out seconds)}, cut from the game's own sounds (8/16-bit PCM)
DERIVED_SOUNDS = {
    "gearbox": {"weapons/displacer_draw.wav": ("weapons/displacer_spin.wav", 0.55, 0.15)},  # the 1.15 s hum was long
}
# (games, model) -> [(studio model, texture of the mesh moved into a new body part "shell" + an empty alternative)]
SPLIT_MESH = {
    (("valve", "bshift", "gearbox"), "v_shotgun.mdl"): [("PR1", "SHELL.bmp")],
}
# (games, model) -> [body part whose studio model gets an empty alternative after it]
EMPTY_SUBMODEL = {
    (("gearbox",), "v_spore_launcher.mdl"): ["spore_reference"],
}
SEQ_SIZE = 176   # mstudioseqdesc_t
EVENT_SIZE = 76  # mstudioevent_t: frame, event, type, options[64]
CL_EVENT_SOUND = 5004


def sound_events(data, numevents, index):
    out = []
    for e in range(numevents):
        frame, event = struct.unpack_from("<2i", data, index + e * EVENT_SIZE)
        if event == CL_EVENT_SOUND:
            opts = data[index + e * EVENT_SIZE + 12: index + (e + 1) * EVENT_SIZE].split(b"\0")[0].decode(errors="replace")
            out.append((frame, opts))
    return out


def hide_meshes(data, meshes):
    """Empty each mesh drawn with one of the given textures. Returns (data, hidden, problems)."""
    data = bytearray(data)
    numtex, texindex = struct.unpack_from("<2i", data, 180)
    numskinref, _, skinindex = struct.unpack_from("<3i", data, 192)
    textures = [data[texindex + 80 * i: texindex + 80 * i + 64].split(b"\0")[0].decode() for i in range(numtex)]
    numbodyparts, bodypartindex = struct.unpack_from("<2i", data, 204)
    hidden, problems = [], []
    for texture, tris, *only in meshes:
        found = False
        for b in range(numbodyparts):
            nummodels, _, modelindex = struct.unpack_from("<3i", data, bodypartindex + 76 * b + 64)
            for m in range(nummodels):
                name = data[modelindex + 112 * m: modelindex + 112 * m + 64].split(b"\0")[0].decode()
                if only and name != only[0]:
                    continue
                nummesh, meshindex = struct.unpack_from("<2i", data, modelindex + 112 * m + 72)
                for k in range(nummesh):
                    o = meshindex + 20 * k
                    numtris, triindex, skinref = struct.unpack_from("<3i", data, o)
                    tex = struct.unpack_from("<h", data, skinindex + 2 * skinref)[0] if skinref < numskinref else -1
                    if not 0 <= tex < numtex or textures[tex] != texture:
                        continue
                    found = True
                    if numtris == tris:
                        struct.pack_into("<i", data, o, 0)
                        struct.pack_into("<h", data, triindex, 0)  # end of the triangle commands
                        hidden.append(texture)
                    elif numtris != 0 or struct.unpack_from("<h", data, triindex)[0] != 0:
                        problems.append(f"{texture} mesh has {numtris} triangles, expected {tris}")
        if not found:
            problems.append(f"no mesh with texture {texture}")
    return bytes(data), hidden, problems


def tricmds(data, offset):
    """[(command count, [vertex indices], raw bytes)] up to the 0 terminator."""
    out = []
    while True:
        count = struct.unpack_from("<h", data, offset)[0]
        if count == 0:
            return out
        size = 2 + abs(count) * 8
        verts = [struct.unpack_from("<h", data, offset + 2 + 8 * k)[0] for k in range(abs(count))]
        out.append((count, verts, bytes(data[offset:offset + size])))
        offset += size


def drop_pieces(data, pieces):
    """Remove loose pieces from shared meshes. Returns (data, dropped, problems)."""
    data = bytearray(data)
    numtex, texindex = struct.unpack_from("<2i", data, 180)
    numskinref, _, skinindex = struct.unpack_from("<3i", data, 192)
    textures = [data[texindex + 80 * i: texindex + 80 * i + 64].split(b"\0")[0].decode() for i in range(numtex)]
    numbodyparts, bodypartindex = struct.unpack_from("<2i", data, 204)
    models = {}
    for b in range(numbodyparts):
        nummodels, _, modelindex = struct.unpack_from("<3i", data, bodypartindex + 76 * b + 64)
        for m in range(nummodels):
            o = modelindex + 112 * m
            models[data[o:o + 64].split(b"\0")[0].decode()] = o
    dropped, problems = [], []
    for name, texture, nverts, centre, tris in pieces:
        if name not in models:
            problems.append(f"no studio model {name}")
            continue
        nummesh, meshindex, numverts, _, vertindex = struct.unpack_from("<5i", data, models[name] + 72)
        mesh = None
        for k in range(nummesh):
            o = meshindex + 20 * k
            skinref = struct.unpack_from("<i", data, o + 8)[0]
            tex = struct.unpack_from("<h", data, skinindex + 2 * skinref)[0] if skinref < numskinref else -1
            if 0 <= tex < numtex and textures[tex] == texture:
                mesh = o
        if mesh is None:
            problems.append(f"{name}: no {texture} mesh")
            continue
        numtris, triindex = struct.unpack_from("<2i", data, mesh)
        cmds = tricmds(data, triindex)
        parent = {}
        def root(v):
            while parent.setdefault(v, v) != v:
                v = parent[v]
            return v
        for _, verts, _ in cmds:
            for a, b in zip(verts, verts[1:]):
                parent[root(a)] = root(b)
        groups = {}
        for i, (_, verts, _) in enumerate(cmds):
            groups.setdefault(root(verts[0]), []).append(i)
        drop = None
        for members in groups.values():
            verts = sorted({v for i in members for v in cmds[i][1]})
            if len(verts) != nverts:
                continue
            pos = [struct.unpack_from("<3f", data, vertindex + 12 * v) for v in verts]
            if all(abs(sum(p[a] for p in pos) / nverts - centre[a]) < 0.05 for a in range(3)):
                drop = set(members)
        if drop is None:
            if numtris != tris:
                continue  # already dropped
            problems.append(f"{name}: loose piece not found")
            continue
        if numtris != tris:
            problems.append(f"{name} {texture} mesh has {numtris} triangles, expected {tris}")
            continue
        gone = sum(abs(cmds[i][0]) - 2 for i in drop)
        stream = b"".join(raw for i, (_, _, raw) in enumerate(cmds) if i not in drop) + b"\0\0"
        data[triindex:triindex + len(stream)] = stream
        struct.pack_into("<i", data, mesh, numtris - gone)
        dropped.append(f"{name} ({gone} triangles)")
    return bytes(data), dropped, problems


def split_mesh(data, splits):
    """Move a mesh at either end of a studio model's mesh list into a new body part "shell" (that mesh / empty).
    Returns (data, split, problems)."""
    data = bytearray(data)
    numtex, texindex = struct.unpack_from("<2i", data, 180)
    numskinref, _, skinindex = struct.unpack_from("<3i", data, 192)
    textures = [data[texindex + 80 * i: texindex + 80 * i + 64].split(b"\0")[0].decode() for i in range(numtex)]
    numbodyparts, bodypartindex = struct.unpack_from("<2i", data, 204)
    done, problems = [], []
    if any(data[bodypartindex + 76 * b: bodypartindex + 76 * b + 64].split(b"\0")[0] == b"shell" for b in range(numbodyparts)):
        return bytes(data), done, problems  # split before
    for name, texture in splits:
        target = None
        for b in range(numbodyparts):
            nummodels, _, modelindex = struct.unpack_from("<3i", data, bodypartindex + 76 * b + 64)
            for m in range(nummodels):
                o = modelindex + 112 * m
                if data[o:o + 64].split(b"\0")[0].decode() == name:
                    target = o
        if target is None:
            problems.append(f"no studio model {name}")
            continue
        nummesh, meshindex = struct.unpack_from("<2i", data, target + 72)
        ks = [k for k in range(nummesh) if textures[struct.unpack_from("<h", data, skinindex + 2 * struct.unpack_from("<i", data, meshindex + 20 * k + 8)[0])[0]] == texture]
        if len(ks) != 1 or ks[0] not in (0, nummesh - 1) or nummesh < 2:
            problems.append(f"{name}: {texture} is not one mesh at an end of {nummesh}")
            continue
        k = ks[0]
        shell = bytearray(data[target:target + 112])
        shell[0:64] = b"shell".ljust(64, b"\0")
        struct.pack_into("<2i", shell, 72, 1, meshindex + 20 * k)
        struct.pack_into("<2i", data, target + 72, nummesh - 1, meshindex + ( 20 if k == 0 else 0 ))
        data += b"\0" * (-len(data) % 4)
        models = len(data)
        empty = bytearray(112)
        empty[0:5] = b"empty"
        data += shell + empty
        base = 1
        for b in range(numbodyparts):
            base *= struct.unpack_from("<i", data, bodypartindex + 76 * b + 64)[0]
        parts = len(data)
        data += data[bodypartindex: bodypartindex + 76 * numbodyparts]
        part = bytearray(76)
        part[0:5] = b"shell"
        struct.pack_into("<3i", part, 64, 2, base, models)
        data += part
        numbodyparts += 1
        bodypartindex = parts
        struct.pack_into("<2i", data, 204, numbodyparts, bodypartindex)
        done.append(f"{name} {texture}")
    struct.pack_into("<i", data, 72, len(data))  # studiohdr_t.length
    return bytes(data), done, problems


def add_empty_submodel(data, parts):
    """Give a one-model body part an empty second model. Returns (data, added, problems)."""
    data = bytearray(data)
    numbodyparts, bodypartindex = struct.unpack_from("<2i", data, 204)
    added, problems = [], []
    for part in parts:
        found = False
        for b in range(numbodyparts):
            o = bodypartindex + 76 * b
            nummodels, base, modelindex = struct.unpack_from("<3i", data, o + 64)
            first = data[modelindex: modelindex + 64].split(b"\0")[0].decode()
            if first != part:
                continue
            found = True
            if nummodels == 2 and data[modelindex + 112: modelindex + 112 + 64].split(b"\0")[0] == b"empty":
                break  # done before
            if nummodels != 1:
                problems.append(f"{part} has {nummodels} models, expected 1")
                break
            data += b"\0" * (-len(data) % 4)
            index = len(data)
            empty = bytearray(112)
            empty[0:5] = b"empty"
            data += data[modelindex: modelindex + 112] + empty  # the old model keeps its (absolute) data offsets
            struct.pack_into("<3i", data, o + 64, 2, base, index)
            added.append(part)
        if not found:
            problems.append(f"no body part {part}")
    struct.pack_into("<i", data, 72, len(data))  # studiohdr_t.length
    return bytes(data), added, problems


def patch(data, rules):
    """Write each changed sequence's new event list at the end of the file. Returns (data, changed, problems)."""
    data = bytearray(data)
    numseq, seqindex = struct.unpack_from("<2i", data, 164)
    changed, problems = [], []
    for i in range(numseq):
        o = seqindex + i * SEQ_SIZE
        label = data[o:o + 32].split(b"\0")[0].decode().lower()
        if label not in rules:
            continue
        old, new = rules[label]
        numevents, index = struct.unpack_from("<2i", data, o + 48)
        have = sound_events(data, numevents, index)
        if have == new and numevents == len(new):
            continue
        if [s for _, s in have] != old or numevents != len(old):
            problems.append(f"{label} has {[s for _, s in have] or 'no events'}, expected {old or 'none'}")
            continue
        data += b"\0" * (-len(data) % 4)
        index = len(data)
        for frame, sound in new:
            data += struct.pack("<3i64s", frame, CL_EVENT_SOUND, 0, sound.encode())
        struct.pack_into("<2i", data, o + 48, len(new), index)
        changed.append(label)
    struct.pack_into("<i", data, 72, len(data))  # studiohdr_t.length
    return bytes(data), changed, problems


def apply(games, model, fix, done_text, changed_text):
    for game in games:
        path = os.path.join(ROOT, game, "models", model)
        name = os.path.relpath(path, ROOT)
        if not os.path.isfile(path):
            continue
        data = open(path, "rb").read()
        if data[:4] != b"IDST":
            print(f"  {name}: not a studio model, skipped")
            continue
        new, changed, problems = fix(data)
        for problem in problems:
            print(f"  {name}: {problem} - left alone")
        if not changed:
            if not problems:
                print(f"  {name}: {done_text}")
            continue
        if not os.path.exists(path + ".orig"):
            open(path + ".orig", "wb").write(data)
        open(path + ".new", "wb").write(new)
        os.replace(path + ".new", path)
        print(f"  {name}: {changed_text} {', '.join(changed)} (original kept as .orig)")


def derive_sounds():
    for game, sounds in DERIVED_SOUNDS.items():
        for name, (source, keep, fade) in sounds.items():
            out = os.path.join(ROOT, game, "sound", name)
            src = os.path.join(ROOT, game, "sound", source)
            if os.path.exists(out):
                print(f"  {game}/sound/{name}: already made")
                continue
            if not os.path.isfile(src):
                print(f"  {game}/sound/{source}: missing - {name} not made")
                continue
            with wave.open(src, "rb") as w:
                params = w.getparams()
                frames = bytearray(w.readframes(min(w.getnframes(), int(keep * w.getframerate()))))
            width = params.sampwidth * params.nchannels
            count = len(frames) // width
            fade_frames = min(count, int(fade * params.framerate))
            for i in range(count - fade_frames, count):
                gain = ( count - i ) / fade_frames
                for c in range(params.nchannels):
                    o = i * width + c * params.sampwidth
                    if params.sampwidth == 1:  # unsigned, silence = 128
                        frames[o] = int(128 + ( frames[o] - 128 ) * gain)
                    else:
                        struct.pack_into("<h", frames, o, int(struct.unpack_from("<h", frames, o)[0] * gain))
            with wave.open(out + ".new", "wb") as w:
                w.setparams(params)
                w.writeframes(bytes(frames))
            os.replace(out + ".new", out)
            print(f"  {game}/sound/{name}: made from {source} ({count / params.framerate:.2f} s)")


derive_sounds()
for (games, model), rules in RULES.items():
    apply(games, model, lambda data: patch(data, rules), "sounds already in place", "sound events set for")
for (games, model), meshes in HIDE.items():
    apply(games, model, lambda data: hide_meshes(data, meshes), "stray meshes already hidden", "hidden mesh")
for (games, model), splits in SPLIT_MESH.items():
    apply(games, model, lambda data: split_mesh(data, splits), "meshes already split", "split into its own body part:")
for (games, model), parts in EMPTY_SUBMODEL.items():
    apply(games, model, lambda data: add_empty_submodel(data, parts), "empty submodels already in place", "empty submodel for")
for (games, model), pieces in DROP.items():
    apply(games, model, lambda data: drop_pieces(data, pieces), "loose pieces already dropped", "dropped loose piece")
