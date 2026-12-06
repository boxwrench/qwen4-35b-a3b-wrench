// Six-slot Geneva drive (Maltese cross mechanism)
// All axes parallel to Z. Units: mm.
//
// Drive axis at (0,0), Geneva axis at (C,0) = (60,0).
// Reference pose: drive angle theta = 0, pin centre at (30,0),
// one Geneva slot points at the drive axis (along -X from (60,0)).
//
// Export each part in its assembled position:
//   openscad -o drive.stl  -D 'part="drive"'  geneva.scad
//   openscad -o geneva.stl -D 'part="geneva"' geneva.scad
//   openscad -o fixed.stl  -D 'part="fixed"'  geneva.scad

// ---------------- parameters ----------------
C        = 60;      // centre distance between the two axes
a        = 30;      // pin centre radius on the drive wheel
n        = 6;       // number of slots
pin_d    = 6.0;     // pin diameter
bore_d   = 5.2;     // bore in both wheels (rides on 5.0 dia fixed posts)

slot_w   = 6.4;     // slot width (pin 6.0 + 0.2 clearance per side)
slot_rin = 25;      // slot inner end radius (from Geneva centre)
R_G      = 54;      // Geneva wheel outer radius
relief_r = 5;       // relief circle at each slot mouth (pin entry / exit)

disc_r     = 17;    // locking disc radius (raised, above the wheel plane)
scallop_r  = disc_r + 1.0;  // concave locking scallop radius (1.0 gap -> <1 deg
                            // of lost motion while dwelling; also clears the
                            // locking disc during engagement)
scallop_d  = C;     // scallop centre distance from Geneva axis: the scallop
                    // captures the locking disc exactly when the wheel dwells
pad_rin    = 40;    // locking pads: raised rim segments at the mid-slot
pad_wedge  = 22;    // directions, half angular width (deg)

// Z layout:
//   base 0..5 | Geneva wheel 8..18 (+ pads 16..21.5)
//   locking disc 18.5..30 | drive top disc 22..30 | pin 6..30
base_t   = 5;
wheel_z0 = 8;  wheel_t = 10;   // Geneva wheel body: z 8..18
pad_z0   = 16; pad_z1  = 21.5; // locking pads on the wheel
disc_z0  = 18.5; disc_z1 = 30; // locking disc on the drive
top_r    = 34; top_z0 = 22; top_z1 = 30;   // drive top disc (carries the pin)
pin_z0   = 6;  pin_z1  = 30;   // pin: passes through the Geneva slots
post_r   = 2.5;                // fixed shaft posts (5.0 dia, in 5.2 bores)
gpost_z1 = 20;                 // Geneva post top
dpost_z1 = 30;                 // drive post top (through the drive bore)
boss_r   = 7;  boss_z1 = 7.5;  // thrust bosses (0.5 below the wheels)

base_x0 = -35; base_x1 = 115;  // base plate footprint
base_y0 = -42; base_y1 = 42;

$fn = 96;

// ---------------- kinematics ----------------
// Drive turns CCW (seen from +Z) by theta. Geneva angle psi(theta):
// engaged |theta_wrapped| <= 60 deg:  psi = -atan2(a sin t, C - a cos t)
// 60 < t <= 180: psi = -30 ;  -180 <= t < -60: psi = +30
function wrap180(t) = ((t + 180) % 360) - 180;
function psi(t) =
    let (w = wrap180(t))
    abs(w) <= 60 ? -atan2(a * sin(w), C - a * cos(w))
                 : (w > 0 ? -30 : 30);

entry_r = sqrt(C*C + a*a - 2*C*a*cos(60));  // pin-centre distance from the
                                            // Geneva axis at entry/exit (51.96)

theta = 0;                 // drive angle, for animation
part  = "assembly";        // "drive" | "geneva" | "fixed" | "assembly"

// ---------------- parts ----------------

// Geneva wheel, centred on its own axis (placed by translate).
module geneva_wheel() {
    difference() {
        union() {
            cylinder(r = R_G, h = wheel_t);                       // body
            // raised locking pads at the mid-slot directions
            for (i = [0 : n - 1]) rotate([0, 0, 360/(2*n) + i*360/n])
                translate([0, 0, pad_z0 - wheel_z0])
                    intersection() {
                        difference() {
                            cylinder(r = R_G, h = pad_z1 - pad_z0);
                            translate([0, 0, -1])
                                cylinder(r = pad_rin, h = pad_z1 - pad_z0 + 2);
                        }
                        // wedge of +-pad_wedge degrees around the mid direction
                        linear_extrude(pad_z1 - pad_z0)
                            polygon(concat([[0, 0]],
                                [for (k = [0 : 16])
                                    let (ang = -pad_wedge + k * 2*pad_wedge/16)
                                    [(R_G+2)*cos(ang), (R_G+2)*sin(ang)]]));
                    }
        }
        // 6 radial slots
        for (i = [0 : n - 1]) rotate([0, 0, i * 360 / n]) {
            translate([slot_rin, -slot_w / 2, -1])
                cube([R_G + 12 - slot_rin, slot_w, wheel_t + 2]);
            // relief circle at the slot mouth (pin entry / exit)
            translate([entry_r, 0, -1])
                cylinder(r = relief_r, h = wheel_t + 2);
        }
        // 6 concave locking scallops between the slots; centres at distance C
        // from the axis, so they capture the locking disc while dwelling.
        // They also deepen the rim between slots (classic Maltese shape).
        for (i = [0 : n - 1]) rotate([0, 0, 360/(2*n) + i*360/n])
            translate([scallop_d, 0, -1])
                cylinder(r = scallop_r, h = pad_z1 - pad_z0 + 2 + wheel_t);
        // centre bore
        translate([0, 0, -1]) cylinder(d = bore_d, h = wheel_t + 2);
    }
}

// Drive wheel: locking disc + top disc + pin at (a, 0) for theta = 0.
// Modelled with z measured from disc_z0.
module drive_wheel() {
    difference() {
        union() {
            cylinder(r = disc_r, h = disc_z1 - disc_z0);          // locking disc
            translate([0, 0, top_z0 - disc_z0])
                cylinder(r = top_r, h = top_z1 - top_z0);         // top disc
            translate([a, 0, pin_z0 - disc_z0])
                cylinder(d = pin_d, h = pin_z1 - pin_z0);         // pin
        }
        translate([0, 0, -1])
            cylinder(d = bore_d, h = disc_z1 - disc_z0 + 2);
    }
}

// Fixed part: base plate + two shaft posts + thrust bosses.
module fixed_part() {
    union() {
        translate([base_x0, base_y0, 0])
            cube([base_x1 - base_x0, base_y1 - base_y0, base_t]);
        for (x = [0, C]) translate([x, 0, 0]) {
            cylinder(r = boss_r, h = boss_z1);                 // thrust boss
            translate([0, 0, base_t])
                cylinder(r = post_r,
                         h = (x == 0 ? dpost_z1 : gpost_z1) - base_t);
        }
    }
}

// ---------------- assembly ----------------
module assembly() {
    color("gray")      fixed_part();
    color("crimson")   rotate([0, 0, theta])
                           translate([0, 0, disc_z0]) drive_wheel();
    color("steelblue") translate([C, 0, wheel_z0])
                           rotate([0, 0, psi(theta)]) geneva_wheel();
}

if (part == "drive")
    translate([0, 0, disc_z0]) drive_wheel();
else if (part == "geneva")
    translate([C, 0, wheel_z0]) geneva_wheel();
else if (part == "fixed")
    fixed_part();
else
    assembly();