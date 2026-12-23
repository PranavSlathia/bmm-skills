"""Block-character acting rig for the blocky workplace skit style. Blender bpy 4.5. Original models. Front is -Y, units are metres, 30 fps.
Every pose is a set of named channels with a start frame, a length and an ease, so face, head, hands and props can start at different times."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
PI = math.pi; rad = math.radians
cl = lambda x, a=0., b=1.: max(a, min(b, x))
def lin(h): h = h.lstrip('#'); f = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4; return tuple(f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))
EASE = {'out': lambda u: 1 - (1 - cl(u)) ** 3, 'io': lambda u: cl(u) ** 2 * (3 - 2 * cl(u)), 'back': lambda u: 1 + 2.2 * (cl(u) - 1) ** 3 + 1.2 * (cl(u) - 1) ** 2, 'lin': cl, 'snap': lambda u: 1. if u > 0 else 0.}
_m = {}
def mat(c, glow=0.):
    k = (c, glow)
    if k in _m: return _m[k]
    m = bpy.data.materials.new('m'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial')
    if glow: b = t.nodes.new('ShaderNodeEmission'); b.inputs[0].default_value = (*lin(c), 1); b.inputs[1].default_value = glow
    else: b = t.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value = (*lin(c), 1)
    t.links.new(b.outputs[0], o.inputs[0]); _m[k] = m; return m
def link(o): bpy.context.scene.collection.objects.link(o); return o
def empty(loc=(0, 0, 0), parent=None): o = link(bpy.data.objects.new('e', None)); o.location = loc; o.parent = parent; return o
_b = {}
def box(size, loc=(0, 0, 0), m=None, parent=None, rot=(0, 0, 0), taper=1.):
    k = (tuple(round(v, 4) for v in size), taper)
    if k not in _b:
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        for v in bm.verts:
            if v.co.z > 0: v.co.x *= taper; v.co.y *= taper
        me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); me.materials.append(None); _b[k] = me
    o = link(bpy.data.objects.new('b', _b[k])); o.location = loc; o.rotation_euler = rot; o.parent = parent; o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mat(m) if isinstance(m, str) else m; return o
def text(s, h, loc, c, font, parent=None, rot=(PI / 2, 0, 0), glow=1., align='CENTER'):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.font = bpy.data.fonts.load(font, check_existing=True); cu.size = h; cu.align_x = align; cu.align_y = 'CENTER'; o = link(bpy.data.objects.new('t', cu)); cu.materials.append(mat(c, glow)); o.location = loc; o.rotation_euler = rot; o.parent = parent; return o
def noise(f, seed, rate): return math.sin(f * rate + seed) * .6 + math.sin(f * rate * 1.7 + seed * 2.3) * .4

REST = dict(x=0., y=0., turn=0., lean=0., side=0., twist=0., hp=0., hy=0., hr=0., gx=0., gz=0., lid=1., bh=0., ba=0., mw=1., smile=0.)
HAND = dict(p=(0., -.10, -.02), f=(0., -.15, -1.), n=(1., 0., 0.), curl=.35, idx=.35)
SA, SB = .29, .27                                                     # upper arm, forearm
class Actor:
    def __init__(s, skin='#c98a5e', top='#f3efe6', legs='#232a44', shoe='#1b1a20', screen=None, seed=1, sleeve=None, brow='#2a1a16'):
        s.seed = seed; s.screen = screen; s.root = empty(); s.hip = empty((0, 0, .72), s.root); s.head = empty((0, 0, .66), s.hip); s.k = {}; s.lines = []; s.blinks = []
        box((.60, .34, .62), (0, 0, .31), top, s.hip, taper=.92); box((.61, .35, .05), (0, 0, .0), '#1b1a20', s.hip); box((.20, .18, .10), (0, 0, .64), skin, s.hip)
        for x in (-.155, .155): box((.27, .29, .62), (x, 0, .36), legs, s.root); box((.28, .42, .12), (x, -.05, .06), shoe, s.root)
        s.hd = box((.64, .58, .58), (0, 0, .30), skin, s.head)
        fm = lambda c: mat(c, 1.6) if screen else mat(c)
        if screen: box((.54, .02, .44), (0, -.292, .31), mat('#12151d'), s.head)
        s.face = []; y = -.306 if screen else -.293
        for sx in (-1, 1):
            e = empty((sx * .125, y, .335), s.head)
            if screen: w = box((.10, .012, .15), (0, 0, 0), fm(screen), e); p = None
            else: w = box((.115, .012, .14), (0, 0, 0), '#fbf8f1', e); p = box((.052, .014, .135), (0, -.004, 0), '#131218', e)
            b = box((.135, .03, .036), (sx * .125, y - .004, .445), fm(screen) if screen else brow, s.head); s.face.append((sx, e, p, b))
        s.my = y; s.mo = empty((0, y, .125), s.head); s.mi = box((1, .012, 1), (0, 0, 0), fm(screen) if screen else '#4a1220', s.mo)
        s.te = None if screen else box((1, .014, 1), (0, -.002, 0), '#fbf8f1', s.mo); s.to = None if screen else box((1, .014, 1), (0, -.002, 0), '#c4566a', s.mo)
        s.arm = {}
        for sx, n in ((-1, 'R'), (1, 'L')):                           # R is screen left when the actor faces the camera
            u = empty(parent=s.hip); fo = empty(parent=s.hip); h = empty(parent=s.hip); sl = sleeve or top
            box((.17, .19, SA + .06), (0, 0, -SA / 2 + .01), sl, u); box((.15, .17, SB), (0, 0, -SB / 2 + .01), sl, fo); box((.155, .175, .03), (0, 0, -SB + .02), '#e9e2d2', fo)
            box((.15, .07, .14), (0, 0, -.06), skin, h); F = []
            for i in range(4):
                a = empty((-.0565 + i * .0377, 0, -.13), h); box((.033, .055, .075), (0, 0, -.036), skin, a); b = empty((0, 0, -.073), a); box((.031, .052, .065), (0, 0, -.031), skin, b); F.append((a, b))
            th = empty((-sx * .075, -.01, -.05), h); box((.045, .055, .10), (0, 0, -.045), skin, th); s.arm[n] = (sx, u, fo, h, F, th)
            for q, v in HAND.items(): s.k[n + q] = [(0, 0, v, 'snap')]
        for q, v in REST.items(): s.k[q] = [(0, 0, v, 'snap')]
    def key(s, f, dur=8, ease='out', **ch):
        for q, v in ch.items(): s.k[q].append((f, dur, v, ease)); s.k[q].sort(key=lambda a: a[0])
        return s
    def hand(s, f, side, p=None, d=None, n=None, curl=None, idx=None, dur=7, ease='back'):
        for q, v in dict(p=p, f=d, n=n, curl=curl, idx=curl if idx is None else idx).items():
            if v is not None: s.key(f, dur, ease, **{side + q: v})
        return s
    def beat(s, f, face={}, head={}, body={}, hands=(), dur=8):
        """One acting beat, measured order: blink covers the change, face and head go first, body 1 frame later, hands 3 frames later."""
        s.blinks.append(f); s.key(f + 2, 4, 'out', **face); s.key(f, dur, 'back', **head); s.key(f + 1, dur + 2, 'out', **body)
        for h in hands: s.hand(f + 3, dur=dur, **h)
        return s
    def say(s, f, v): s.lines.append((f, v)); return s
    def val(s, q, f):
        v = None
        for f0, d, x, e in s.k[q]:
            if f < f0: break
            u = 1. if d == 0 else EASE[e]((f - f0) / d)
            v = x if v is None or u == 1. else tuple(a + (b - a) * u for a, b in zip(v, x)) if isinstance(x, tuple) else v + (x - v) * u
        return v
    def eval(s, f):
        g = lambda q: s.val(q, f); n = lambda k, r: noise(f, s.seed + k, r)
        s.root.location = (g('x'), g('y'), 0); s.root.rotation_euler = (0, 0, rad(g('turn')))
        s.hip.rotation_euler = (rad(g('lean') + .5 * n(1, .07)), rad(g('side') + .5 * n(2, .05)), rad(g('twist'))); s.hip.scale = (1, 1, 1 + .004 * n(3, .12))
        op = 0.; br = 1500.
        for f0, v in s.lines:
            i = int(f - f0)
            if 0 <= i < v['frames']: op = v['open'][i]; br = v['bright'][i]
        s.head.rotation_euler = (rad(g('hp') + .7 * n(4, .09) - 2.2 * op), rad(g('hr') + .6 * n(5, .06)), rad(g('hy') + .7 * n(6, .05)))
        lid = g('lid')
        for b in s.blinks:                                            # 2 closing, 2 shut, 2 opening
            i = f - b
            if 0 <= i < 6: lid *= (.45, .07, .07, .07, .5, .9)[int(i)]
        gx, gz = g('gx'), g('gz')
        for sx, e, p, b in s.face:
            e.scale = (1, 1, max(.06, lid))
            if p: p.location = (gx * .030, -.004, gz * .02)
            else: e.location = (sx * .125 + gx * .05, s.my, .335 + gz * .04)
            b.location[2] = .445 + .02 * g('bh') + .075 * max(0, g('lid') - 1) + .03 * min(0, g('lid') - 1); b.rotation_euler = (0, rad(sx * g('ba')), 0)
        h = .020 + .135 * op ** 1.1; w = (.135 + .05 * cl((br - 1200) / 2500) - .055 * cl((900 - br) / 600)) * g('mw') if op > .08 else .125 * g('mw')
        s.mi.scale = (w, 1, h); s.mi.rotation_euler = (0, 0, 0)
        if s.te: s.te.scale = (w * .84, 1, max(.001, min(.034, h - .025))); s.te.location[2] = h / 2 - .008 - .5 * min(.034, max(0, h - .025)); s.te.hide_render = h < .035; s.to.scale = (w * .6, 1, .03); s.to.location[2] = -h / 2 + .022; s.to.hide_render = h < .09
        for N, (sx, u, fo, ha, F, th) in s.arm.items():
            S = Vector((sx * .375, 0, .53)); o = g(N + 'p'); T = Vector((sx * (.42 + o[0]), o[1], .06 + o[2])) + Vector((0, 0, .004 * n(7 + sx, .08)))
            d = T - S; L = min(d.length, (SA + SB) * .995); d.normalize(); T = S + d * L; a = (SA * SA - SB * SB + L * L) / (2 * L); hh = math.sqrt(max(0, SA * SA - a * a)); pole = Vector((sx * .55, .75, -.6)); pole -= d * pole.dot(d); pole.normalize(); E = S + d * a + pole * hh
            for ob, A, B in ((u, S, E), (fo, E, T)): ob.location = A; ob.rotation_euler = (B - A).to_track_quat('-Z', 'Y').to_euler()
            fd = Vector(g(N + 'f')); fd.x *= sx; fd.normalize(); pn = Vector(g(N + 'n')); pn.x *= -sx; pn -= fd * pn.dot(fd); pn.normalize(); z = -fd; yv = pn; xv = yv.cross(z); ha.matrix_local = Matrix.Translation(T) @ Matrix((xv, yv, z)).transposed().to_4x4()
            c, ix = g(N + 'curl'), g(N + 'idx'); order = range(4)
            for i in order: q = ix if i == (3 if sx < 0 else 0) else c; F[i][0].rotation_euler = (rad(82 * q), rad((i - 1.5) * 7 * (1 - q)), 0); F[i][1].rotation_euler = (rad(95 * q), 0, 0)
            th.rotation_euler = (rad(35 * c), rad(sx * (38 - 30 * c)), 0)

def setup(w, h, samples=10, bg='#ffffff', amb=.62):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = samples; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 1; c.diffuse_bounces = 1; c.glossy_bounces = 0; c.transmission_bounces = 0
    s.render.use_persistent_data = True; s.view_settings.view_transform = 'Standard'; s.render.resolution_x = w; s.render.resolution_y = h; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 95
    W = bpy.data.worlds.new('w'); s.world = W; W.use_nodes = True; n = W.node_tree.nodes['Background']; n.inputs[0].default_value = (*lin(bg), 1); n.inputs[1].default_value = amb
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 2.1; l.angle = rad(2.5); l.color = (1, .97, .92); o = link(bpy.data.objects.new('sun', l)); o.rotation_euler = (rad(44), rad(-26), 0); return s
def camera():
    c = bpy.data.cameras.new('c'); c.sensor_fit = 'VERTICAL'; o = link(bpy.data.objects.new('c', c)); bpy.context.scene.camera = o; c.clip_start = .05; return o
def aim(c, pos, tgt, fov, roll=0): c.location = pos; c.rotation_euler = ((Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(rad(roll), 3, 'Z')).to_euler(); c.data.angle = rad(fov)
class Caption:
    """Speaker tag and one line in a box. Fixed to the camera. y is the box centre in 1080x1920 pixels."""
    def __init__(s, cam, tag, parts, colour, font, y=1412, w=860, h=140, size=104):
        s.r = empty(parent=cam); u = 1 / 1920.; g = lambda c: mat(c, 1.); D = -.001
        box((w * u, h * u, .0004), (0, 0, 0), g('#fbf5e6'), s.r); box(((w - 10) * u, (h - 10) * u, .0004), (0, 0, .0004), g('#241d36'), s.r)
        tw = (len(tag) * 21 + 40); box((tw * u, 44 * u, .0004), ((-w / 2 + tw / 2) * u, (h / 2 + 20) * u, .0006), g(colour), s.r); text(tag, 50 * u, ((-w / 2 + tw / 2) * u, (h / 2 + 20) * u, .001), '#ffffff', font, s.r, (0, 0, 0))
        X = 0; obs = []
        for t, c in parts: o = text(t, size * u, (0, 0, .001), c, font, s.r, (0, 0, 0), align='LEFT'); bpy.context.view_layer.update(); obs.append((o, X)); X += o.dimensions.x + size * u * .22
        for o, x in obs: o.location[0] = x - (X - size * u * .22) / 2
        s.y = y; s.cam = cam
        for o in s.r.children_recursive: o.visible_shadow = False; o.visible_diffuse = False
    def show(s, on, fov):
        d = .12; H = 2 * d * math.tan(rad(fov) / 2); s.r.scale = (H, H, H); s.r.location = (0, (.5 - s.y / 1920.) * H, -d)
        for o in s.r.children_recursive: o.hide_render = not on
