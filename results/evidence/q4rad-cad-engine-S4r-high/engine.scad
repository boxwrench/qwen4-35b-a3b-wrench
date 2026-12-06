// ============================================================
//  Inline-four engine  --  parameters at the top
//  Units: millimetres.  X along the crankshaft, Z up.
//  mode: "all" | "crank" | "rod" | "piston" | "block"
//  cyl : 0..3 (cylinder 1..4) when mode is "rod" or "piston"
//  theta: crank angle in degrees (rotation about +X, right-handed)
// ============================================================

// ---- drive state ----
mode  = "all";
cyl   = 0;
theta = 0;

// ---- crankshaft ----
throw_r   = 20;                       // throw radius (stroke 40)
main_d    = 16;                       // main journal diameter
pin_d     = 14;                       // crankpin diameter
main_x    = [-92, -46, 0, 46, 92];    // main journal centres
cyl_x     = [-69, -23, 23, 69];       // cylinder / crankpin centres
phase     = [0, 180, 180, 0];         // crank phase per cylinder (deg)
L_main    = 12;                       // main journal length
L_pin     = 16;                       // crankpin length
L_web     = 9;                        // web thickness
web_x     = [-81.5, -56.5, -35.5, -10.5, 10.5, 35.5, 56.5, 81.5];
web_cyl   = [0, 0, 1, 1, 2, 2, 3, 3]; // cylinder each web belongs to
web_r_main = 12;                      // web disc radius at main axis
web_r_pin  = 10;                      // web disc radius at crankpin
cw_r       = 7;                       // counterweight disc radius
cw_off     = 21;                      // counterweight disc offset (tip at 28)

// ---- connecting rod ----
rod_len   = 72;                       // centre distance
big_hole_d  = 14.4;                   // fits over 14 crankpin (0.2 radial)
small_hole_d = 8.4;                   // fits over 8 piston pin (0.2 radial)
big_out_r   = 13;
small_out_r = 8;
rod_w       = 10;                     // rod width along X
shank_t     = 8;                      // shank thickness along X
shank_w     = 12;                     // shank width along Y

// ---- piston ----
piston_d   = 35.4;                    // <= 35.6 spec
piston_h   = 38;                      // total height
crown_t    = 6;                       // crown thickness
piston_pin_d = 8;
piston_pin_l = 28;                    // along X, embedded 0.5 in each wall
cav_d      = 27;                      // inner cavity diameter

// ---- block ----
bore_d     = 36;
bore_z0    = 36;                      // bore bottom (below BDC skirt)
deck_z     = 124;                     // block top / deck
blk_x      = 98;                      // half length (x +-98)
blk_y      = 42;                      // half width  (y +-42)
blk_z0     = -44;                     // bottom
cav_r      = 37;                      // crankcase cavity radius
cav_x      = 90;                      // cavity half length
main_bear_d = 16.4;                   // bearing bore (0.2 radial clearance)
bulk_w     = 8;                       // bulkhead (bearing wall) thickness
bulk_x     = [-46, 0, 46];            // bulkhead positions

$fn = 48;

// ============================================================
// helpers
// ============================================================
function sgn(i) = (i == 0 || i == 3) ? 1 : -1;   // pin up at theta=0?

// crankpin centre (y,z) for cylinder i at angle theta
function pin_yz(i, th) =
    let (ph = th + phase[i]) [-throw_r * sin(ph), throw_r * cos(ph)];

// piston pin height for cylinder i at angle theta
function pin_z(i, th) =
    let (p = pin_yz(i, th)) p[1] + sqrt(rod_len * rod_len - p[0] * p[0]);

// rod tilt about X at angle theta (big end -> small end)
function rod_beta(i, th) =
    let (p = pin_yz(i, th)) asin(p[0] / rod_len);

module x_cyl(r, h) { rotate([0, 90, 0]) cylinder(r = r, h = h, center = true); }

// ============================================================
// parts (each module is in its assembled position at theta = 0
// unless stated; the crank module is built at theta = 0 and the
// caller rotates it)
// ============================================================

