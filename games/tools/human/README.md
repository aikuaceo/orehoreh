# tools/human — people for all games: bodies, one skeleton, uniforms, 129 clips

Everything is CC0 (MakeHuman/MPFB2 base mesh, KayKit motions for the `kk` clips) or our own work.
Python: `/opt/art/bin/python -I`. Only `body.py` needs Blender (`test/heavy`), the rest is numpy. Building a new outfit takes 30–90 s: `test/calc`. Making its meshes again takes 5 s.

```python
import sys; sys.path.insert(0, '/work/games/tools/human')
```
Ready files for the games and the viewer: `art/human/pub/` (`index.json` lists everything with durations, speeds and hit times).

## 1. Rules that never change
- Metres, **+Y up, the person looks to +Z, +X is the person's left**. Quaternions x y z w.
- **58 bones**: the 53 names of MPFB's *game_engine* rig (`Root pelvis spine_01 … ball_r`), 4 twist bones (`upperarm_twist_01_l/r`, `lowerarm_twist_01_l/r`) and the socket **`weapon_r`** (child of `hand_r`).
- Rest frames: torso, neck and head have no rotation; in arms and legs **Y runs along the bone and a positive turn round X bends the joint**. Hand: Y to the fingers, Z out of the palm.
- **`weapon_r`: Z = muzzle or blade tip, Y = up (sights), X = left side, origin = where the right hand holds.** Rifle (metres): butt z −.275, trigger z +.055, left hand z ≈ +.33 (submachine gun +.225), bore y +.055, line of sight y ≈ +.088. Sword: blade +Z, edge −Y, left hand z −.105. Shovel, axe, pickaxe, hammer: handle along Z, head at +Z.
- All men share one skeleton of 1.68 m, so every clip fits every man; the real height is a scale of the whole character: `people.get('man_eu').scale`. Woman, old people and the child have their own proportions and their own clip files.

## 2. Bodies
`man_kr man_eu man_af man_tr man_sea woman_kr elder_man_kr elder_woman_kr child_kr` — levels `near mid far`, parts `head hands body feet`.
```python
import people
m = people.mesh('man_kr', 'near', ('head', 'hands'))      # dict(v, tri, n, uv, W (n,58), src)   uv = MakeHuman layout, uv='own' = our layout with a big face
e = people.eyes('man_kr')                                  # two eye balls
people.outer_body()                                        # full-detail skin without mouth and eye-socket inside; eyes='shut' closes the eyes too
```
Same triangles for all nine bodies at each level (one face texture layout, one LOD table). Head: near 1,900 / mid 860 / far 330 triangles. Normals come from the full face, not from the reduced one.

## 3. Uniforms and clothes
| name | what | people it is meant for |
|---|---|---|
| `field` | HBT/OG-107 shirt and trousers, combat boots | ROK, US, UN in summer |
| `m43` | field jacket M1943/M1951, buckle boots | ROK, US, UN in spring, autumn, winter |
| `parka` | long hooded parka | winter 1950–53 |
| `quilted` | padded cotton uniform | Chinese volunteers in winter (dye it off-white for the snow side) |
| `summer` | thin cotton uniform, wrap leggings | Chinese volunteers in summer |
| `tunic` | stand-collar tunic, breeches, wrap leggings | North Korean army in summer |
| `student` | black school uniform with brass buttons, wrap leggings | volunteer students 1950 |
| `hanbok` | white jeogori with ribbons, baji tied at the ankles, rubber shoes | villagers, porters (put the A-frame on top) |
| `chima` | white jeogori, long dark skirt | village women (base body `woman_kr`) |

