// 5:1 planetary gearbox, module 1.5, 20 deg pressure angle, spur gears.
// Sun 12T (input) -> 3x planet 18T on carrier (output), ring 48T fixed.
// All parts exported in assembled position, main axis = Z.

/* [Main parameters] */
m        = 1.5;    // module (mm)
Ns       = 12;     // sun teeth
Np       = 18;     // planet teeth
Nr       = 48;     // ring teeth  (= Ns + 2*Np, (Ns+Nr)/3 integer)
alpha    = 20;     // pressure angle (deg)
face     = 8;      // face width (mm)
bl_sun   = 0.2;    // total backlash thinning on sun tooth (mm)
bl_pl    = 0.2;    // total backlash thinning on planet tooth (mm)
bl_ring  = 0.2;    // total backlash thinning on ring tooth (mm)
bore     = 5.2;    // shaft bore (mm) for 5 mm shafts
pin_d    = 5.0;    // carrier pin diameter (mm), fused into carrier
part     = "all";  // "sun" | "planet1" | "planet2" | "planet3" | "ring" | "carrier" | "all"
anim     = 0;      // carrier rotation angle (deg), for animation

/* [Derived] */
rs  = m*Ns/2;          // 9.0
rp  = m*Np/2;          // 13.5
rr  = m*Nr/2;          // 36.0
cdist = rs + rp;       // 22.5 centre distance
phase_p = 360/Np/2;    // 10 deg planet phase (gap faces sun & ring at t=0)

/* [Layout along Z] */
ring_z0 = 0;  ring_z1 = face;        // 0..8
sun_z0  = 0;  sun_z1  = face;        // 0..8
carr_z0 = face + 1;                  // 9
carr_z1 = carr_z0 + 4;               // 13
pin_z0  = 0.5;                       // pin bottom, 0.5 above Z=0

/* [Ring / carrier sizes] */
ring_r_out   = 41;   // ring outer radius (envelope 82 mm < 110)
carr_r       = 26;   // carrier disc radius (covers pins at 22.5 + 2.5)

// ---------- involute helpers ----------
function inv(ad) = (tan(ad) - ad*PI/180)*180/PI;   // involute fn, degrees in / degrees out
                                                  // (OpenSCAD tan() takes DEGREES)

// half tooth-angle (deg) at radius rr for an external or internal gear tooth
// centred on angle 0, with total thinning bl (mm) at the pitch circle.
function psi(rr, N, bl) =
    let(r = m*N/2, rb = r*cos(alpha),
        hp = (PI/(2*N) - bl/(2*r))*180/PI)
    hp + inv(alpha) - inv(acosa(min(1, rb/rr)));

function acosa(x) = acos(x);

// half tooth-angle for an INTERNAL gear tooth: thin at tip, fat at root (rack-like)
function psi_int(rr, N, bl) =
    let(r = m*N/2, rb = r*cos(alpha),
        hp = (PI/(2*N) - bl/(2*r))*180/PI)
    hp - inv(alpha) + inv(acosa(min(1, rb/rr)));

// radii list from rlo to rhi
function linsp(rlo, rhi, n) = [ for(i=[0:n]) rlo + (rhi-rlo)*i/n ];

function P(rr, a) = [rr*cos(a), rr*sin(a)];

// ---------- external gear 2D profile (tooth centred on +X) ----------
function ext_tooth(ac, N, bl, rstart, ra, rf, drop) = concat(
    [ for(rr = linsp(rstart, ra, 16)) P(rr, ac - psi(rr,N,bl)) ],
    [ for(t=[1:3]) P(ra, ac - psi(ra,N,bl) + 2*psi(ra,N,bl)*t/4) ],
    [ for(rr = linsp(ra, rstart, 16)) P(rr, ac + psi(rr,N,bl)) ],
    drop ? [ P(rf, ac + psi(rstart,N,bl)) ] : [],
    [ for(t=[1:3]) P(rf, ac + psi(rstart,N,bl) + (360/N - 2*psi(rstart,N,bl))*t/4) ]
);

module ext_gear_2d(N, bl) {
    r = m*N/2; rb = r*cos(alpha); ra = r + m; rf = r - 1.25*m;
    rstart = max(rb, rf);           // flank starts at base circle if undercut region
    drop = rf < rb;
    pts = [ for(k=[0:N-1]) each ext_tooth(k*360/N, N, bl, rstart, ra, rf, drop) ];
    polygon(pts);
}

// ---------- ring gear inner boundary (internal teeth, tooth centred on +X) ----------
function ring_tooth(ac, N, bl, rt, rroot) = concat(
    [ for(rr = linsp(rroot, rt, 16)) P(rr, ac - psi_int(rr,N,bl)) ],
    [ for(t=[1:3]) P(rt, ac - psi_int(rt,N,bl) + 2*psi_int(rt,N,bl)*t/4) ],
    [ for(rr = linsp(rt, rroot, 16)) P(rr, ac + psi_int(rr,N,bl)) ],
    [ for(t=[1:3]) P(rroot, ac + psi_int(rroot,N,bl) + (360/N - 2*psi_int(rroot,N,bl))*t/4) ]
);

module ring_inner_2d(N, bl) {
    r = m*N/2; rt = r - m; rroot = r + 1.25*m;
    pts = [ for(k=[0:N-1]) each ring_tooth(k*360/N, N, bl, rt, rroot) ];
    polygon(pts);
}

// ---------- parts ----------
module sun() {
    translate([0,0,sun_z0])
        linear_extrude(face)
            difference() { ext_gear_2d(Ns, bl_sun); circle(d=bore, $fn=64); }
}

module planet_body() {   // built at origin, phase applied by caller
    linear_extrude(face)
        difference() { ext_gear_2d(Np, bl_pl); circle(d=bore, $fn=64); }
}

module planets(ang=undef) {
    a = is_undef(ang) ? 0 : ang;
    for(i=[0:2])
        if (part == "all" || part == str("planet", i+1))
            rotate([0,0, a + i*120])
                translate([cdist,0, sun_z0])
                    rotate([0,0, -(8/3)*a + phase_p])   // spin relative to carrier; absolute = -(5/3)*a + phase_p
                        planet_body();
}

module ring() {
    translate([0,0,ring_z0])
        linear_extrude(ring_z1-ring_z0)
            difference() { circle(r=ring_r_out, $fn=128); ring_inner_2d(Nr, bl_ring); }
}

module carrier(ang=undef) {
    a = is_undef(ang) ? 0 : ang;
    rotate([0,0,a])
        difference() {
            union() {
                translate([0,0,carr_z0]) cylinder(r=carr_r, h=carr_z1-carr_z0, $fn=96);
                for(i=[0:2])
                    rotate([0,0,i*120]) translate([cdist,0,pin_z0])
                        cylinder(d=pin_d, h=carr_z0+0.5-pin_z0, $fn=48);
            }
            translate([0,0,carr_z0-1]) cylinder(d=bore, h=carr_z1-carr_z0+2, $fn=64);
        }
}

// ---------- output ----------
if (part == "sun")        sun();
else if (part == "planet1" || part == "planet2" || part == "planet3") planets();
else if (part == "ring")   ring();
else if (part == "carrier") carrier();
else {
    color("goldenrod")   rotate([0,0,5*anim]) sun();   // sun turns 5x carrier
    color("steelblue")   planets(anim);
    color("gray")        ring();
    color("seagreen", 0.55) carrier(anim);
    color("orange", 0.9) translate([0,0,-2]) cylinder(d=5, h=16, $fn=32); // input shaft stub
}