"""Portfolio renders of ASTANA 24 from the analysis model nodes. Run inside Blender (background)."""
import math, os, sys
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as M

args = sys.argv[sys.argv.index("--") + 1:]
OUT, MODE = os.path.abspath(args[0]), args[1]
ONLY = args[2] if len(args) > 2 else ""
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

XYZ = {n[0]: Vector(c / 1000 for c in n[3:6]) for n in M.NODES}
SOFFIT = -0.135
GROUND = SOFFIT - 6.0


def lin(c):
    return tuple(((v / 255) / 12.92 if v / 255 <= 0.04045 else (((v / 255) + 0.055) / 1.055) ** 2.4) for v in c) + (1.0,)


def material(name, rgb, rough=0.5, metal=0.0, noise=0.0, scale=4.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = lin(rgb)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if noise:
        tc = nt.nodes.new("ShaderNodeNewGeometry")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = scale
        nz.inputs["Detail"].default_value = 6.0
        nt.links.new(tc.outputs["Position"], nz.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        lo = tuple(max(0, v * (1 - noise)) for v in rgb)
        hi = tuple(min(255, v * (1 + noise)) for v in rgb)
        ramp.color_ramp.elements[0].position = 0.3
        ramp.color_ramp.elements[0].color = lin(lo)
        ramp.color_ramp.elements[1].position = 0.7
        ramp.color_ramp.elements[1].color = lin(hi)
        nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return m


STEEL = material("Steel paint", (22, 92, 112), 0.38, 0.25)
STEEL_FAR = material("Steel paint, far truss", (128, 178, 192), 0.45, 0.2)
FRAME = material("Deck framing", (122, 134, 140), 0.45, 0.35)
BRACE = material("Plan bracing", (206, 104, 44), 0.45, 0.2)
CONC = material("Concrete", (178, 176, 170), 0.85, 0.0, 0.07, 3.0)
SURF = material("Surfacing", (74, 72, 70), 0.9, 0.0, 0.12, 30.0)
GALV = material("Galvanised", (176, 182, 188), 0.35, 0.8)
RUBBER = material("Bearing", (30, 30, 32), 0.7)
SNOW = material("Ground", (212, 214, 218), 0.9, 0.0, 0.05, 0.25)
ASPH = material("Asphalt", (56, 57, 60), 0.85, 0.0, 0.14, 8.0)
PAINT = material("Road paint", (232, 232, 224), 0.6)
COAT1 = material("Figure 1", (190, 62, 48), 0.8)
COAT2 = material("Figure 2", (214, 170, 50), 0.8)
DARK = material("Figure dark", (40, 44, 54), 0.8)


def collection(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c


C_STEEL, C_BEAR, C_DECK, C_RAIL, C_SITE = (collection(n) for n in ("Steel structure", "Bearings", "Deck", "Parapets", "Site context"))


def link(name, bm, mat, coll):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def extrude(name, p, q, loop, mat, coll):
    """Prism along p->q with a closed 2D profile (u across, v up)."""
    p, q = Vector(p), Vector(q)
    x = (q - p).normalized()
    up = Vector((0, 0, 1)) if abs(x.z) < 0.99 else Vector((1, 0, 0))
    v = (up - x * up.dot(x)).normalized()
    u = v.cross(x)
    bm = bmesh.new()
    a = [bm.verts.new(p + u * s + v * t) for s, t in loop]
    b = [bm.verts.new(q + u * s + v * t) for s, t in loop]
    n = len(loop)
    for i in range(n):
        bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    return link(name, bm, mat, coll)


def shs_loop(b, t):
    h, r = b / 2000, 1.5 * t / 1000
    pts = []
    for cx, cy, a0 in ((h - r, h - r, 0), (-h + r, h - r, 90), (-h + r, -h + r, 180), (h - r, -h + r, 270)):
        for k in range(5):
            ang = math.radians(a0 + 22.5 * k)
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def i_loop(h, b, tw, tf):
    h, b, tw, tf = h / 2000, b / 2000, tw / 2000, tf / 1000
    return [(-b, -h), (b, -h), (b, -h + tf), (tw, -h + tf), (tw, h - tf), (b, h - tf), (b, h), (-b, h),
            (-b, h - tf), (-tw, h - tf), (-tw, -h + tf), (-b, -h + tf)]


def box(name, x0, x1, y0, y1, z0, z1, mat, coll, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for vert in bm.verts:
        vert.co = Vector(((x0 + x1) / 2 + vert.co.x * (x1 - x0), (y0 + y1) / 2 + vert.co.y * (y1 - y0), (z0 + z1) / 2 + vert.co.z * (z1 - z0)))
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect="EDGES")
    return link(name, bm, mat, coll)


def tube(name, p, q, r, mat, coll, seg=10):
    return extrude(name, p, q, [(r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg)) for k in range(seg)], mat, coll)


# ---------------- steel structure from the analysis model ----------------
IPE = {"CG": (270, 135, 6.6, 10.2), "ST": (160, 82, 5.0, 7.4)}
for m in M.MEMBERS:
    mark, sec = m[1], m[3]
    p, q = XYZ[m[4]].copy(), XYZ[m[5]].copy()
    d = (q - p).normalized()
    if sec in IPE:
        loop = i_loop(*IPE[sec])
        if sec == "ST":            # top of stringer flush with top of cross girder (+135)
            p.z = q.z = 0.135 - 0.080
        extrude(mark, p, q, loop, FRAME, C_STEEL)
        continue
    s = M.SEC[sec]
    i = int(mark.split("-")[-1])
    if sec == "BC":
        if i == 1:
            p -= d * 0.11
        if i == 8:
            q += d * 0.11
    if sec == "TC":
        if i == 1:
            p -= d * 0.07
        if i == 6:
            q += d * 0.07
    extrude(mark, p, q, shs_loop(s["h"], s["t"]), BRACE if sec == "LB" else STEEL, C_STEEL)

for nid in (101, 201, 109, 209):
    c = XYZ[nid]
    box(f"Bearing plate {nid}", c.x - 0.17, c.x + 0.17, c.y - 0.17, c.y + 0.17, -0.105, -0.075, GALV, C_BEAR, 0.004)
    box(f"Bearing pad {nid}", c.x - 0.14, c.x + 0.14, c.y - 0.14, c.y + 0.14, -0.22, -0.105, RUBBER, C_BEAR, 0.012)
    box(f"Bearing plinth {nid}", c.x - 0.22, c.x + 0.22, c.y - 0.22, c.y + 0.22, -0.30, -0.22, CONC, C_BEAR, 0.008)

# ---------------- deck: 150 slab on stringers, 40 surfacing ----------------
box("Deck slab", 0.0, 24.0, -1.60, 1.60, 0.135, 0.285, CONC, C_DECK, 0.006)
box("Walking surface", 0.0, 24.0, -1.50, 1.50, 0.285, 0.325, SURF, C_DECK)

# ---------------- parapets: 1.10 m above the walking surface ----------------
TOP = 0.325 + 1.10
for side in (-1.55, 1.55):
    for k in range(17):
        x = 0.04 + k * (23.92 / 16)
        box("Parapet post", x - 0.025, x + 0.025, side - 0.025, side + 0.025, 0.285, TOP, GALV, C_RAIL, 0.004)
    tube("Handrail", (0.0, side, TOP), (24.0, side, TOP), 0.032, GALV, C_RAIL, 16)
    tube("Bottom rail", (0.0, side, 0.43), (24.0, side, 0.43), 0.018, GALV, C_RAIL)
    for k in range(1, 200):
        x = k * 0.12
        tube("Baluster", (x, side, 0.43), (x, side, TOP - 0.02), 0.008, GALV, C_RAIL, 6)

# ---------------- site context (concept only) ----------------
for x0, x1 in ((-1.50, 0.40), (23.60, 25.50)):
    box("Abutment", x0, x1, -2.15, 2.15, GROUND, -0.30, CONC, C_SITE, 0.04)
    box("Abutment footing", x0 - 0.35, x1 + 0.35, -2.55, 2.55, GROUND, GROUND + 0.30, CONC, C_SITE, 0.03)
box("Ground", -300, 320, -300, 300, GROUND - 0.5, GROUND, SNOW, C_SITE)
box("Road", 4.0, 20.0, -300, 300, GROUND, GROUND + 0.012, ASPH, C_SITE)
for x in (4.35, 19.65):
    box("Edge line", x - 0.07, x + 0.07, -300, 300, GROUND + 0.012, GROUND + 0.016, PAINT, C_SITE)
for x in (11.85, 12.15):
    box("Centre line", x - 0.05, x + 0.05, -300, 300, GROUND + 0.012, GROUND + 0.016, PAINT, C_SITE)
for x in (8.1, 15.9):
    for k in range(-50, 50):
        box("Lane dash", x - 0.06, x + 0.06, k * 6.0, k * 6.0 + 3.0, GROUND + 0.012, GROUND + 0.016, PAINT, C_SITE)
for x in (3.65, 20.15):
    box("Kerb", x, x + 0.2, -300, 300, GROUND, GROUND + 0.15, CONC, C_SITE, 0.02)


def person(x, y, coat, heading=0.0):
    z = 0.325
    ca, sa = math.cos(heading), math.sin(heading)

    def at(dx, dy, dz):
        return (x + dx * ca - dy * sa, y + dx * sa + dy * ca, z + dz)
    for s in (-1, 1):
        tube("Leg", at(s * 0.16, s * 0.10, 0.0), at(0.0, s * 0.09, 0.86), 0.075, DARK, C_RAIL)
        tube("Arm", at(0.0, s * 0.26, 1.40), at(-s * 0.10, s * 0.31, 0.84), 0.052, coat, C_RAIL)
    tube("Torso", at(0, 0, 0.82), at(0, 0, 1.46), 0.19, coat, C_RAIL, 14)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.125)
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(at(0, 0, 1.63)))
    link("Head", bm, DARK, C_RAIL)