```python
import dress
o = dress.load('field', 'man_eu')          # fits every body, same textures
o.parts                                     # ['jacket', 'trousers', 'boots'] (chima: jacket, skirt, boots)
m = o.mesh('near', 'jacket')                # dict(v, tri, n, uv, W); levels near mid far
s = o.skin('near', ('head', 'hands'))       # what is still visible of the body: continues 5 cm under collars and cuffs, pushed below the real cloth, never pokes through
o.tex['jacket']                             # {'c','n','ao': webp paths}: colour (with folds and dirt), normal (OpenGL, +Y), occlusion
o.info['rough']['jacket'], o.info['tris']
dress.write('field', 'man_eu', 'x.json')    # dressed character as one packed GLB with nodes near / mid / far (about 510 KB, 240 KB gzipped; the textures stay beside it, about 300 KB per outfit)
```
Typical weight: jacket 1,750 / 780 / 300 triangles, trousers 700 / 340 / 160, boots 740 / 290 / 90, plus head and hands 2,400 / 1,100 / 430.
Openings (cuffs, hem, boot tops) have their own rim, lining and dark bottom, so `FrontSide` is enough. Skin and trousers that a jacket or a boot hides are cut away, 3–6 cm of them stay behind the edge and lie a little deeper.
**Belts:** jackets that soldiers wear with a belt (`field tunic m43 summer parka quilted`) have small gathered folds and a shadow where the belt lies: **1.012 m above the ground** on the 1.68 m person. Below it the skirt of the jacket stands 1.2 cm wider.
**Other colours:** multiply the colour texture (`material.color`) or repaint: `new = old / mean(old) * wanted`; wear and folds stay.
**three.js by hand:** `tex.flipY = false; mat.normalScale.set(1, -1)` (textures that GLTFLoader reads are right by themselves).

A new outfit = pattern → hanging the cloth → drawing the tailoring → crisp folds (copy `summer()` in `dress.py`, add it to `OUTFITS`, then the command below). It goes to `art/human/pub/outfits/<name>/` (`mesh.npz`, `info.json`, three webp per part):
```bash
CALC_WAIT=2700 test/calc /opt/art/bin/python -I tools/human/dress.py name            # pattern unchanged: keeps the pictures, makes only the meshes again (5 s)
CALC_WAIT=2700 test/calc /opt/art/bin/python -I tools/human/dress.py name --paint    # everything new
/opt/art/bin/python -I tools/human/relit.py name - look.jpg 'near idle_guard .3 pelvis 1.6 .2 2.2 40' 'near idle_guard .3 spine_02 .35 .05 .9 40'      # look at it with its folds, no browser and no Blender needed
```
From Python: `dress.build(name, paint=True | 'auto' | 'keep')`.
**How strong the folds look** is one line per outfit in `dress.py`: `CRISP = dict(name=(k, km, kc, even, flat))`: `k` = small creases (1 soft … 1.6 crisp cotton), `km` = broad folds (above .2 it looks like silk), `kc` = paler ridges and darker valleys, `even` = how much painted shadow and dirt is taken out of sleeves and trousers (0 … 1; below .5 they look like camouflage from afar), `flat` = height of the relief (quilting .6). `BELT = dict(name=1.)` = depth of the folds at the belt. They are applied once, to freshly painted pictures (`bake.finish`): after a change run with `--paint`.
```python
T = cloth.sew(cloth.trousers(who, loose=.022, bottom='tuck', boot=.34))            # bottom: tuck | straight | band (tied)   cut='breeches'
Tl, Th = cloth.drape(T)                                                             # light mesh, fine mesh with real folds
J = cloth.sew(cloth.jacket(who, over=[T], loose=.018, length=.14, collar='fold', cuff='open', belt=True, waist=.45, blouse=1.3))      # collar: fold | stand | hood   length: how far below the hip line
Jl, Jh = cloth.drape(J, over=[Tl])
B = cloth.sew(cloth.boots(who, height=.34))
def jc(c): c.seams(); c.placket(buttons=(1.375, 1.275, 1.175)); c.pocket((.085, 1.30), .11, .125, flap=.045)      # points in metres on the body, x + = the person's left
Part('jacket', Jl, Jh, jc, (1500, 700, 300), 1024, (.48, .47, .32), [Tl], mud=.6)
```
Also: `cloth.skirt(...)` for skirts and coats, `cloth.strip(...)` for ribbons and straps, `quilt=.05` + `c.quilt(...)` for padded cloth, `c.paint(mask, colour)` for another cloth on the same part.

