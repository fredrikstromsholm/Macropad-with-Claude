"""Concept renders of the macropad (Blender 4.5, Cycles, CPU).

Run:  blender --background --python render_macropad.py -- <out_dir> [preview|final|blend] [name,name,...]

Mode "blend" renders nothing: it saves <out_dir>/macropad_concept.blend (assembled pose,
lights, camera) so the model can be opened and explored in the Blender GUI.

IMPORTANT: this is a concept visualization built from the spec and datasheet
dimensions, NOT from the KiCad design, and it predates the layout decisions in docs/spec.md. Parts are
simplified. Units: 1 Blender unit = 1 mm.

Stack-local frame: top surface of PCB is z=0, key 0 (top-left) is at (0,0),
keys step +x (columns) and -y (rows). Encoder is column 3, row 0.
"""
import bpy, bmesh, math, sys, os, colorsys, time
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/renders"
MODE = argv[1] if len(argv) > 1 else "preview"
ONLY = set(argv[2].split(",")) if len(argv) > 2 and argv[2] else None
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- dimensions
PITCH = 19.05
KEYS = [(c * PITCH, -r * PITCH) for r in range(3) for c in range(3)]
ENC = (3 * PITCH, 0.0)
XIAO_C = (3 * PITCH, -1.5 * PITCH)
PCB_X0, PCB_X1, PCB_Y0, PCB_Y1 = -12.0, 69.15, -50.1, 12.0
PCB_T = 1.6
PLATE_Z0, PLATE_Z1 = 5.0, 6.5
THETA = math.radians(7.0)
PIN1 = (-3.81, -2.54)   # MX pin positions relative to key centre
PIN2 = (2.54, -5.08)

# ------------------------------------------------------------------ scene setup
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
MATS = {}


def mat(name, color, metal=0.0, rough=0.5, emit=None, emit_strength=0.0):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    MATS[name] = m
    return m


M_PCB = mat("pcb_mask", (0.012, 0.012, 0.016), 0.0, 0.42)
M_GOLD = mat("gold", (1.0, 0.77, 0.34), 1.0, 0.25)
M_SILK = mat("silk", (0.92, 0.92, 0.9), 0.0, 0.6)
M_SILVER = mat("silver", (0.82, 0.83, 0.85), 1.0, 0.3)
M_STEEL = mat("steel", (0.35, 0.36, 0.38), 1.0, 0.4)
M_BLACK = mat("black_plastic", (0.02, 0.02, 0.022), 0.0, 0.4)
M_WHITE = mat("white_plastic", (0.9, 0.9, 0.87), 0.0, 0.5)
M_CAP = mat("keycap", (0.5, 0.48, 0.44), 0.0, 0.55)
M_CAP_ACCENT = mat("keycap_accent", (0.55, 0.17, 0.08), 0.0, 0.55)
M_HOUSING = mat("switch_housing", (0.07, 0.07, 0.08), 0.0, 0.3)
M_STEM = mat("stem", (0.6, 0.03, 0.03), 0.0, 0.35)
M_CASE = mat("case", (0.07, 0.07, 0.075), 0.85, 0.38)
M_PLATE = mat("plate", (0.8, 0.82, 0.84), 1.0, 0.3)
M_BRASS = mat("brass", (0.85, 0.6, 0.25), 1.0, 0.27)
M_LABEL = mat("label", (0.95, 0.95, 0.95), 0.0, 0.7)
M_FLOOR = mat("floor", (0.86, 0.87, 0.9), 0.0, 0.9)
M_BEIGE = mat("cap_smd", (0.55, 0.45, 0.3), 0.0, 0.5)

# ------------------------------------------------------------- mesh builders


def add_box(bm, sx, sy, sz, cx=0, cy=0, cz=0, taper=(1, 1), rotz=0.0):
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    pts = []
    cr, sr = math.cos(rotz), math.sin(rotz)
    for dz in (-1, 1):
        tx, ty = (1, 1) if dz < 0 else taper
        for dy, dx in ((-1, -1), (-1, 1), (1, 1), (1, -1)):
            x, y = dx * hx * tx, dy * hy * ty
            pts.append(bm.verts.new((cx + x * cr - y * sr, cy + x * sr + y * cr, cz + dz * hz)))
    b, t = pts[:4], pts[4:]
    for f in ((b[0], b[3], b[2], b[1]), (t[0], t[1], t[2], t[3]),
              (b[0], b[1], t[1], t[0]), (b[1], b[2], t[2], t[1]),
              (b[2], b[3], t[3], t[2]), (b[3], b[0], t[0], t[3])):
        bm.faces.new(f)


