# 3D printing course — Kyle

Everything here is local. Nothing is published anywhere.

## Read in this order

| # | PDF | Pages | What it covers |
|---|-----|-------|----------------|
| 1 | `pdf/01-start-here.pdf` | 5 | What the machine is doing, which printer for which job, your first print, the one habit that matters |
| 2 | `pdf/02-big-manual.pdf` | 14 | Six facts behind every setting, the settings tiers, calibration order, filaments, do/don't, troubleshooting, multi-colour, customising downloads, design-for-FDM numbers, a four-week plan |
| 3 | `pdf/03-cheat-sheets.pdf` | 3 | Two wall-pinnable pages: filament table + machine limits, and symptom → fix |
| 4 | `pdf/04-parametric-design.pdf` | 13 | Models that resize themselves. The six-step method, tool comparison, MakerWorld Parametric Model Maker, two worked examples |

Print #3 double-sided and pin it above the printer.

## What else is in here

```
specs/printers.yaml   The number authority. Printer limits, filament temps, design
                      clearances - each row with its source and the date checked.
                      If a number here and a number in a PDF disagree, this wins.

scad/                 Three OpenSCAD files. Every one was rendered and exported to a
                      manifold STL on this machine before it went in the book.
                      bracket.scad, bracket-variant.scad, tray-customizer.scad

html/                 PDF sources. Edit these, then run ./build.sh
build.sh              Rebuilds all PDFs. Injects the CSS first - do not skip it.

models/               Qwen3.5-9B.Q4_K_M.gguf (5.3 GB), the OpenSCAD fine-tune.
                      NOT yet evaluated. See HANDOFF-local-fleet.md before trusting it.
```

## Libraries installed for you

`~/.local/share/OpenSCAD/libraries/` now holds BOSL2, UB.scad, KeyV2,
gridfinity-rebuilt-openscad and threads-scad — the same set MakerWorld's
Parametric Model Maker provides. Note the version caveat in Book 4: your
OpenSCAD is 2021.01 and the BOSL2 checkout is current HEAD, so they are not
the same *versions* MakerWorld runs.

## Rebuilding

```bash
cd ~/Documents/3d-docs
./build.sh
```

## Next piece of work

`HANDOFF-local-fleet.md` — the game plan for the local model fleet, the offline
3D assistant, and skill-enforcement. Hand that file to a fresh session.