## 4. In Blender
```python
import body                                                                # run with: test/heavy /opt/art/bin/python -I my_char.py
body.reset(); arm = body.armature('man')                                   # man woman elder_man elder_woman child
parts = body.outfit_objects('field', 'man_kr', 'near', arm)                # {'jacket': obj, 'trousers': obj, 'boots': obj, 'skin': obj} with textures
head  = body.skin_object('man_kr', 'near', ('head', 'hands'), arm, body.material('skin', (.45, .33, .25), .7))      # a bare head to work on
eyes  = body.eye_object('man_kr', arm, body.material('eye', (.7, .68, .64), .25))
helmet = body.mesh_object('helmet', dict(v=v, tri=t, W=W), arm, mat)       # W (n,58): 1 in column rig.IDX['head']
body.export_glb('soldier.json', [*parts.values(), eyes, helmet], arm)       # .json = packed for loadGLB of shared/bin.js
```
Stiff things (helmet, pack, canteen) need no weights: export them as own GLB and hang them on the bone in the game.

## 5. Weapon in the hand
Model it with the origin at the neck of the stock, Z = muzzle, Y = sights. Then in the game:
```js
soldier.getObjectByName('weapon_r').add(rifle);      // nothing else; the clips move the socket when the weapon leaves the hand for a moment (reload, slung, one hand)
```
`props.get('rifle')` (also smg lmg sword mg mortar shell grenade stick_grenade bugle stretcher shovel pickaxe axe hammer …) gives stand-ins with the right measures. Grips: `grips.GRIP`; the hand points of every aiming clip lie within 1 cm of the grip points.

## 6. Clips
```bash
/opt/art/bin/python -I tools/human/lib.py clips man g2/assets/chars/anims.json idle_guard,walk_patrol,run,stand_aim      # chosen clips of one skeleton (names or groups: g2 g3 crowd civ kk all; new=old renames)
```
One file per skeleton is enough for all characters of a game (bones are found by name). All 129 for men: `pub/clips_man.json` (2.9 MB); sets with the names each game uses: `pub/set_*.json` (list in `sets.py`).
```js
const lib = await loadGLB(loader, 'assets/chars/anims.json'), clips = Object.fromEntries(lib.animations.map(a => [a.name, a]));
const a = mixer.clipAction(clips.run), u = clips.run.userData;      // {speed, loop, dur, hit, slash, release, events, steps, prop, end}
if (u.speed) a.timeScale = realSpeed / u.speed;                     // no sliding feet: every walk and run knows its own speed in m/s
if (!u.loop) { a.setLoop(THREE.LoopOnce); a.clampWhenFinished = true }
```
`hit` = moments of the blow (s), `release` = the grenade leaves the hand, `events` = named moments (`mag_out`, `bolt` …), `steps` = foot falls, `end` = pose the clip ends in (`lie`, `stand`).
Keys are not evenly spaced: dense in a blow, sparse in a hold (largest error 5–20 mm in the fastest frames), so never step through them by index: always sample by time, as `AnimationMixer` does.
Falls (`fall_back fall_front fall_side`) end lying still: switch a ragdoll on at about 60 % if you have one, or simply keep the last frame.