module crank() {
    // main journals
    for (jx = main_x) translate([jx, 0, 0]) x_cyl(main_d / 2, L_main);
    // crankpins
    for (i = [0:3])
        translate([cyl_x[i], 0, sgn(i) * throw_r]) x_cyl(pin_d / 2, L_pin);
    // webs + counterweights
    for (k = [0:len(web_x) - 1]) web(web_x[k], sgn(web_cyl[k]));
}

module web(xw, s) {
    hull() {                                   // cheek to crankpin
        translate([xw, 0, 0])        x_cyl(web_r_main, L_web);
        translate([xw, 0, s * throw_r]) x_cyl(web_r_pin, L_web);
    }
    hull() {                                   // counterweight, opposite pin
        translate([xw, 0, 0])          x_cyl(web_r_main, L_web);
        translate([xw, 0, -s * cw_off]) x_cyl(cw_r, L_web);
    }
}

module rod() {
    // big-end centre at origin, small end at +Z = rod_len
    difference() {
        union() {
            x_cyl(big_out_r, rod_w);
            translate([0, 0, rod_len]) x_cyl(small_out_r, rod_w);
            translate([0, 0, rod_len / 2])
                cube([shank_t, shank_w, rod_len - 12], center = true);
        }
        x_cyl(big_hole_d / 2, rod_w + 4);
        translate([0, 0, rod_len]) x_cyl(small_hole_d / 2, rod_w + 4);
    }
}

module piston() {
    // pin centre at origin, crown up
    union() {
        difference() {
            translate([0, 0, (24 - 14) / 2])
                cylinder(d = piston_d, h = piston_h, center = true);
            // cavity: open at skirt, crown_t thick crown
            translate([0, 0, (18 - 15) / 2])
                cylinder(d = cav_d, h = 18 + 15, center = true);
        }
        // piston pin, axis along X (parallel to crank axis)
        rotate([0, 90, 0]) cylinder(d = piston_pin_d, h = piston_pin_l, center = true);
    }
}

module block() {
    difference() {
        union() {
            difference() {
                translate([0, 0, (blk_z0 + deck_z) / 2])
                    cube([2 * blk_x, 2 * blk_y, deck_z - blk_z0], center = true);
                // cylinder bores
                for (cx = cyl_x)
                    translate([cx, 0, bore_z0]) cylinder(d = bore_d, h = deck_z - bore_z0 + 20);
                // bore-mouth funnels: lead-in so the tilted rod shank
                // clears between cavity and bore
                for (cx = cyl_x)
                    translate([cx, 0, bore_z0 - 6])
                        cylinder(r1 = 20, r2 = bore_d / 2 - 0.17, h = 6.5);
                // crankcase cavity
                x_cyl(cav_r, 2 * cav_x);
                // main bearing bores
                for (jx = main_x) x_cyl(main_bear_d / 2, 2 * blk_x + 4);
            }
            // bulkhead bearing walls: full walls with a bearing bore.
            // The crank crosses them only through the main bearing bores.
            for (bx = bulk_x) difference() {
                translate([bx, 0, (blk_z0 + deck_z) / 2])
                    cube([bulk_w, 2 * blk_y, deck_z - blk_z0], center = true);
                x_cyl(main_bear_d / 2, 2 * blk_x + 4);
            }
        }
        // cut-away: remove the front half (y < 0)
        translate([0, -100, 0]) cube([400, 200, 400], center = true);
    }
}

// ---- placed instances at angle theta ----
module crank_at(th)  { rotate([th, 0, 0]) crank(); }
module rod_at(i, th) {
    p = pin_yz(i, th);
    translate([cyl_x[i], p[0], p[1]]) rotate([rod_beta(i, th), 0, 0]) rod();
}
module piston_at(i, th) { translate([cyl_x[i], 0, pin_z(i, th)]) piston(); }

// ============================================================
// output selection
// ============================================================
if (mode == "all") {
    color("steelblue")  crank_at(theta);
    for (i = [0:3]) color("orange") rod_at(i, theta);
    for (i = [0:3]) color("gold")   piston_at(i, theta);
    color("gray", 0.55) block();
} else if (mode == "crank") {
    crank_at(theta);
} else if (mode == "rod") {
    rod_at(cyl, theta);
} else if (mode == "piston") {
    piston_at(cyl, theta);
} else if (mode == "block") {
    block();
}
