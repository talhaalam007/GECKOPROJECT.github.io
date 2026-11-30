# CAD review

The supplied manufacturing STL parts and Plates 1–3 are preserved without geometric changes. Plate 1B is omitted. Editable source is Python signed-distance geometry, not native SolidWorks features.

The source collision JSON contains 456 checks and 12 listed foot–forearm overlaps of 0.79–0.91 mm near stop cases. It is not a collision-free certification. The physical ankle stops and the 62° firmware limit need inspection; source elbow checks stop at 60°.

The foot drawing previously dimensioned the bounding region of the field as the physical sole envelope. Reviewed dimensions now use the sampled solid boundary (approximately 37.6 mm transverse span and 41.6 mm fore–aft extent). The silicone-key holes are Ø1.6 mm (0.8 mm radius), not Ø0.8 mm. Process captions now match the supplied print settings. Tolerances are manufacturing targets, not achieved accuracy. Forearm and foot sheets include a third orthographic reference view.

The native mesh simplifier used by the original exporter is absent from the archive. A fast-simplification fallback is added for portability; face-count reduction is not a certified maximum-deviation bound. `export_all.py` builds one part per job, with quantity metadata; output naming now says `single` where the historical job said `x4`. These regenerated files are not the distributed four-copy print masters. The hollow-post script is a separate historical generator. Verify coordinates, dimensions, closure and print layout after regenerating anything.

The source mesh report contains historical names and some one-copy dimensions. The current delivered-file bounds and triangle/header checks are recorded separately in verification/mesh_file_checks.json. Neither report establishes printed fit or strength.