**Making or changing clips.** A clip is a Python function with key poses for pelvis, chest, head, feet and weapon; the solver does legs, arms, wrists and twist (`anim.Ctl`, helpers in `moves.py`). Look at it as film strip:
```python
import clips, check, people
a = clips.build('walk_patrol', people.get_rig('man')); check.strip(a, 'x.jpg', 10, ('side', 'q'), prop='rifle'); print(check.measure(a))
```
Your own file with clips (nothing in my files has to change): `tools/human/clips_yours.py`
```python
import sys; sys.path.insert(0, '/work/games/tools/human')
from clips import clip; from rig import *; from anim import *; from moves import *; from clips4 import feet_path, legs_free; import lib
@clip('my_kick', 'mine')                                   # name, group
def my_kick(R):
    s = start(R, 'my_kick', .52)                           # length in s; loop=True for loops. s.t = times at 60 fps
    s.guard = 0                                             # knees, feet and hands never go under the ground (height 0)
    seq(s, [(0,   dict(pel=(0, -.09, 0),  pr=(-24, 6, 0), ch=(-28, 14, 0), hd=(0, 5, 0))),      # pel = pelvis shift (m), pr/ch/hd = (yaw, pitch, roll) of pelvis, chest, head
            (.12, dict(pel=(.05, -.03, .02), pr=(58, -12, 18), ch=(26, -10, 14), hd=(0, 4, 0)), 'a'), (.20, dict(pel=(.05, -.03, .02), pr=(60, -12, 18), ch=(28, -10, 14), hd=(0, 4, 0))),  # mode of a key: s smooth (default), f settle, l corner, h hold until the next key, a arrive at full speed and stop, d leave at full speed
            (.52, dict(pel=(0, -.09, 0),  pr=(-24, 6, 0), ch=(-28, 14, 0), hd=(0, 5, 0)))])
    feet_path(s, [(0, (.10, .10, 6, 0)), (.10, (.10, .10, 60, 14)), (.24, (.10, .10, 60, 10)), (.44, (.10, .10, 6, 0))], [(0, (-.15, -.2, 40, 6))])      # feet on the ground, left and right: (x, z, yaw out, roll[, height]); roll > 0 heel up, < 0 toes up
    legs_free(s, [(0, (0, 0, 0, 0, 0, 0, 0))], [(0, (-10, 10, 10, 50, 0, 0, 0)), (.07, (60, 30, 10, 110, -30, 0, 0)), (.12, (96, 40, 40, 6, -40, 0, 0), 'a'), (.20, (94, 40, 40, 10, -40, 0, 0)), (.30, (60, 24, 10, 100, -10, 0, 0)), (.44, (0, 10, 10, 40, 0, 0, 0))],
              dict(l=[(0, 1)], r=[(0, 1), (.04, 0), (.36, 0), (.46, 1)]))      # the kicking leg without ground: (lift forward, to the side, turn out, knee, ankle, ...); weights 1 = foot on the ground, 0 = free
    fit_legs(s, 8)                                          # keeps the hips inside the reach of the standing leg
    s.hand['l'].fk[:] = (40, 20, 20, 60, 0, -10, 0)         # arm without target: lift forward, to the side, turn, elbow, forearm turn, wrist bend, wrist side
    s.fingers('l', 'fist'); s.fingers('r', 'fist')
    s.meta.update(hit=.12, events=[[.12, 'hit']]); return s
if __name__ == '__main__': lib.write_clips('g3/assets/chars/clips_yours.json', 'man', {'combo1': 'my_kick'})
```
Solver switches per hand: `s.hand['r'].steady = True` calms an elbow that jumps while both hands swing a weapon, `s.hand['r'].flip = K(t, …)` in degrees turns the weapon round in the fist (180 = blade out of the little-finger side, to drive it into the ground).
Curves: `K(t, [(time, value[, mode]), …][, period])`; hand to a point: `reach(s, 'r', [(t, 'chest', (x, y, z), (finger direction, palm direction))])`; many worked examples in `clips4.py` (sword) and `clips5.py` (rifle, gestures).
**KayKit motions:** `a = retarget.convert('Digging', tool='shovel')` turns any of the 132 clips of the pack into our skeleton (legs by IK with feet that stand still, hands on the tool). Ready as `dig pick chop hammer saw work sneak pickup walk_back standup`. Standing feet drift 0-2.9 cm in 24 of 27 other clips tried (`Walking_B`, `Death_A`, `Sit_Chair_StandUp` 3.6-5.3 cm).
Settings that help: `step=.5, high=.6` (the pack takes very long strides, always use it for walks and runs), `adduct=24` (arms nearer to the body), `up, bend` (deeper squat and bow), `touch=('r', .045, 0, .17)` (the right finger tips go down to 4.5 cm above the ground, 17 cm further forward: picking something up), `clear=.025` (how high a foot passes over the ground).
`retarget.py list`, `retarget.py strip <clip>`; to keep a new one add a line to `clips_kk.py` and run `retarget.py store`.

