/* Parametric Desk Tray — MakerWorld Customizer ready.
   Every variable above the first module() becomes a form control. */

include <BOSL2/std.scad>

/* [Size] */
// Outside length (mm)
tray_l = 120;        // [60:5:220]
// Outside width (mm)
tray_w = 80;         // [40:5:180]
// Outside height (mm)
tray_h = 35;         // [15:1:80]

/* [Walls] */
// Wall thickness (mm)
wall = 2.0;          // [1.2:0.2:4]
// Floor thickness (mm)
floor_t = 1.6;       // [0.8:0.2:4]
// Corner rounding (mm)
corner_r = 6;        // [0:1:20]

/* [Compartments] */
// Dividers across the length
divisions = 3;       // [1:1:8]
// Divider thickness (mm)
div_t = 1.6;         // [0.8:0.2:3]

/* [Label] */
// Emboss a label on the front face
show_label = true;
// Label text
label = "DESK";
// Label font
label_font = "Liberation Sans:style=Bold";  // font
// Label height (mm)
label_size = 8;      // [4:1:16]

/* [Hidden] */
eps = 0.01;

module __Customizer_Limit__ () {}   // nothing below here reaches the form

// ---- derived -------------------------------------------------
inner_l = tray_l - 2 * wall;
inner_w = tray_w - 2 * wall;
inner_h = tray_h - floor_t;
bay     = (inner_l - (divisions - 1) * div_t) / divisions;

assert(tray_l > 2 * wall + 10, "tray_l too small for this wall thickness");
assert(tray_w > 2 * wall + 10, "tray_w too small for this wall thickness");
assert(tray_h > floor_t + 5,   "tray_h too small for this floor thickness");
assert(bay > 5, "too many divisions for this length — each bay would be under 5 mm");
assert(corner_r < min(tray_l, tray_w) / 2, "corner_r too large for these outside dimensions");

// ---- geometry ------------------------------------------------
module shell() {
    difference() {
        // BOSL2 cuboid rounds corners without minkowski(),
        // which times out on the MakerWorld renderer.
        cuboid([tray_l, tray_w, tray_h],
               rounding = corner_r, edges = "Z", anchor = BOTTOM);
        translate([0, 0, floor_t])
            cuboid([inner_l, inner_w, inner_h + eps],
                   rounding = max(corner_r - wall, 0.1), edges = "Z", anchor = BOTTOM);
    }
}

module dividers() {
    for (i = [1 : divisions - 1])
        translate([-inner_l/2 + i * bay + (i - 0.5) * div_t, 0, floor_t])
            cuboid([div_t, inner_w, inner_h], anchor = BOTTOM);
}

module label_text() {
    // emboss_d of the letters stands proud of the wall; the rest keys into it.
    emboss_d = 0.8;
    translate([0, -tray_w/2 - emboss_d/2, tray_h * 0.42])
        rotate([90, 0, 180])              // 180 about Z or the text reads mirrored
            linear_extrude(emboss_d + 0.6, center = true)
                text(label, size = label_size, font = label_font,
                     halign = "center", valign = "center");
}

module tray() {
    union() {
        shell();
        dividers();
        if (show_label && len(label) > 0) label_text();
    }
}

tray();
