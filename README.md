# GeckoBot — gecko-inspired adaptive-traction crawler

MEC482 · L3 · Abu Dhabi University

![GeckoBot CAD assembly](assets/img/cad.jpg)

GeckoBot uses four MG995 shoulders, four SG90 elbows, a tail SG90, passive ankle joints and replaceable silicone feet. An ESP32 creates a phone-control interface and schedules the gait from pitch and progress feedback.

## Project website

Open `index.html` through a local web server, or publish the root of this repository through GitHub Pages. The site includes mechanics, electronics/control, testing, the build record and downloads, with an interactive static assembly model. See [PUBLISHING.md](PUBLISHING.md) for the publishing steps. No account-specific live URL has been invented.

## Evidence and scope

The supplied archive contains an assembled prototype, photographs and bench logs. The team reports a 0.5 m climb on a 15° ramp, but no retained ramp log/video or completed repeated pad-comparison dataset accompanies that account. No measured ramp speed, slip percentage, J/m, maximum incline or success rate is claimed. Silicone geometry transfers compliant frictional contact, not proven nanoscale gecko adhesion.

The estimated mass is 0.712 kg and the supplied BOM estimate totals AED 401. At 15°, the calculated quasi-static minimum friction coefficient is 0.268. The 3,434 readable bench records include 434 STAND/WALK records with mean paired V×I of 4.839 W. Samples are not independent trial repetitions.

## Contents

| Directory | Contents |
|——-|——-|
| [02_CAD_Drawings](02_CAD_Drawings) | Python geometry, original STL parts, corrected dimensioned drawings |
| [03_Electronics_Control](03_Electronics_Control) | Supplied main firmware, twelve tests, code review, target wiring |
| [04_Manufacturing](04_Manufacturing) | Three complete print plates, process settings and assembly figures |
| [05_RawData_Analysis](05_RawData_Analysis) | Original bench data, analysis scripts and empty trial templates |
| [06_Photos_Videos](06_Photos_Videos) | Supplied photos and debug screenshots; no ramp video supplied |
| [07_AI_Log](07_AI_Log) | AI attribution and verification boundaries |
| [08_Report_Presentation/report](08_Report_Presentation/report) | Editable Word, PDF and Markdown report |
| [downloads](downloads) | Convenient report, firmware, CAD and data bundles |
| [verification](verification) | Review findings, checks and hashes |

Plate 1B is excluded. Individual `x4` STL files contain four copies. The optional flat-pad mould is retained as a baseline tool. No native SolidWorks feature-tree files are present in this revised archive.

## Firmware

Use `03_Electronics_Control/firmware/GeckoBot/GeckoBot.ino` together with `config.h` and `web_page.h`. The original supplied source is preserved. Its default is a classic ESP-WROOM-32 DevKit, ESP32Servo, phone-only control (`USE_PS4=0`) and no relay (`USE_RELAY=0`). Wi-Fi is `GeckoBot`; the robot UI is `http://192.168.4.1`. The public documentation site is separate from that local control page.

No new ESP32 target-board compile or hardware validation was performed during this review. Pin and pulse limits, saved trims and direction signs must match the actual robot. Read [CODE_REVIEW.md](03_Electronics_Control/CODE_REVIEW.md) before collecting formal data. The proposed 6 V servo rail, installed SG90 rating, L7805 headroom and current-path capacity remain unresolved. Software E-STOP detaches signals; the physical switch disconnects power.

Historical relay/ADC/centering tests are not all drop-in tests of the final wiring. Test09 erases calibration. Test-sketch context is listed in the code review.

## Reproduce analysis and drawings

Install Python dependencies from `requirements.txt`. Run `python 05_RawData_Analysis/reviewed_analysis.py` for the report predictions and actual bench summary. Run `python 05_RawData_Analysis/analyze_trials.py actual_trials_summary.csv` only on exported observations. Empty run plans do not become measurements. Run `python 02_CAD_Drawings/cad_source/drawings.py` to rebuild reviewed drawing sheets.

`export_all.py` is a historical one-part builder and now uses a portable decimator if its original native tool is absent. Its regenerated files do not reconstruct the distributed four-copy plate arrangement. Its original solid-post builder predates `hollow_post.py`. The distributed STL masters and three print plates are preserved; regenerated geometry needs fresh inspection before use. See [CAD review](02_CAD_Drawings/CAD_REVIEW.md).

## Attribution

The source archive attributes earlier AI assistance to Claude. Report editing, website construction and the current review also used ChatGPT/Codex. See the [AI Use Log](07_AI_Log/AI_Use_Log.md). Academic papers are linked by DOI in the report and website; full papers and the private course brief are not republished in this package.