person(7.4, -0.55, COAT1)
person(15.8, 0.50, COAT2, math.pi)
person(16.6, 0.85, COAT1, math.pi)

# ---------------- light, sky, render settings ----------------
sun = bpy.data.lights.new("Sun", "SUN")
sun.energy = 3.2
sun.color = (1.0, 0.91, 0.78)
sun.angle = math.radians(1.2)
so = bpy.data.objects.new("Sun", sun)
scene.collection.objects.link(so)
so.rotation_euler = Vector((0.35, 0.72, -0.60)).to_track_quat("-Z", "Y").to_euler()


def world(name, sky=True):
    w = bpy.data.worlds.new(name)
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    if sky:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        el = ramp.color_ramp.elements
        el[0].position, el[0].color = 0.0, lin((224, 236, 248))
        el[1].position, el[1].color = 0.32, lin((36, 92, 176))
        mid = el.new(0.07)
        mid.color = lin((128, 180, 236))
        bg = nt.nodes.new("ShaderNodeBackground")
        bg.inputs["Strength"].default_value = 0.95
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
        nt.links.new(bg.outputs[0], out.inputs["Surface"])
    else:
        lp = nt.nodes.new("ShaderNodeLightPath")
        amb = nt.nodes.new("ShaderNodeBackground")
        amb.inputs["Color"].default_value = (0.8, 0.82, 0.85, 1)
        amb.inputs["Strength"].default_value = 0.65
        white = nt.nodes.new("ShaderNodeBackground")
        white.inputs["Color"].default_value = (1, 1, 1, 1)
        white.inputs["Strength"].default_value = 1.40
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
        nt.links.new(amb.outputs[0], mix.inputs[1])
        nt.links.new(white.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return w


SKY, WHITE = world("Sky", True), world("White", False)
scene.render.engine = "CYCLES"
device = "CPU"
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        found = [d for d in prefs.devices if d.type == kind]
        if found:
            for d in prefs.devices:
                d.use = d.type == kind
            scene.cycles.device = "GPU"
            device = kind
            break
except Exception as e:
    print("GPU setup failed:", e)
final = MODE == "final"
scene.cycles.samples = 160 if final else 24
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = (2560, 1440) if final else (960, 540)
scene.render.image_settings.file_format = "PNG"
print("device", device)


def camera(name, loc, target, lens=35, ortho=None):
    cam = bpy.data.cameras.new(name)
    cam.lens = lens
    cam.clip_end = 2000
    if ortho:
        cam.type = "ORTHO"
        cam.ortho_scale = ortho
    ob = bpy.data.objects.new(name, cam)
    scene.collection.objects.link(ob)
    ob.location = Vector(loc)
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


iso_dir = Vector((-0.40, -0.80, 0.45)).normalized()
iso_target = Vector((10.9, 0.0, 0.45))
SHOTS = [
    ("A24_render_1_overview", camera("Overview", (-13.0, -21.5, 3.2), (10.2, 0.0, -2.0), 39), SKY, ()),
    ("A24_render_2_walkway", camera("Walkway", (0.35, -0.42, 2.0), (14.0, 0.12, 1.15), 22), SKY, ()),
    ("A24_render_3_steel_frame", camera("Structure", iso_target + iso_dir * 42, iso_target, 55), WHITE, (C_DECK, C_RAIL, C_SITE)),
]
scene.camera = SHOTS[0][1]
scene.world = SKY
if final and not ONLY:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "A24_bridge_3D.blend"))

for name, cam, w, hidden in SHOTS:
    if ONLY and ONLY not in name:
        continue
    for c in (C_STEEL, C_BEAR, C_DECK, C_RAIL, C_SITE):
        c.hide_render = c in hidden
    scene.camera = cam
    scene.world = w
    far = [o for o in C_STEEL.objects if "-L-" in o.name]
    for o in far:
        o.data.materials[0] = STEEL_FAR if w == WHITE else STEEL
    white = w == WHITE
    scene.view_settings.view_transform = "Standard" if white else "AgX"
    scene.view_settings.exposure = -0.3 if white else 0.0
    scene.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("rendered", name)
print("objects", len(bpy.data.objects), "steel members", len(C_STEEL.objects))