def add_prism(bm, pts2d, z0, z1):
    bot = [bm.verts.new((x, y, z0)) for x, y in pts2d]
    top = [bm.verts.new((x, y, z1)) for x, y in pts2d]
    bm.faces.new(bot[::-1])
    bm.faces.new(top)
    n = len(pts2d)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))


def add_cyl(bm, r, z0, z1, cx=0, cy=0, seg=32):
    add_prism(bm, [(cx + r * math.cos(2 * math.pi * i / seg), cy + r * math.sin(2 * math.pi * i / seg))
                   for i in range(seg)], z0, z1)


def add_ring(bm, r_in, r_out, z0, z1, cx=0, cy=0, seg=24):
    def circ(r, z):
        return [bm.verts.new((cx + r * math.cos(2 * math.pi * i / seg),
                              cy + r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)]
    ot, ob, it, ib = circ(r_out, z1), circ(r_out, z0), circ(r_in, z1), circ(r_in, z0)
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((ot[i], ot[j], it[j], it[i]))
        bm.faces.new((ob[j], ob[i], ib[i], ib[j]))
        bm.faces.new((ob[i], ob[j], ot[j], ot[i]))
        bm.faces.new((ib[j], ib[i], it[i], it[j]))


def rrect_pts(x0, x1, y0, y1, r, seg=8):
    pts = []
    for (cx, cy, a0) in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def add_frame(bm, w, h, t, cx, cy, z0, z1):
    add_box(bm, w, t, z1 - z0, cx, cy + h / 2 - t / 2, (z0 + z1) / 2)
    add_box(bm, w, t, z1 - z0, cx, cy - h / 2 + t / 2, (z0 + z1) / 2)
    add_box(bm, t, h - 2 * t, z1 - z0, cx - w / 2 + t / 2, cy, (z0 + z1) / 2)
    add_box(bm, t, h - 2 * t, z1 - z0, cx + w / 2 - t / 2, cy, (z0 + z1) / 2)


def make_obj(name, bm, material, parent=None, tags=(), smooth_angle=None, bevel=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    ob.parent = parent
    ob["tags"] = list(tags)
    ob.data.materials.append(material)
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    if bevel:
        md = ob.modifiers.new("Bevel", "BEVEL")
        md.width = bevel[0]
        md.segments = bevel[1]
        md.limit_method = "ANGLE"
        md.angle_limit = math.radians(35)
        bpy.ops.object.modifier_apply(modifier="Bevel")
    if smooth_angle is not None:
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(smooth_angle))
    return ob


def boolean_cut(ob, cutter_bm):
    c = make_obj("cutter", cutter_bm, M_BLACK, ob.parent, [])
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    md = ob.modifiers.new("Cut", "BOOLEAN")
    md.operation = "DIFFERENCE"
    md.object = c
    md.solver = "EXACT"
    bpy.ops.object.modifier_apply(modifier="Cut")
    bpy.data.objects.remove(c, do_unlink=True)


def empty(name, parent=None):
    e = bpy.data.objects.new(name, None)
    scene.collection.objects.link(e)
    e.parent = parent
    return e


# -------------------------------------------------------------------- the stack
STACK = empty("stack")
G = {n: empty("G_" + n, STACK) for n in
     ["pcb", "sockets", "diodes", "ic", "leds", "headers", "plate", "encoder", "xiao", "switches", "caps", "knob"]}
EXPLODE = {"sockets": -28, "diodes": -14, "ic": -14, "pcb": 0, "leds": 8, "headers": 12, "plate": 22,
           "encoder": 22, "xiao": 30, "switches": 48, "caps": 76, "knob": 76}


def build_pcb():
    bm = bmesh.new()
    add_prism(bm, rrect_pts(PCB_X0, PCB_X1, PCB_Y0, PCB_Y1, 3.0), -PCB_T, 0)
    pcb = make_obj("pcb", bm, M_PCB, G["pcb"], ["pcb"])
    # through-holes: 4 mm centre hole and two 3 mm holes per switch (Kailh socket drawing),
    # encoder pins and mounting slots, XIAO header pins
    cut = bmesh.new()
    for kx, ky in KEYS:
        add_cyl(cut, 2.0, -3, 1, kx, ky, 32)
        for px, py in (PIN1, PIN2):
            add_cyl(cut, 1.5, -3, 1, kx + px, ky + py, 32)
    ex, ey = ENC
    for dx in (-2.5, 0, 2.5):
        add_cyl(cut, 0.5, -3, 1, ex + dx, ey - 7.5, 16)
    for dx in (-2.5, 2.5):
        add_cyl(cut, 0.5, -3, 1, ex + dx, ey + 7.0, 16)
    for dx in (-6.25, 6.25):
        add_box(cut, 1.5, 2.6, 4, ex + dx, ey, -0.8)
    xc, yc = XIAO_C
    for dy in (-7.62, 7.62):
        for i in range(-3, 4):
            add_cyl(cut, 0.5, -3, 1, xc + i * 2.54, yc + dy, 16)
    boolean_cut(pcb, cut)
    bpy.context.view_layer.objects.active = pcb
    pcb.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
    g = bmesh.new()
    s = bmesh.new()
    for kx, ky in KEYS:
        add_frame(s, 14.0, 14.0, 0.2, kx, ky, 0, 0.03)
    for dx in (-2.5, 0, 2.5):
        add_ring(g, 0.5, 1.2, 0, 0.05, ex + dx, ey - 7.5)
    for dx in (-2.5, 2.5):
        add_ring(g, 0.5, 1.2, 0, 0.05, ex + dx, ey + 7.0)
    add_frame(s, 12.4, 14.0, 0.2, ex, ey, 0, 0.03)
    for dy in (-7.62, 7.62):
        for i in range(-3, 4):
            add_ring(g, 0.5, 1.15, 0, 0.05, xc + i * 2.54, yc + dy)
    add_frame(s, 21.4, 18.2, 0.2, xc, yc, 0, 0.03)
    make_obj("pcb_pads", g, M_GOLD, G["pcb"], ["pcb"])
    make_obj("pcb_silk", s, M_SILK, G["pcb"], ["pcb"])


def build_sockets():
    for i, (kx, ky) in enumerate(KEYS + [ENC_BTN]):
        zt, zb = -PCB_T, -PCB_T - 3.05
        zc = (zt + zb) / 2
        tg = ["sockets"] + (["socket1"] if i == 0 else [])
        for k, (px, py) in enumerate(((PIN1[0] - 0.2, PIN1[1]), (PIN2[0] + 0.2, PIN2[1]))):
            lobe = bmesh.new()
            add_box(lobe, 8.0, 5.9, 3.05, kx + px, ky + py, zc - 0.01 * k)
            make_obj("socket%d_%d" % (i, k), lobe, M_WHITE, G["sockets"], tg, bevel=(0.3, 2), smooth_angle=35)
        pg = bmesh.new()
        for px, py in (PIN1, PIN2):
            add_ring(pg, 0.8, 1.45, zt, -0.15, kx + px, ky + py, 24)
        make_obj("socket_pegs%d" % i, pg, M_WHITE, G["sockets"], tg)
        m = bmesh.new()
        add_box(m, 2.55, 2.5, 0.3, kx + PIN1[0] - 4.2 - 0.8, ky + PIN1[1], zt - 0.15)
        add_box(m, 2.55, 2.5, 0.3, kx + PIN2[0] + 4.2 + 0.8, ky + PIN2[1], zt - 0.15)
        make_obj("socket_pads%d" % i, m, M_SILVER, G["sockets"], ["sockets"] + (["socket1"] if i == 0 else []))


def build_diodes():
    for i, (kx, ky) in enumerate(KEYS + [ENC_BTN]):
        bm = bmesh.new()
        add_box(bm, 2.7, 1.6, 0.9, kx - 5.0, ky + 3.2, -PCB_T - 0.45, rotz=math.radians(90))
        make_obj("diode%d" % i, bm, M_BLACK, G["diodes"], ["diodes"], bevel=(0.08, 1))
        b = bmesh.new()
        add_box(b, 0.45, 1.62, 0.92, kx - 5.0, ky + 3.2 + 1.0, -PCB_T - 0.45, rotz=math.radians(90))
        make_obj("diode_band%d" % i, b, M_SILVER, G["diodes"], ["diodes"])


def build_ic():
    bm = bmesh.new()
    cx, cy, cz = 49.0, -45.5, -PCB_T - 0.55
    add_box(bm, 1.6, 2.9, 1.1, cx, cy, cz)
    for i in range(3):
        add_box(bm, 0.6, 0.4, 0.15, cx - 1.1, cy - 0.95 + i * 0.95, -PCB_T - 0.1)
    for i in (0, 2):
        add_box(bm, 0.6, 0.4, 0.15, cx + 1.1, cy - 0.95 + i * 0.95, -PCB_T - 0.1)
    make_obj("level_shifter", bm, M_BLACK, G["ic"], ["ic"], bevel=(0.08, 1))
    c = bmesh.new()
    add_box(c, 1.0, 0.5, 0.35, cx + 3.2, cy, -PCB_T - 0.18)
    add_box(c, 1.0, 0.5, 0.35, cx + 3.2, cy + 1.4, -PCB_T - 0.18)
    make_obj("smd_caps", c, M_BEIGE, G["ic"], ["ic"])


def led_color(i):
    r, g, b = colorsys.hsv_to_rgb((i / 9.0) % 1.0, 0.85, 1.0)
    return (r, g, b)


def build_leds():
    for i, (kx, ky) in enumerate(KEYS):
        col = led_color(i)
        m = mat("led_emit%d" % i, (0.9, 0.9, 0.9), 0.0, 0.3, emit=col, emit_strength=5.0)
        cx, cy = kx, ky - 9.5
        bm = bmesh.new()
        add_box(bm, 3.2, 2.8, 1.78, cx, cy, 0.89)
        tags = ["leds"] + (["led1"] if i == 0 else [])
        make_obj("led_body%d" % i, bm, M_WHITE, G["leds"], tags, bevel=(0.1, 1))
        w = bmesh.new()
        add_box(w, 2.6, 2.1, 0.06, cx, cy, 1.80)
        make_obj("led_window%d" % i, w, m, G["leds"], tags)
        p = bmesh.new()
        add_box(p, 0.5, 2.8, 0.08, cx - 1.45, cy, 0.04)
        add_box(p, 0.5, 2.8, 0.08, cx + 1.45, cy, 0.04)
        make_obj("led_pads%d" % i, p, M_GOLD, G["leds"], tags)


def build_headers():
    xc, yc = XIAO_C
    bm = bmesh.new()
    for dy in (-7.62, 7.62):
        add_box(bm, 17.78, 2.54, 2.5, xc, yc + dy, 1.25)
    make_obj("headers", bm, M_BLACK, G["headers"], ["headers"], bevel=(0.1, 1))
    g = bmesh.new()
    for dy in (-7.62, 7.62):
        for i in range(-3, 4):
            add_box(g, 1.2, 1.2, 0.02, xc + i * 2.54, yc + dy, 2.51)
    make_obj("header_pins", g, M_GOLD, G["headers"], ["headers"])


def build_xiao():
    xc, yc = XIAO_C
    z0, th = 2.5, 1.2
    zt = z0 + th
    bm = bmesh.new()
    add_box(bm, 21.0, 17.8, th, xc, yc, z0 + th / 2)
    make_obj("xiao_pcb", bm, M_PCB, G["xiao"], ["xiao"], bevel=(0.15, 1))
    # USB-C
    u = bmesh.new()
    add_box(u, 7.3, 8.94, 3.2, xc + 10.5 - 6.0 + 3.65 + 0.65, yc, zt + 1.6, taper=(1, 1))
    make_obj("xiao_usb", u, M_SILVER, G["xiao"], ["xiao"], bevel=(0.5, 3))
    m = bmesh.new()
    add_box(m, 0.1, 7.4, 1.7, xc + 10.5 + 1.3 + 0.0, yc, zt + 1.6)
    make_obj("xiao_usb_mouth", m, M_BLACK, G["xiao"], ["xiao"])
    # shield + label
    s = bmesh.new()
    add_box(s, 12.6, 11.6, 1.4, xc - 1.8, yc, zt + 0.7)
    make_obj("xiao_shield", s, M_STEEL, G["xiao"], ["xiao"], bevel=(0.1, 1))
    lb = bmesh.new()
    add_box(lb, 12.0, 11.0, 0.05, xc - 1.8, yc, zt + 1.43)
    make_obj("xiao_label", lb, M_LABEL, G["xiao"], ["xiao"])
    # buttons and LED
    bt = bmesh.new()
    kt = bmesh.new()
    for dy in (-5.4, 5.4):
        add_box(bt, 3.4, 2.6, 1.3, xc - 8.2, yc + dy, zt + 0.65)
        add_box(kt, 1.6, 1.4, 0.2, xc - 8.2, yc + dy, zt + 1.4)
    make_obj("xiao_buttons", bt, M_BLACK, G["xiao"], ["xiao"])
    make_obj("xiao_button_tops", kt, M_SILVER, G["xiao"], ["xiao"])
    led = bmesh.new()
    add_box(led, 2.0, 2.0, 0.7, xc - 8.4, yc, zt + 0.35)
    make_obj("xiao_led", led, M_WHITE, G["xiao"], ["xiao"])
    # castellated pads along the long sides
    g = bmesh.new()
    for dy in (-8.45, 8.45):
        for i in range(-3, 4):
            add_box(g, 1.4, 1.4, 0.03, xc + i * 2.54, yc + dy, zt + 0.015)
    make_obj("xiao_pads", g, M_GOLD, G["xiao"], ["xiao"])


def build_encoder():
    ex, ey = ENC
    bm = bmesh.new()
    add_box(bm, 12.0, 13.4, 6.0, ex, ey, 0.8 + 3.0)  # metal can z 0.8..6.8
    make_obj("enc_can", bm, M_SILVER, G["encoder"], ["encoder"], bevel=(0.25, 2))
    b = bmesh.new()
    add_box(b, 12.0, 13.4, 0.8, ex, ey, 0.4)
    make_obj("enc_base", b, M_BLACK, G["encoder"], ["encoder"])
    s = bmesh.new()
    add_cyl(s, 3.5, 6.8, 7.8, ex, ey, 40)  # bushing
    make_obj("enc_bushing", s, M_SILVER, G["encoder"], ["encoder"])
    sh = bmesh.new()
    add_cyl(sh, 3.0, 7.8, 21.5, ex, ey, 40)  # shaft
    make_obj("enc_shaft", sh, M_STEEL, G["encoder"], ["encoder"], smooth_angle=30)
    p = bmesh.new()
    for dx in (-2.5, 0, 2.5):
        add_box(p, 0.5, 0.5, 3.6, ex + dx, ey - 7.5, -1.8)
    for dx in (-2.5, 2.5):
        add_box(p, 0.5, 0.5, 3.6, ex + dx, ey + 7.0, -1.8)
    for dx in (-6.25, 6.25):
        add_box(p, 1.4, 2.5, 3.0, ex + dx, ey, -1.5)
    make_obj("enc_pins", p, M_SILVER, G["encoder"], ["encoder"])


def build_knob():
    ex, ey = ENC
    teeth = 48
    pts = []
    for i in range(teeth * 2):
        r = 9.0 if i % 2 == 0 else 8.55
        a = math.pi * i / teeth
        pts.append((ex + r * math.cos(a), ey + r * math.sin(a)))
    bm = bmesh.new()
    add_prism(bm, pts, 8.0, 21.5)
    make_obj("knob", bm, M_BRASS, G["knob"], ["knob"], smooth_angle=30, bevel=(0.5, 3))
    t = bmesh.new()
    add_cyl(t, 6.5, 21.45, 21.55, ex, ey, 48)
    make_obj("knob_top_inset", t, mat("brass_dark", (0.5, 0.32, 0.12), 1.0, 0.4), G["knob"], ["knob"])


def build_switches():
    for i, (kx, ky) in enumerate(KEYS):
        tags = ["switches"] + (["switch1"] if i == 0 else [])
        b = bmesh.new()
        add_box(b, 13.9, 13.9, PLATE_Z0, kx, ky, PLATE_Z0 / 2)
        add_box(b, 14.0, 14.0, PLATE_Z1 - PLATE_Z0, kx, ky, (PLATE_Z0 + PLATE_Z1) / 2)
        add_box(b, 15.6, 15.6, 5.1, kx, ky, PLATE_Z1 + 2.55, taper=(0.9, 0.9))
        make_obj("sw_housing%d" % i, b, M_HOUSING, G["switches"], tags, bevel=(0.2, 2), smooth_angle=35)
        s = bmesh.new()
        zs = PLATE_Z1 + 5.1
        add_box(s, 4.0, 1.35, 3.6, kx, ky, zs + 1.8)
        add_box(s, 1.35, 4.0, 3.6, kx, ky, zs + 1.8)
        make_obj("sw_stem%d" % i, s, M_STEM, G["switches"], tags)
        p = bmesh.new()
        add_cyl(p, 1.95, -3.3, 0, kx, ky, 24)
        for px, py in (PIN1, PIN2):
            add_box(p, 0.9, 0.2, 3.3, kx + px, ky + py, -1.65)
        make_obj("sw_legs%d" % i, p, M_BRASS, G["switches"], tags)


def build_caps():
    for i, (kx, ky) in enumerate(KEYS):
        tags = ["caps"] + (["cap1"] if i == 0 else [])
        bm = bmesh.new()
        add_box(bm, 18.0, 18.0, 7.4, kx, ky, 12.5 + 3.7, taper=(0.7, 0.78))
        bm.normal_update()
        top = max(bm.faces, key=lambda f: f.calc_center_median().z)
        bmesh.ops.inset_region(bm, faces=[top], thickness=2.6, depth=-0.7)
        make_obj("cap%d" % i, bm, M_CAP_ACCENT if i == 4 else M_CAP, G["caps"], tags,
                 bevel=(0.8, 4), smooth_angle=35)


def build_plate():
    bm = bmesh.new()
    add_prism(bm, rrect_pts(PCB_X0, PCB_X1, PCB_Y0, PCB_Y1, 3.0), PLATE_Z0, PLATE_Z1)
    plate = make_obj("plate", bm, M_PLATE, G["plate"], ["plate"])
    cut = bmesh.new()
    for kx, ky in KEYS + [ENC]:
        add_box(cut, 14.0, 14.0, 5, kx, ky, 5.75)
    xc, yc = XIAO_C
    add_box(cut, 70.5 - 46.05, 20.0, 5, (70.5 + 46.05) / 2, yc, 5.75)
    boolean_cut(plate, cut)
    bpy.context.view_layer.objects.active = plate
    plate.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))


