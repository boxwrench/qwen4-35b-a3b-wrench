// ============================================================
// Theo Jansen walking leg — one leg, print-ready, mm units.
// The linkage moves in the XY plane; every pin axis is parallel to Z.
// Crank turns counter-clockwise seen from +Z.
//
// Seven moving parts (one per link) + a fixed frame:
//   crank   Z-X        bar_j  X-W      bar_k  X-U
//   tri_bde Y-W-V      bar_c  Y-U      bar_f  V-T
//   foot    T-U-S      frame  holds fixed pivots Z and Y
//
// Every joint is a 5.2 mm hole (for a 5 mm pin) in each part that
// meets there, except one part per joint carries a fused 4.8 mm pin
// (<= 5.0 mm as allowed) that runs through the holes above it.
//
// Parts are stacked in layers along Z with 1.5 mm gaps so that they
// can never touch while moving. Fused pins are the only geometry
// that crosses layers; their clearance to every foreign part was
// checked numerically over a full crank revolution (see README).
//
// Export one part (assembled position, reference pose, drive angle 0):
//   openscad -D 'part="crank"' -o crank.stl jansen_leg.scad
// ============================================================

// ---- Jansen lengths (mm), scaled x2 ------------------------
CRANK_LEN = 30.0;   // Z-X
BAR_J_LEN = 100.0;  // X-W
BAR_K_LEN = 123.8;  // X-U
BAR_C_LEN = 78.6;   // Y-U
BAR_F_LEN = 78.8;   // V-T
// triangle Y-W-V
YW_LEN = 83.0;  WV_LEN = 111.6;  YV_LEN = 80.2;
// foot triangle T-U-S
UT_LEN = 73.4;  TS_LEN = 131.4;  US_LEN = 98.0;

// ---- joint positions at reference pose (crank angle 0) -----
ZP = [  0.00,   0.00];
YP = [-76.00, -15.60];
XP = [ 30.00,   0.00];
WP = [-48.03,  62.54];
VP = [-149.59, 16.29];
UP = [-53.90, -91.03];
TP = [-118.46,-56.11];
SP = [-86.32,-183.51];

// ---- pin / hole sizes --------------------------------------
HOLE_D = 5.2;   // joint hole (5 mm pin)
PIN_D  = 4.8;   // fused pin (max allowed 5.0)

// ---- layer stack (bottom -> top): [z0, thickness] ----------
FRAME_Z = [0.0, 4.0];
CRANK_Z = [5.5, 4.0];
BARK_Z  = [11.0, 4.0];
BARJ_Z  = [16.5, 4.0];
TRI_Z   = [22.0, 4.0];
BARC_Z  = [27.5, 4.0];
BARF_Z  = [33.0, 4.0];
FOOT_Z  = [38.5, 4.0];

// profile half-widths (material around each 5.2 hole)
R_CRANK = 7.0;  R_BAR = 6.0;  R_TRI = 7.0;  R_FOOT = 6.0;  R_FRAME = 10.0;

// fused-pin z spans (start inside the owning part, end 1 mm above
// the highest part the pin passes through)
PIN_Z = [
  // joint:  [z0, z1]
  "Z", [ 1.0, 10.5],   // frame  -> through crank
  "Y", [ 1.0, 32.5],   // frame  -> through tri_bde, bar_c
  "X", [ 7.0, 21.5],   // crank  -> through bar_k, bar_j
  "W", [18.0, 27.0],   // bar_j  -> through tri_bde
  "V", [24.0, 38.0],   // tri_bde-> through bar_f
  "U", [13.0, 43.5],   // bar_k  -> through bar_c, foot
  "T", [35.0, 43.5],   // bar_f  -> through foot
];

// ---- which part owns the fused pin at each joint ------------
PIN_OWNER = [ "Z","frame", "Y","frame", "X","crank", "W","bar_j",
              "V","tri_bde", "U","bar_k", "T","bar_f" ];

// which joints have a 5.2 hole in each part (joints where this part
// is not the pin owner)
HOLES = [
  "frame",  [],
  "crank",  ["Z"],
  "bar_j",  ["X"],            // W carries bar_j's fused pin
  "bar_k",  ["X"],            // U carries bar_k's fused pin
  "tri_bde",["Y","W"],        // V carries tri_bde's fused pin
  "bar_c",  ["Y","U"],
  "bar_f",  ["V"],            // T carries bar_f's fused pin
  "foot",   ["T","U"],       // S is solid: the foot tip
];

// ============================================================
part = "all";   // override with -D 'part="..."'

function jpos(name) =
    name == "Z" ? ZP : name == "Y" ? YP : name == "X" ? XP :
    name == "W" ? WP : name == "V" ? VP : name == "U" ? UP :
    name == "T" ? TP : SP;

function pin_owner(joint) =
    let (i = search([joint], PIN_OWNER)[0]) PIN_OWNER[i + 1];

function joint_list(name) =
    name == "crank"   ? ["Z","X"] :
    name == "bar_j"   ? ["X","W"] :
    name == "bar_k"   ? ["X","U"] :
    name == "tri_bde" ? ["Y","W","V"] :
    name == "bar_c"   ? ["Y","U"] :
    name == "bar_f"   ? ["V","T"] :
    name == "foot"    ? ["T","U","S"] : ["Z","Y"];

function holes_of(name) =
    let (i = search([name], HOLES)[0]) HOLES[i + 1];

function layer_of(name) =
    name == "frame" ? FRAME_Z : name == "crank" ? CRANK_Z :
    name == "bar_k" ? BARK_Z  : name == "bar_j" ? BARJ_Z :
    name == "tri_bde" ? TRI_Z : name == "bar_c" ? BARC_Z :
    name == "bar_f" ? BARF_Z  : FOOT_Z;

function radius_of(name) =
    name == "frame" ? R_FRAME : name == "crank" ? R_CRANK :
    name == "tri_bde" ? R_TRI : name == "foot" ? R_FOOT : R_BAR;

module capsule2d(a, b, r) {
    hull() { translate(a) circle(r = r); translate(b) circle(r = r); }
}

module profile2d(name) {
    js = joint_list(name);
    r  = radius_of(name);
    if (len(js) == 2) {
        capsule2d(jpos(js[0]), jpos(js[1]), r);
    } else {
        hull() for (j = js) translate(jpos(j)) circle(r = r);
    }
}

module pin_at(joint, z0, z1) {
    p = jpos(joint);
    translate([p[0], p[1], z0]) cylinder(d = PIN_D, h = z1 - z0, $fn = 32);
}

module holes_at(name, z0, z1) {
    for (h = holes_of(name)) {
        p = jpos(h);
        translate([p[0], p[1], z0 - 1])
            cylinder(d = HOLE_D, h = (z1 - z0) + 2, $fn = 32);
    }
}

module part(name) {
    lz = layer_of(name);
    difference() {
        union() {
            translate([0, 0, lz[0]])
                linear_extrude(height = lz[1]) profile2d(name);
            // fused pins owned by this part
            for (i = [0 : 2 : len(PIN_Z) - 1]) {
                if (pin_owner(PIN_Z[i]) == name)
                    pin_at(PIN_Z[i], PIN_Z[i+1][0], PIN_Z[i+1][1]);
            }
        }
        holes_at(name, lz[0], lz[0] + lz[1]);
    }
}

// ============================================================
ALL = ["frame","crank","bar_k","bar_j","tri_bde","bar_c","bar_f","foot"];

if (part == "all") {
    for (n = ALL) part(n);
} else {
    assert(search([part], ALL)[0] != [], "unknown part");
    part(part);
}
