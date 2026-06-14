// ═══════════════════════════════════════════════════════════════════
//  PlaneCards — 3D Printed Case  v1.0
//  Pi Zero 2W + Waveshare 2.7" e-Paper HAT V2 + MakerSpot AH10094
//
//  Print settings:
//    Material : PETG (preferred) or PLA
//    Layer    : 0.2 mm
//    Walls    : 3 perimeters
//    Infill   : 20% gyroid
//    Supports : none needed
//
//  Two parts printed side-by-side:
//    Left  : shell  (main body + hub pocket)
//    Right : back lid  (flat, 4× M3×8 self-tapping screws)
//
//  Hub orientation in pocket:
//    68 mm runs LEFT → RIGHT  (X axis)
//    37 mm runs UP  ↑ DOWN    (Y axis)
//    12 mm runs FRONT→ BACK   (Z axis, seated against back wall)
//    USB-A short face exits through RIGHT wall of case
//    OTG cable exits LEFT face and routes up to Pi OTG port
//
//  ⚠  Verify before slicing:
//    - Button slot Y positions  (measured from HAT top)
//    - PWR IN slot X position   (Pi PWR port ~54 mm from Pi left edge)
//    - Hub pocket Y position    (should clear Pi port edge with 1-2 mm)
// ═══════════════════════════════════════════════════════════════════

$fn = 48;

// ── Tuneable parameters ──────────────────────────────────────────────
WALL   = 2.5;   // general wall thickness (mm)
FWALL  = 3.0;   // front face (display side) wall thickness
TOL    = 0.5;   // per-side cavity clearance
CR     = 3.0;   // outer corner radius
SCREW  = 2.8;   // M3 self-tapping pilot hole diameter (shell)
SCREW_C = 3.3;  // M3 clearance hole diameter (lid)

// ── Measured component dimensions ────────────────────────────────────
HAT_W  = 86;    // HAT PCB width  (confirmed)
HAT_H  = 56;    // HAT PCB height (confirmed)
STACK  = 23;    // Pi + HAT assembled depth (confirmed: 2.3 cm)

HUB_X  = 68;    // Hub length — runs left↔right in case
HUB_Y  = 37;    // Hub width  — runs up↕down in case
HUB_Z  = 12;    // Hub depth  — from back wall (thinnest dim)

// ── Derived case outer dimensions ────────────────────────────────────
CW = HAT_W + WALL * 2;               // 91 mm
CH = HAT_H + WALL * 4 + HUB_Y;      // 56+10+37 = 103 mm
CD = FWALL + STACK + WALL;           // 3+23+2.5 = 28.5 mm

HAT_SEC_H = HAT_H + WALL * 2;       // 61 mm  (main body section)
HUB_SEC_H = HUB_Y + WALL * 2;       // 42 mm  (hub section)

// ── Pi Zero 2W port positions ─────────────────────────────────────────
// Pi (65×30 mm) is centered under the 86×56 mm HAT.
// Pi left edge is (86-65)/2 = 10.5 mm from HAT left edge.
// Ports are on the Pi's long edge; distances from Pi left:
//   OTG port  ≈ 41 mm  →  case X ≈ WALL + 10.5 + 41 = 54.5 mm
//   PWR IN    ≈ 54 mm  →  case X ≈ WALL + 10.5 + 54 = 67.5 mm
PI_OTG_X = WALL + (HAT_W - 65) / 2 + 41;   // ≈ 54.5 mm
PI_PWR_X = WALL + (HAT_W - 65) / 2 + 54;   // ≈ 67.5 mm

// ── Display window ────────────────────────────────────────────────────
// 1.5 mm larger than active area each side for bezel clearance
DW = 62;  DH = 42;
DX = WALL + (HAT_W - DW) / 2;   // 3 + 12 = 15 mm from left
DY = WALL + (HAT_H - DH) / 2;   // 3 + 7  = 10 mm from top

// ── Hub pocket position ───────────────────────────────────────────────
// USB-A end (right) is flush with the inner right wall.
// OTG cable end (left) at HUB_PX, routes up through cable channel.
HUB_PX = CW - WALL - HUB_X;     // left edge ≈ 20.5 mm from left
HUB_PY = HAT_SEC_H + WALL;      // top  edge ≈ 63.5 mm from top
HUB_PZ = WALL;                   // seated against back wall

