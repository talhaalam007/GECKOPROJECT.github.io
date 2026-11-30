# 02 CAD and drawings

* `cad_source/parts.py`: **editable parametric CAD**. Every part is a signed-distance-function model with named dimensions (servo sizes, clearances, link lengths). Change a number and re-export.
  * `python export_all.py` → STLs
  * `python assembly.py` → assembly and the 456 interference checks (`interference_report.json`)
  * `python drawings.py` → dimensioned drawings
  * `python render.py` → renders
* `STL/`: the final print files (the `_x4` files already contain all copies).
* `drawings/GeckoBot_Dimensioned_Drawings.pdf`: four sheets, 3 views each, third-angle projection, more than 30 dimensions, with tolerances and a title block.
* `renders/`: assembly reference (with/without shell, walking pose, front view). Exploded/assembly steps: `../04_Manufacturing/GeckoBot_v2_Assembly_Manual.pdf`.
* `dimension_check.csv`: fill in with caliper measurements of the printed parts.

**STEP:** the CAD kernel is mesh/SDF based, so STL is the exchange format. To make STEP files: open an STL in FreeCAD → Part workbench → *Create shape from mesh* (sewing tolerance 0.1) → *Convert to solid* → *Export STEP*.

Requirements: Python 3, numpy, scikit-image (marching cubes), matplotlib.