## 7. Crowds
```python
import crowd, sets
crowd.reduce('soldier.json', 'soldier_crowd.json')                                     # 24 joints, 2 weights per vertex, hands closed round the weapon; all clips still fit
crowd.bones('man', sets.G3_CROWD, 'crowd.bones.json', fps=20, once=sets.CROWD_ONCE)    # bone matrices per frame: 16 clips = 510 frames = 383 KB  (recommended)
crowd.vat('soldier_crowd.json', 'man', sets.G3_CROWD, 'crowd.vat.json', fps=15, once=sets.CROWD_ONCE)      # position + normal per vertex and frame: 715 vertices x 384 frames = 3.2 MB
```
Bone file → `vatFrom` of `g3/js/core/vat.js` (or run `bakeVat` on the reduced GLB and the clip file in the browser, no file needed):
```js
const j = await (await fetch('crowd.bones.json')).json(), q = new Int16Array(Uint8Array.from(atob(j.b64), c => c.charCodeAt(0)).buffer), d = new Float32Array(q.length);
for (let i = 0; i < q.length; i += 12) { for (let r = 0; r < 3; r++) { for (let c = 0; c < 3; c++) d[i + r*4 + c] = q[i + r*3 + c] * j.rot; d[i + r*4 + 3] = q[i + 9 + r] * j.pos } }
const vat = vatFrom({data: d, bones: j.bones, frames: j.frames, fps: j.fps, clips: j.clips});      // clips: {run: {start, count, dur, loop, speed}}
```
Vertex file: `b64` = uint16 x3 per vertex and frame inside the box `min..max`, `n64` = int8 x3 normals; row = frame, column = `gl_VertexID`; mix two frames for smooth motion.
```glsl
vec3 p = mix(min, max, texelFetch(uPos, ivec2(gl_VertexID, frame), 0).xyz);      // RGB16 as normalised unsigned short, or RGBA32F filled in JS
```

**Other proportions** (short legs, big shoes): the clips assume the feet of the real body, so bigger shoes dip into the ground (crowd of game 3: 2.8 cm in every step). After your own forward kinematics:
```python
import legfit
P, Q = S.fk(lq, pel, None, wpn)                                   # S = your rig.Rig with other joint places
P, Q = legfit.lift(P, Q, S, sole=(-.079, .125, .231))             # z of heel, ball and tip of the finished shoe in the rest pose; lifts the ankle, solves hip and knee again, nothing above the legs changes
```
Judge walking by the point that carries (lowest point of the sole), not by heel and middle of the foot: those lift while the foot rolls and look like 10 % sliding.

## 8. Looking at things
- `node test/serve.mjs shared 8300` → `/human_view.html?body=man_kr&outfit=quilted&lod=near&clip=run` (`&t=.2` one moment, `&bare=1` no panel); in tests `window.__game.show({body, outfit, lod, clip, t, view, zoom})`.
- `relit.py <outfit> <person or -> out.jpg '<level> <clip> <time> <bone> <camera x y z from the bone> <field of view> [height]' …`: dressed people with normal maps, drawn by numpy in 1–2 s each.
- `check.strip(clip, …)`: film strips; `check.measure(clip)`: `slide_cm` drift of the foot while it carries (good: under 2), `toe_cm` the same while only the toes touch at push-off and touch-down (5–10 is normal for a walk), `sink_cm` sole under the ground, `bend_l/r` wrist, `reach_/over_` arm or leg too short for its target.
- `check.clash(clip)`: limbs, head, trunk or weapon that pass through each other, `[(what, cm deep, seconds, worst moment)]`; `check.knees(clip)`: knees that point away from the toes and shins that lean sideways over the foot; `check.bend(clip, 'l')`: wrist angle per frame (under 75 looks natural, up to 95 is normal while a flat hand carries weight). Small film strips do not show such faults: **run these three on every new clip**, all of the library is clean except one 0.08 s touch in `climb`.
- `publish.py [bodies] [clips] [sets] [props] [outfits] [skel=man]` writes `art/human/pub/`.

## 9. Files
`mh.py` base data · `rig.py` skeleton and quaternions · `skin.py` weights · `people.py` bodies and levels · `cloth.py` patterns and cloth simulation (`sim.c`) · `bake.py` folds → textures (`bake.c`, `raster.c`) · `dress.py` outfits · `legfit.py` soles on the ground for other proportions · `anim.py moves.py clips*.py` motions · `retarget.py clips_kk.py` KayKit · `grips.py props.py` hands and stand-in things · `crowd.py` crowds · `glb.py lib.py publish.py sets.py` files · `check.py relit.py raster.py` pictures and measures · `body.py` Blender