// ── Button positions on HAT (4 tactile switches, right edge) ─────────
// Evenly spaced across HAT height — adjust Y values if needed.
BTN_Y = [
    WALL + HAT_H * 1/5,   // K1 ≈ 13.7 mm
    WALL + HAT_H * 2/5,   // K2 ≈ 24.9 mm
    WALL + HAT_H * 3/5,   // K3 ≈ 36.1 mm
    WALL + HAT_H * 4/5    // K4 ≈ 47.3 mm
];
BTN_Z_CTR = CD - FWALL - 3;     // ≈ 22.5 mm from back (near HAT PCB)
BTN_SLOT  = 7;                   // slot size (mm) — rectangular, tolerant

// ══════════════════════════════════════════════════════════════════════
//  Helper: rounded rectangle box
// ══════════════════════════════════════════════════════════════════════
module rbox(w, h, d, cr = CR) {
    hull()
        for (x = [cr, w - cr], y = [cr, h - cr])
            translate([x, y, 0])
                cylinder(r = cr, h = d);
}

// ══════════════════════════════════════════════════════════════════════
//  SHELL
// ══════════════════════════════════════════════════════════════════════
module shell() {
    difference() {

        // ── Outer body ────────────────────────────────────────────────
        rbox(CW, CH, CD);

        // ── 1. HAT + Pi interior cavity (loads from back) ─────────────
        translate([WALL - TOL, WALL - TOL, WALL])
            cube([HAT_W + TOL*2, HAT_H + TOL*2, STACK + TOL]);

        // ── 2. Hub pocket (12 mm deep from back wall) ─────────────────
        translate([HUB_PX - TOL, HUB_PY - TOL, HUB_PZ])
            cube([HUB_X + TOL*2, HUB_Y + TOL*2, HUB_Z + TOL]);

        // ── 3. OTG cable channel ──────────────────────────────────────
        // Slot through the floor between Pi cavity and hub pocket.
        // Allows the hub's left-end OTG cable to reach the Pi OTG port.
        // Runs from hub left end (HUB_PX) across to Pi OTG X position.
        translate([HUB_PX - TOL,
                   HAT_SEC_H - WALL,
                   HUB_PZ])
            cube([PI_OTG_X - HUB_PX + 14,
                  WALL * 3,
                  HUB_Z + TOL]);

        // ── 4. Display window (front face) ────────────────────────────
        translate([DX, DY, CD - FWALL])
            cube([DW, DH, FWALL + 1]);

        // ── 5. Button slots × 4 (right face, near front) ─────────────
        for (by = BTN_Y)
            translate([CW - WALL,
                       by - BTN_SLOT/2,
                       BTN_Z_CTR - BTN_SLOT/2])
                cube([WALL + 1, BTN_SLOT, BTN_SLOT]);

        // ── 6. USB-A opening (right face, hub section) ────────────────
        // Exposes the hub's right short face (37×12 mm)
        translate([CW - WALL,
                   HUB_PY - TOL,
                   HUB_PZ])
            cube([WALL + 1, HUB_Y + TOL*2, HUB_Z + TOL]);

        // ── 7. PWR IN slot (right face, Pi port level) ────────────────
        // Pi PWR IN faces toward the hub section in the assembly.
        // Slot cut into right face at approximate Pi port height.
        // ⚠ Adjust PI_PWR_X and Y range to match your actual hardware.
        translate([CW - WALL,
                   HAT_SEC_H - 16,   // ≈ 45 mm from top — verify!
                   CD - FWALL - 9])
            cube([WALL + 1, 10, 8]);

        // ── 8. M3 screw pilot holes × 4 (back face, corners) ─────────
        for (x = [6, CW - 6], y = [6, CH - 6])
            translate([x, y, -0.1])
                cylinder(d = SCREW, h = WALL + 1);

        // ── 9. Pi SD card slot (left face, lower Pi area) ─────────────
        // Optional: uncomment if you need SD card access without opening
        // translate([-0.1, WALL + 2, CD - FWALL - 8])
        //     cube([WALL + 1, 14, 6]);
    }
}

// ══════════════════════════════════════════════════════════════════════
//  BACK LID
// ══════════════════════════════════════════════════════════════════════
module lid() {
    difference() {
        rbox(CW, CH, WALL);
        // M3 clearance holes (slightly larger than shell pilot holes)
        for (x = [6, CW - 6], y = [6, CH - 6])
            translate([x, y, -0.1])
                cylinder(d = SCREW_C, h = WALL + 2);
    }
}

// ══════════════════════════════════════════════════════════════════════
//  OUTPUT — shell left, lid right (both print flat on bed)
// ══════════════════════════════════════════════════════════════════════
shell();
translate([CW + 12, 0, 0]) lid();
