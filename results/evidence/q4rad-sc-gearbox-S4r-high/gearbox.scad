// Two-stage spur-gear reduction box, overall 12:1, module 1.5, 20 deg PA.
// Shafts parallel to Z. Every part exported in its assembled position.
// PART selects what to render/export: "all", "gear_in", "gear_mid", "gear_out", "housing".
// ANIM in [0,1] turns the input one full revolution (used for the animation).

// ---------------- parameters ----------------
M      = 1.5;    // module (mm)
PA     = 20;     // pressure angle (deg)
FACE   = 8;      // face width of every gear (mm), spec 6..10
BORE   = 5.2;    // shaft bore (mm) for 5 mm steel shafts
THIN   = 0.1;    // tooth thickness reduction at pitch circle per gear (mm)
                 // -> circumferential backlash ~0.2 mm at each mesh

Z1 = 12;  Z2 = 36;   // stage 1: 36/12 = 3 : 1
Z3 = 12;  Z4 = 48;   // stage 2: 48/12 = 4 : 1   (3*4 = 12 : 1)

D1 = M*(Z1+Z2)/2;    // centre distance input-middle  = 36.0
D2 = M*(Z3+Z4)/2;    // centre distance middle-output = 45.0
OUT_ANG = 45;        // direction of output shaft as seen from middle shaft (deg)

IN_POS  = [-D1, 0];
OUT_POS = [D2*cos(OUT_ANG), D2*sin(OUT_ANG)];

// Axial layers (compound gear lets the two stages stack in Z):
ZL1 = 4;                  // stage-1 gears: z = 4 .. 12
ZL2 = ZL1 + FACE + 2;     // stage-2 gears: z = 14 .. 22 (2 mm gap, no contact)
HUB_R = 6.5;              // hub joining the two gears of the compound part

// Housing
CLEAR = 2;    // radial clearance gear tip -> cavity wall
WALL  = 2.5;  // wall thickness
PLATE = 2;    // base / top plate thickness
HGT   = ZL2 + FACE + 2*PLATE;   // 26 mm total

PART = "all";
ANIM = 0;

// ---------------- phasing ----------------
// A gear is generated with a tooth centred on local angle 0 deg.
// Mesh rule along the line of centres (direction alpha, driver -> driven):
//   driver:  tooth pointing at driven        -> phi_d = alpha (mod 360/Zd)
//   driven:  tooth space pointing at driver  -> phi_v = alpha+180 - half pitch (mod 360/Zv)
function mmod(a,b) = a - floor(a/b)*b;
A12 = 0;                  // direction input -> middle  (+X)
A34 = OUT_ANG;            // direction middle -> output (45 deg)
PHI1 = mmod(A12,          360/Z1);
PHI2 = mmod(A12+180-(360/Z2)/2, 360/Z2);
PHI3 = mmod(A34,          360/Z3);
PHI4 = mmod(A34+180-(360/Z4)/2, 360/Z4);

// animation angles
ROT1  = 360*ANIM;                 // input
ROTM  = -ROT1*Z1/Z2;              // middle compound part
ROT4  = -ROTM*Z3/Z4;              // output

// ---------------- involute tooth profile ----------------
// NOTE: OpenSCAD trig functions take DEGREES. inv(a) must return degrees too:
// inv_deg(a) = tan(a) - a(radians) = (tan(a) - a*PI/180) * 180/PI
function invd(a) = (tan(a) - a*PI/180)*180/PI;   // involute function, degrees out
function polar(r,a) = [r*cos(a), r*sin(a)];

module gear2d(N) {
    rp = M*N/2;
    rb = rp*cos(PA);
    ra = rp + M;              // addendum  = 1.0 m
    rf = rp - 1.25*M;         // dedendum  = 1.25 m
    hp = (PI*M/2 - THIN)/(2*rp)*180/PI;  // half tooth angle at pitch circle (deg)
    bb = hp + invd(PA);                   // half flank angle at base circle (deg)
    bt = hp + invd(PA) - invd(acos(rb/ra));// half tooth angle at tip (deg)
    p  = 360/N;
    nf = 10;   // involute samples per flank
    nt = 4;    // tip arc segments
    nr = 3;    // root arc segments
    pts = [ for (i = [0:N-1]) let(c = i*p) each concat(
        [ polar(rf, c-bb), polar(rb, c-bb) ],                       // radial below base circle
        [ for (j=[1:nf]) let(r = rb+(ra-rb)*j/nf) polar(r, c-(hp+invd(PA)-invd(acos(rb/r)))) ],
        [ for (j=[1:nt-1]) polar(ra, c-bt + 2*bt*j/nt) ],
        [ for (j=[nf:-1:0]) let(r = rb+(ra-rb)*j/nf) polar(r, c+(hp+invd(PA)-invd(acos(rb/r)))) ],
        [ polar(rf, c+bb) ],
        [ for (j=[1:nr-1]) polar(rf, c+bb + (p-2*bb)*j/nr) ]
    ) ];
    polygon(pts);
}

module gear(N, phi, z0) {
    translate([0,0,z0]) rotate([0,0,phi])
        linear_extrude(FACE)
            difference() { gear2d(N); circle(d=BORE, $fn=64); }
}

// ---------------- parts (assembled positions) ----------------
module gear_in() {                       // g1 on input shaft
    translate([IN_POS[0], IN_POS[1], 0]) gear(Z1, PHI1 + ROT1, ZL1);
}

module gear_mid() {                      // compound: g2 (stage 1) + g3 (stage 2) + hub
    rotate([0,0,ROTM]) translate([0,0,0]) difference() {
        union() {
            gear(Z2, PHI2, ZL1);
            gear(Z3, PHI3, ZL2);
            translate([0,0,ZL1]) cylinder(r=HUB_R, h=ZL2+FACE-ZL1, $fn=64);
        }
        translate([0,0,-1]) cylinder(d=BORE, h=HGT+2, $fn=64);  // through-bore over the hub
    }
}

module gear_out() {                      // g4 on output shaft
    translate([OUT_POS[0], OUT_POS[1], 0]) gear(Z4, PHI4 + ROT4, ZL2);
}

module shaft_holes() {
    for (pos = [IN_POS, [0,0], OUT_POS])
        translate([pos[0], pos[1], -1]) cylinder(d=BORE, h=HGT+2, $fn=64);
}

module housing() {
    rtips = [M*Z1/2+M, M*Z2/2+M, M*Z4/2+M];   // tip radii of g1, g2, g4
    centers = [IN_POS, [0,0], OUT_POS];
    module hullc(r) { hull() for (i=[0:2]) translate(centers[i]) circle(r=r[i], $fn=96); }
    difference() {
        union() {
            linear_extrude(PLATE) hullc([for (r=rtips) r+CLEAR+WALL]);            // base
            linear_extrude(HGT) difference() {                                    // walls
                hullc([for (r=rtips) r+CLEAR+WALL]);
                hullc([for (r=rtips) r+CLEAR]);
            }
        }
        shaft_holes();   // 5.2 mm through-hole on every shaft axis (base plate)
    }
}

// ---------------- selection ----------------
if      (PART == "gear_in")  gear_in();
else if (PART == "gear_mid") gear_mid();
else if (PART == "gear_out") gear_out();
else if (PART == "housing")  housing();
else {
    color("steelblue")   gear_in();
    color("goldenrod")   gear_mid();
    color("indianred")   gear_out();
    color("lightgray", 0.55) housing();
}