# Review record — 30 November 2026

## Corrections included

- Rebuilt the report and six-page GitHub Pages site around the revised nine-servo design.
- Kept cover-page names, IDs, team number and signatures blank.
- Excluded Plate 1B while preserving the optional flat-pad mould.
- Recalculated the force/torque predictions and actual bench sample statistics.
- Corrected the source cost total to the supplied AED 401 subtotal; breadboard cost and proposed added electronics are not separately itemised.
- Labelled the 0.712 kg mass as an estimate and the 15°/0.5 m demonstration as team-reported.
- Removed unsupported pad-comparison statistics, runtime claims, collision-free claims and claims that a separate regulator prevents all brownouts.
- Corrected foot-drawing envelope dimensions and Ø1.6 mm silicone-key holes; reconciled drawing captions to the individual-part reference presets.
- Replaced contradictory wiring diagrams with a labelled target topology and GPIO/echo-divider reference. The final power hardware is not certified by these diagrams.
- Added a portable CAD simplifier fallback and documented the historical single-part exporter versus distributed four-copy masters.
- Replaced the trial-statistics parser so empty rows do not become trials and small-sample intervals use Student-t values.
- Preserved the supplied main firmware, config and phone UI unchanged; listed unresolved controller issues in CODE_REVIEW.md.

## Checks

See `mesh_file_checks.json` and `software_file_checks.json`. The review checked 16 binary STL files for header length, finite vertices, zero-area faces and bounds. The 13 individual/grouped part masters additionally have zero edges failing the two-face incidence check at the stated 5-decimal vertex merge tolerance. Those checks do not prove print strength or physical fit. The source collision record still contains 12 stop-region overlaps.

The actual pure inverse-kinematics function was extracted, compiled natively and exercised through 520 coordinate round trips. Analysis checks cover the n=10 t interval, empty/singleton handling, empty templates and undefined J/m at zero progress. Native compilation of that function is not an ESP32 firmware build. Python source compilation and website JavaScript syntax checks are recorded separately.

All six website pages were reviewed in the browser at desktop size. The preview environment has no usable WebGL context; a static CAD fallback is implemented. Interactive GLB rendering could not be certified in that environment. Mobile-preview results and final local-link checks are recorded in `web_review.json` when available.

## Evidence limits

No new physical measurements or ESP32 target-board compilation were performed. The original bench logs and photographs are retained without invented measurements. The team reports a 0.5 m climb at 15°, but no retained ramp video/log or completed repeated pad-comparison results accompany that account. No ramp means, SDs, success rates, slip percentages, energy/m or maximum-incline results are synthesized. The source contains no native SolidWorks feature-tree CAD.

The shared 6 V proposal versus installed SG90 ratings, L7805 dropout, current-path capacity, stop testing, ankle-stop travel and full quantitative validation remain open engineering items.
