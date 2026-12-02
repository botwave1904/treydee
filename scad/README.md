# Tested OpenSCAD files

Every file here was rendered and exported to a manifold STL on this machine
with OpenSCAD before being written into the course. They are not untested samples.

| File | What it shows |
|---|---|
| `bracket.scad` | The 4-step parametric method. Shelf bracket, concave gusset, screw holes placed by a `for` loop, `assert` range guard. |
| `bracket-variant.scad` | The same code with five numbers changed. Proof that a parametric model is a function of its inputs. |
| `tray-customizer.scad` | MakerWorld Customizer ready. Tabs, sliders, dropdowns, checkbox, font picker, BOSL2 rounding, embossed label, four `assert` guards. |

## Render locally

    openscad -o out.stl bracket.scad
    openscad -o out.png --imgsize=1000,750 --camera=0,0,18,58,0,25,330 bracket.scad

## Libraries

`tray-customizer.scad` needs BOSL2. The MakerWorld library set is installed at:

    ~/.local/share/OpenSCAD/libraries/
      BOSL2/  UB.scad/  KeyV2/  gridfinity-rebuilt-openscad/  threads-scad/

Those are the same libraries MakerWorld's Parametric Model Maker provides, so a
script that renders locally has a good chance of rendering there too.
