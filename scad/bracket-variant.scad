/* Parametric shelf bracket — every dimension in mm.
   Change a number, re-render, you have a new part. */

// ---- Parameters ----------------------------------
arm_length  = 150;    // how far the shelf arm reaches
back_height = 95;    // how tall the wall plate is
thickness   = 6;     // stock thickness of both plates
width       = 34;    // how wide the bracket is
screw_d     = 4.3;   // M4 clearance: 4.0 nominal + 0.3 FDM fit
screw_count = 3;     // holes per face
gusset_r    = 30;    // radius of the concave web
$fn         = 72;    // curve smoothness

// ---- Build ---------------------------------------
module gusset() {
    translate([thickness, width, thickness])
        rotate([90, 0, 0])
            linear_extrude(width)
                difference() {
                    square(gusset_r);
                    translate([gusset_r, gusset_r]) circle(gusset_r);
                }
}

module screw_holes() {
    for (i = [1:screw_count])                     // wall plate, drilled in X
        translate([-1, width/2, back_height * i/(screw_count+1)])
            rotate([0, 90, 0]) cylinder(d = screw_d, h = thickness + 2);
    for (i = [1:screw_count])                     // shelf arm, drilled in Z
        translate([arm_length * i/(screw_count+1), width/2, -1])
            cylinder(d = screw_d, h = thickness + 2);
}

module bracket() {
    difference() {
        union() {
            cube([thickness,  width, back_height]);  // wall plate
            cube([arm_length, width, thickness]);     // shelf arm
            gusset();
        }
        screw_holes();
    }
}

bracket();
