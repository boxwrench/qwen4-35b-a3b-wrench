// Parametric 3D-printable enclosure for a small PCB
// Two parts: base (board on standoffs) + lid, joined by M3 screws into
// heat-set inserts (4.0 mm holes). Fully parametric.

/* [Part selection] */
part = "assembly"; // "base", "lid" or "assembly"

/* [Board] */
board_length = 60;        // X, mm
board_width  = 40;        // Y, mm
board_thk    = 1.6;       // PCB thickness, mm
component_height = 12;    // tallest component above board top, mm
hole_inset   = 3.5;       // mounting hole inset from each board edge, mm

/* [Fit and structure] */
clearance = 0.3;          // clearance around board / component envelope
wall      = 2.0;          // wall thickness
floor_t   = 2.0;          // floor thickness
standoff_height = 6.0;    // board bottom face Z in base coordinates

/* [Standoffs] */
standoff_d     = 6.5;     // post diameter
pilot_d        = 2.6;     // self-tapping pilot for M3
pilot_depth    = 3.5;     // pilot hole depth

/* [Screw bosses / heat-set inserts] */
boss_r       = 3.5;       // corner boss radius (M3 heat-set insert boss)
insert_d     = 4.0;       // heat-set insert hole diameter
insert_depth = 6.0;       // insert hole depth

/* [Lid] */
lid_t       = 2.0;
lid_margin  = 5.0;        // lid overhang beyond the base outer walls
lid_hole_d  = 3.4;        // M3 clearance hole

/* [USB-C] */
usb_w        = 12.5;      // opening width  (overmould clearance)
usb_h        = 7.0;       // opening height (overmould clearance)
usb_z_offset = 3.2;       // receptacle centre above board bottom face
usb_corner_r = 1.0;       // rounded corners inside the opening envelope
// receptacle opening itself is 9.0 x 3.4 (informational); the wall opening
// is sized for the 12.5 x 7.0 plug overmould that must pass through it.

$fa = 3; $fs = 0.4;

/* [Hidden] */
eps = 0.01;

// ---- derived geometry ----------------------------------------------------
// rim must clear the component envelope (+ clearance) AND keep the USB
// opening fully inside the wall (opening top + a wall's thickness above it)
rim_z = max(standoff_height + board_thk + component_height + clearance,
            standoff_height + usb_z_offset + usb_h / 2 + wall);
cav_x0   = -clearance;
cav_y0   = -clearance;
cav_lx   = board_length + 2 * clearance;
cav_ly   = board_width  + 2 * clearance;
out_x0   = -(clearance + wall);
out_y0   = -(clearance + wall);
out_lx   = board_length + 2 * (clearance + wall);
out_ly   = board_width  + 2 * (clearance + wall);
usb_yc   = board_width / 2;
usb_zc   = standoff_height + usb_z_offset;

function board_holes() = [
    [hole_inset,            hole_inset],
    [board_length - hole_inset, hole_inset],
    [hole_inset,            board_width - hole_inset],
    [board_length - hole_inset, board_width - hole_inset]
];
function boss_pos() = [
    [out_x0,             out_y0],
    [out_x0 + out_lx,    out_y0],
    [out_x0,             out_y0 + out_ly],
    [out_x0 + out_lx,    out_y0 + out_ly]
];

// ---- modules -------------------------------------------------------------
module cavity_cut() {
    translate([cav_x0, cav_y0, floor_t])
        cube([cav_lx, cav_ly, rim_z - floor_t + eps]);
}

module usb_cut() {
    // rounded-rectangle prism through the left wall (x = 0 short edge),
    // envelope exactly usb_w x usb_h, centred on the receptacle
    hull() {
        for (dy = [-(usb_w/2 - usb_corner_r), usb_w/2 - usb_corner_r],
             dz = [-(usb_h/2 - usb_corner_r), usb_h/2 - usb_corner_r])
            translate([out_x0 - 1, usb_yc + dy, usb_zc + dz])
                rotate([0, 90, 0])
                    cylinder(r = usb_corner_r, h = wall + clearance + 2);
    }
}

module base() {
    union() {
        difference() {
            union() {
                // floor + walls
                translate([out_x0, out_y0, 0])
                    cube([out_lx, out_ly, rim_z]);
                // round screw bosses at the four corners
                for (p = boss_pos())
                    translate([p[0], p[1], 0])
                        cylinder(r = boss_r, h = rim_z);
            }
            cavity_cut();
            // heat-set insert holes, opened upward at the rim
            for (p = boss_pos())
                translate([p[0], p[1], rim_z - insert_depth])
                    cylinder(d = insert_d, h = insert_depth + eps);
            // USB-C opening
            usb_cut();
        }
        // standoffs added after the cavity cut so they survive it;
        // board sits on them at z = standoff_height
        difference() {
            union() {
                for (p = board_holes())
                    translate([p[0], p[1], floor_t - eps])
                        cylinder(d = standoff_d, h = standoff_height - floor_t + eps);
            }
            for (p = board_holes())
                translate([p[0], p[1], standoff_height - pilot_depth])
                    cylinder(d = pilot_d, h = pilot_depth + eps);
        }
    }
}

module lid() {
    difference() {
        translate([out_x0 - lid_margin, out_y0 - lid_margin, rim_z])
            cube([out_lx + 2 * lid_margin, out_ly + 2 * lid_margin, lid_t]);
        for (p = boss_pos())
            translate([p[0], p[1], rim_z - eps])
                cylinder(d = lid_hole_d, h = lid_t + 2 * eps);
    }
}

// lid flipped so its flat outer face is on the bed (prints without supports)
module lid_for_print() {
    translate([0, 0, rim_z + lid_t])
        rotate([180, 0, 0])
            lid();
}

// ---- output --------------------------------------------------------------
echo(str("rim_z = ", rim_z, "  standoff_height = ", standoff_height,
         "  usb centre = (y=", usb_yc, ", z=", usb_zc, ")"));

if (part == "base") {
    base();
} else if (part == "lid") {
    lid_for_print();
} else {
    // assembly: both parts in place, board removed
    base();
    lid();
}