ENC_BTN = (ENC[0] - 0.0, ENC[1] + 4.0)  # position of the encoder-button diode/socket (illustrative)

build_pcb()
build_sockets()
build_diodes()
build_ic()
build_leds()
build_headers()
build_xiao()
build_encoder()
build_knob()
build_switches()
build_caps()
build_plate()

# ----------------------------------------------------------------------- case
TX, TY = -(PCB_X0 + PCB_X1) / 2, -(PCB_Y0 + PCB_Y1) / 2
R = Matrix.Rotation(THETA, 4, "X")


def case_matrix():
    pts = [Vector((x, y, -6.0)) for x in (PCB_X0, PCB_X1) for y in (PCB_Y0 - 0.3, PCB_Y1 + 0.3)]
    minz = min((R @ p).z for p in pts)
    return Matrix.Translation((TX, TY, 3.0 - minz)) @ R


MCASE = case_matrix()
OZ = MCASE.translation.z


def build_case():
    WALL, CLR = 3.0, 0.3
    ox0, ox1 = PCB_X0 - CLR - WALL, PCB_X1 + CLR + WALL
    oy0, oy1 = PCB_Y0 - CLR - WALL, PCB_Y1 + CLR + WALL
    pts = []
    for x in (ox0, ox1):
        for y in (oy0, oy1):
            for z in (-6.0 - WALL, PLATE_Z1):
                w = MCASE @ Vector((x, y, z))
                pts.append(w)
                pts.append(Vector((w.x, w.y, 0.0)))
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.001)
    res = bmesh.ops.convex_hull(bm, input=bm.verts[:], use_existing_faces=False)
    interior = [g for g in res["geom_interior"] if isinstance(g, bmesh.types.BMVert)]
    if interior:
        bmesh.ops.delete(bm, geom=interior, context="VERTS")
    case = make_obj("case", bm, M_CASE, None, ["case"], bevel=(2.0, 5), smooth_angle=35)
    # pocket
    pk = bmesh.new()
    add_box(pk, PCB_X1 - PCB_X0 + 2 * CLR, PCB_Y1 - PCB_Y0 + 2 * CLR, 60.0,
            (PCB_X0 + PCB_X1) / 2, (PCB_Y0 + PCB_Y1) / 2, -6.0 + 30.0)
    pk.transform(MCASE)
    boolean_cut(case, pk)
    # USB-C opening on the +x wall
    us = bmesh.new()
    add_box(us, 25.0, 14.0, 8.5, PCB_X1 + 6.0, XIAO_C[1], 5.75)
    us.transform(MCASE)
    boolean_cut(case, us)
    bpy.context.view_layer.objects.active = case
    case.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))


build_case()

# ------------------------------------------------------------ render machinery
cam_data = bpy.data.cameras.new("cam")
cam_data.lens = 70
cam_data.clip_start = 1
cam_data.clip_end = 20000
CAM = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(CAM)
scene.camera = CAM

FLOOR = bpy.data.objects.new("floor", bpy.data.meshes.new("floor"))
bmf = bmesh.new()
add_box(bmf, 6000, 6000, 1, 0, 0, -0.5)
bmf.to_mesh(FLOOR.data)
FLOOR.data.materials.append(M_FLOOR)
scene.collection.objects.link(FLOOR)

LIGHTS = []


def softbox(name, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(m)
    scene.collection.objects.link(ob)
    ob.visible_camera = False
    LIGHTS.append(ob)
    return ob


KEY = softbox("key", 7.0)
FILL = softbox("fill", 2.2)
RIM = softbox("rim", 9.0)
TOP = softbox("top", 3.0)

world = bpy.data.worlds.new("world")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.86, 0.87, 0.9, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.55
scene.world = world

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
if MODE in ("final", "blend"):
    scene.render.resolution_x, scene.render.resolution_y = 1500, 938
    scene.cycles.samples = 80
else:
    scene.render.resolution_x, scene.render.resolution_y = 720, 450
    scene.cycles.samples = 24
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"


def set_visible(tagset):
    for ob in scene.objects:
        if "tags" in ob.keys():
            vis = any(t in tagset for t in ob["tags"])
            ob.hide_render = not vis
            ob.hide_viewport = not vis


def corners(tagset):
    bpy.context.view_layer.update()
    pts = []
    for ob in scene.objects:
        if "tags" in ob.keys() and any(t in tagset for t in ob["tags"]):
            for c in ob.bound_box:
                pts.append(ob.matrix_world @ Vector(c))
    return pts


def aim(az, el, pts, margin=0.9):
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (mn + mx) / 2
    r = (mx - mn).length / 2
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    dist = r * 5.5
    aspect = scene.render.resolution_y / scene.render.resolution_x
    for _ in range(10):
        CAM.location = ctr + d * dist
        CAM.rotation_euler = (ctr - CAM.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        xs, ys = [], []
        for p in pts:
            v = world_to_camera_view(scene, CAM, p)
            xs.append(v.x)
            ys.append(v.y)
        # coordinates are normalized to the frame (0..1 in both axes); fit the larger extent
        span = max(max(xs) - min(xs), max(ys) - min(ys))
        dist *= span / margin
        cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        width = dist * 36.0 / cam_data.lens
        right = CAM.matrix_world.to_3x3() @ Vector((1, 0, 0))
        up = CAM.matrix_world.to_3x3() @ Vector((0, 1, 0))
        ctr = ctr + right * (cx - 0.5) * width + up * (cy - 0.5) * width * aspect
    CAM.location = ctr + d * dist
    CAM.rotation_euler = (ctr - CAM.location).to_track_quat("-Z", "Y").to_euler()
    return ctr, r, d


def place_lights(ctr, r, az, el):
    def put(ob, azo, elo, dist, size):
        a, e = math.radians(az + azo), math.radians(elo)
        pos = ctr + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
        ob.location = pos
        ob.rotation_euler = (ctr - pos).to_track_quat("Z", "Y").to_euler()
        ob.scale = (size, size, 1)
    put(KEY, 55, 50, r * 5, r * 4)
    put(FILL, -70, 25, r * 5, r * 4)
    put(RIM, 180 + 20, 35, r * 5, r * 3)
    put(TOP, 0, 85, r * 5, r * 4)


def set_stack(assembled, exploded):
    for n, g in G.items():
        g.location = (0, 0, EXPLODE[n] if exploded else 0)
    if assembled:
        STACK.rotation_euler = (THETA, 0, 0)
        loc = Vector((TX, TY, OZ))
        if exploded:
            loc += (R @ Vector((0, 0, 50)))
        STACK.location = loc
    else:
        STACK.rotation_euler = (0, 0, 0)
        STACK.location = (0, 0, 0)


ALL = {"pcb", "sockets", "diodes", "ic", "leds", "headers", "plate", "encoder", "xiao", "switches", "caps", "knob", "case"}
POP = {"pcb", "sockets", "diodes", "ic", "leds", "headers", "xiao", "encoder"}

JOBS = [
    # name, tags, az, el, assembled, exploded, floor, margin
    ("01_pcb_bare", {"pcb"}, 0, 62, False, False, True, 0.88),
    ("02_pcb_populated_top", POP, -30, 48, False, False, True, 0.88),
    ("03_pcb_populated_bottom", POP, -30, -50, False, False, False, 0.88),
    ("04_xiao_rp2040", {"xiao"}, -35, 38, False, False, True, 0.85),
    ("05_kailh_hotswap_socket", {"socket1"}, 20, 50, False, False, True, 0.8),
    ("06_mx_switch", {"switch1"}, -35, 28, False, False, True, 0.8),
    ("07_keycap", {"cap1"}, -35, 28, False, False, True, 0.8),
    ("08_sk6812mini_e_led", {"led1"}, -35, 40, False, False, True, 0.7),
    ("09_encoder_ec11", {"encoder"}, -35, 28, False, False, True, 0.85),
    ("10_encoder_with_knob", {"encoder", "knob"}, -35, 25, False, False, True, 0.85),
    ("11_plate", {"plate"}, -25, 52, False, False, True, 0.88),
    ("12_case", {"case"}, -35, 32, True, False, True, 0.88),
    ("13_exploded", ALL, -38, 22, True, True, True, 0.9, True),
    ("14_assembled_hero", ALL, -32, 30, True, False, True, 0.9),
    ("15_assembled_top", ALL, 0, 78, True, False, True, 0.9),
    ("16_assembled_usb_side", ALL, 62, 24, True, False, True, 0.9),
]

def save_blend():
    """Leave the scene in the assembled hero pose and save it as a .blend file."""
    set_stack(True, False)
    set_visible(ALL)
    pts = corners(ALL)
    ctr, r, d = aim(-32, 30, pts, 0.9)
    place_lights(ctr, r, -32, 30)
    FLOOR.hide_render = False
    FLOOR.location.z = min(p.z for p in pts) - 0.02
    path = os.path.join(OUT, "macropad_concept.blend")
    bpy.ops.wm.save_as_mainfile(filepath=path)
    print("SAVED", path, flush=True)


t0 = time.time()
BASE_RES = (scene.render.resolution_x, scene.render.resolution_y)
if MODE == "blend":
    save_blend()
    JOBS = []
for job in JOBS:
    name, tags, az, el, asm, exp, floor, margin = job[:8]
    portrait = len(job) > 8 and job[8]
    if portrait:
        scene.render.resolution_x, scene.render.resolution_y = BASE_RES[1], BASE_RES[0]
    else:
        scene.render.resolution_x, scene.render.resolution_y = BASE_RES
    if ONLY and name not in ONLY and name.split("_")[0] not in ONLY:
        continue
    set_stack(asm, exp)
    set_visible(tags)
    pts = corners(tags)
    ctr, r, d = aim(az, el, pts, margin)
    place_lights(ctr, r, az, el)
    FLOOR.hide_render = not floor
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.55 if floor else 1.6
    FLOOR.location.z = min(p.z for p in pts) - 0.02
    scene.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, "%.0fs" % (time.time() - t0), flush=True)
print("DONE", flush=True)
