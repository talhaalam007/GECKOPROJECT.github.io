# GeckoBot

Gecko-inspired adaptive-traction crawler


# Abstract and contents

GeckoBot is a four-legged, ESP32-controlled crawler developed for the MEC482 L3 adaptive-traction challenge. The revised mechanism uses four MG995 shoulder servos, four SG90 elbow servos and an SG90 tail. Printed links carry replaceable silicone pads, while passive ankle joints allow each foot to accommodate the ramp surface. A phone interface provides steering, calibration and trial controls. The control software uses filtered MPU6050 pitch to change the gait and uses ultrasonic progress and battery current as traction and load proxies.

The quasi-static analysis predicts that a 15° ramp requires a friction coefficient of at least 0.268. Using the estimated 0.712 kg mass gives a normal force of 6.75 N and a downslope force of 1.81 N. These are calculated design values. The supplied bench log contains 3,434 readable records; the mean paired voltage–current product for 434 STAND/WALK records is 4.84 W. The team reports completing the 0.5 m climb at 15°, but no retained ramp measurements, repeated-trial results or demonstration recording accompany that account. Consequently, no pad superiority, measured climbing speed, slip percentage, energy per metre or success rate is inferred.

The prototype transfers compliant contact, directional pad geometry and staged foot release from gecko locomotion. It is evaluated as a friction-driven incline crawler. True nanoscale gecko adhesion and vertical climbing are outside the demonstrated scope.

| Section | Page |
|---|---|
| 1–3  Biological basis, requirements and selection | 3–5 |
| 4–5  Mechanical design and manufacturing | 6–7 |
| 6–7  Force, torque and gait analyses | 8–9 |
| 8–11  Electronics, sensing, control and tuning | 10–13 |
| 12–14  Results, experimental method and validation | 14–16 |
| 15  Conclusions and references | 17 |
| Appendices A–F  Evidence, BOM and drawings | 18–23 |


# 1. Biological basis and project scope

The engineering question is whether a compliant, textured foot and a slower, longer-contact gait can improve repeatable travel on a 15° incline relative to a flat silicone baseline. The robot must support its own weight, release each foot without excessive drag and alter its traction response using sensor feedback. Its external gecko shape is secondary to these measurable functions. The working hypothesis is that textured pads reduce calibrated slip relative to flat pads under otherwise matched conditions; a separate comparison tests automatic versus fixed traction settings.

## 1.1 Literature and engineering transfer

Autumn et al. [1] measured trotting geckos climbing a vertical force-platform track. Their results show coordinated attachment, force production and release rather than continuous attachment throughout a step. GeckoBot therefore separates stance, a small landing adjustment, late-stance release and swing. The firmware allocates 13% of stance to the landing adjustment and 25% to release. The latter is a robot tuning choice; it is not the 37% detachment fraction reported for the animals.

Wang et al. [2] found that locomotion and the roles of individual feet vary with travel direction on a vertical surface. This supports considering foot placement and gait timing together. It does not directly establish that GeckoBot’s particular trot-to-crawl transition is biologically optimal. Jagnandan and Higham [3] linked tail movement to pelvic rotation and step length in leopard geckos. The robot has a rigid trunk and no equivalent pelvic mechanism, so its actuated tail is an optional experimental feature with no demonstrated performance benefit.

| Biological feature | Robot implementation | Testable effect |
|---|---|---|
| Compliant toe contact | Cast silicone on replaceable printed feet | Difference from flat-pad baseline |
| Directional contact structure | Moulded lamella-like grooves | Forward versus reversed pad response |
| Attachment and release sequence | Landing and peel angle adjustments | Slip and energy with peel ON/OFF |
| Multiple supporting feet | Higher-duty crawl on inclines | Progress and roll variation |

## 1.2 Adhesion boundary

Gecko setae can generate dry adhesion through van der Waals interactions [4]. The printed mould and cast silicone pads do not reproduce that microscopic setal architecture. Their intended effects are compliance, surface conformity and frictional traction. No pull-off-force test or microscopic evidence establishes a gecko-like adhesive mechanism in this prototype.


# 2. Requirements and evidence

The L3 brief requires original contact pads and linkage, at least two active drive elements, inclination or encoder feedback, and a current sensor or contact-force proxy. Functional acceptance is a 0.5 m climb along a 15° ramp with a working sensor-triggered traction adjustment. The common requirements also include original CAD, two manufactured functional parts, baseline comparison, ten independent trials per condition, uncertainty analysis and electrical, fit and stop checks.

| ID | Quantified requirement | Present evidence |
|---|---|---|
| R1 | Travel ≥0.5 m along a 15° ramp | Team-reported demonstration; no retained run record |
| R2 | Sensor-triggered traction response | Pitch/slip scheduling implemented in source; bench sensor records |
| R3 | ≥10 independent trials per pad/condition | Trial plans supplied; completed records absent |
| R4 | Measure speed, slip, maximum incline and J/m | Logging code and templates; no defensible ramp statistics |
| R5 | At least two custom functional parts | Frame, arms, forearms and feet in CAD and build photographs |
| R6 | Low-voltage DC, normally ≤12 V | 2S architecture: 7.4 V nominal, 8.4 V fully charged |
| R7 | Budget ≤AED 800 unless approved | Supplied estimated BOM: AED 401 |
| R8 | ≥8 critical dimensions and justified fits | Dimensioned drawings and source parameters; inspection sheet blank |
| R9 | Rapid disconnect and environment safety check | Holder switch and software stop specified; signed test record absent |

## 2.1 Team responsibilities

| Work package | Name | Student ID |
|---|---|---|
| Mechanical design and fabrication | ________________ | ________________ |
| Electronics and embedded control | ________________ | ________________ |
| Experiments and analysis | ________________ | ________________ |
| Documentation and integration | ________________ | ________________ |

The supplied photographs establish assembly progress, while the serial records establish recorded controller states and sensor outputs. Neither source substitutes for a controlled, independently restarted ramp trial. A hardware state is treated as verified only when the corresponding test record identifies the revision and outcome.


# 3. Concept comparison and selected design

The initial four-servo concept used a compact chassis and one driven joint per leg. The revised design separates shoulder sweep from elbow lift so that a returning foot can be unloaded. Three mechanisms were compared in the supplied design proposal. The following matrix reconstructs that comparison; dated individual concept sheets and individual ownership records were not supplied.

| Criterion | Weight | A: four servos | B: eight leg servos | C: geared crawler |
|---|---|---|---|---|
| Biological fidelity | 25% | 3 | 5 | 2 |
| Predicted traction / stability | 20% | 2 | 4 | 5 |
| Feasibility with owned parts | 20% | 4 | 4 | 3 |
| Sensor feedback opportunity | 15% | 3 | 5 | 3 |
| Manufacturability | 10% | 4 | 4 | 3 |
| Cost | 10% | 4 | 4 | 3 |
| Weighted score /5 | 100% | 3.20 | 4.40 | 3.15 |

Scores use a 1–5 scale. The weighted score is the sum of rating × fractional weight. They express engineering judgement, not experimental performance. Concept B gives each leg two controlled motions and leaves pad geometry accessible for comparison. Its penalties are greater mass, more wiring, increased supply demand and a longer calibration process.

![Figure 1. Supplied CAD assembly of the selected two-joint-per-leg mechanism; electronic detail is simplified.](../../assets/img/cad.jpg)

The selected crawler has eight leg joints plus the optional tail servo. Shoulder yaw supplies fore–aft foot sweep, elbow rotation lifts or lowers the foot, and a free ankle pin permits passive foot rotation. Differential left/right stride commands provide a turning mechanism in software. Turning radius and turn repeatability have not been measured.


# 4. Mechanical design and assembly

![Figure 2. Joint naming viewed from above. FL/FR are front left/right; RL/RR are rear left/right.](../../assets/img/legmap.jpg)

The frame integrates four MG995 shoulder pockets, a tail-servo pocket, cable openings and mounting locations for the front sensor bracket and shell posts. The main body spans 190 × 74 mm; the rear tab extends the frame envelope to approximately 205 × 74 mm. This is the frame size, not the complete foot-to-foot or tail-to-head robot envelope. The complete robot envelope depends on joint pose and tail position.

Each printed upper-arm hub mounts to an actual MG995 horn. The SG90 elbow body sits in the arm’s fin pocket, and its single-arm horn engages the forearm recess. The commercial horn transmits spline torque; the printed part is not intended to act as an unqualified printed spline. Retaining screws and horn engagement must be checked on the purchased servo batch.

| Feature | Nominal value | Design purpose |
|---|---|---|
| Shoulder axes | x = ±75; y = ±24 mm | Symmetric four-leg layout |
| Shoulder–elbow length L1 | 58 mm | Yaw sweep leverage |
| Elbow–ankle length L2 | 34 mm | Lift geometry |
| Forearm offset Xoff | 12.05 mm | Included in inverse kinematics |
| Passive foot travel | ±40° nominal stop | Surface accommodation |
| Ankle pin / bore | 1.75 / 2.0 mm | Free-turning filament hinge |

Four identical upper arms, forearms and feet are used. The right-side assemblies are reoriented so all toes face the head. Each ankle uses a roughly 15 mm filament pin retained at its ends while leaving the hinge free. Shell parts and the tray are removable so the wiring and battery remain accessible.


# 5. Manufacturing, tolerances and materials

| Critical feature | Nominal dimension / clearance | Verification method |
|---|---|---|
| Frame deck | 3.0 mm | Caliper thickness |
| Perimeter wall | 2.4 mm | Caliper and print inspection |
| MG995 case reference | 40.7 × 19.7 mm | Measure actual case before fit |
| MG995 pocket | 41.3 × 20.3 mm nominal | 0.3 mm clearance per side |
| MG995 fastener pilot | Ø2.5 mm | Screw engagement without splitting |
| SG90 reference | 22.8 × 12.2 × 22.7 mm | Purchased-servo comparison |
| SG90 fastener pilot | Ø1.7 mm | Screw engagement check |
| Forearm plate / clevis opening | 4.5 / 5.1 mm | 0.3 mm clearance per side |
| Foot plate / silicone pad | 2.0 / 2.5 mm nominal | Caliper and casting inspection |
| Ankle pin bore | Ø2.0 mm | Free rotation and retention |

A 0.3 mm side clearance is a design allowance for FDM surface roughness and component variation, not a measured printer accuracy. The supplied dimension-inspection sheet has no completed measurements. The source interference file contains 456 sampled checks and 12 listed foot–forearm overlaps of 0.79–0.91 mm, including stop-angle cases. Intended stop contact must be distinguished from obstructed travel during physical inspection. Elbow samples stop at 60°, while the firmware permits 62°; the file does not establish collision-free operation over the full commanded range.

The supplied process uses an Ender-3 V2, PLA, a 0.4 mm nozzle, a 205°C nozzle and a 60°C bed. Frame settings are 0.28 mm layers, three walls and 12% gyroid infill. Arms use 0.20 mm layers, three walls and 20% infill; forearms and feet use 30% infill. The textured mould uses 0.16 mm layers to resolve its grooves. Hollow posts use three walls and zero infill. Shell sections require the specified tree supports. These are individual-part reference presets. The combined-plate README instead specifies 60 mm/s, Plate 1 at 0.28 mm/15% gyroid, Plate 2 at 0.20 mm/40% gyroid, and Plate 3 at 0.28 mm/10% infill. No retained G-code record identifies the actual settings used.

The three complete print plates are retained: Plate 1 for the frame, arms, tail and bracket; Plate 2 for the mould, feet, forearms, tray and posts; Plate 3 for the shell. Plate 1B is excluded. Individual “x4” files already contain four copies. The optional flat mould is retained for the baseline comparison; it is a different file from Plate 1B.

A controlled pad comparison requires the same silicone batch and cure conditions for both textures. The mould uses nominal 1.0 mm groove width, 2.0 mm pitch, 1.0 mm depth and 30° inclination. Its relief can add 1.0 mm beyond the nominal 2.5 mm pad base, so textured and flat pads are not automatically thickness-matched. Material, cure time, thickness and release residue affect traction and must be recorded. Final assembly follows shoulder centring, horn attachment, elbow fitting, free ankle assembly, pad installation, cable routing and clearance inspection.


# 6. Ramp forces and actuator loading

![Figure 3. Quasi-static ramp free-body diagram. Resolved weight components are not additional external forces.](../../assets/fig/fbd.png)

N = mg cos θ;     Frequired = mg sin θ;     μs,min = Frequired/N = tan θ

The component mass budget totals 0.712 kg; no scale measurement is provided. With g = 9.81 m/s², W = 6.985 N. At 15°, N = 6.747 N and Frequired = 1.808 N, giving μs,min = 0.268. A chosen 30% design allowance gives μtarget ≈ 0.348. This allowance is not a measured dynamic-friction coefficient.

| Ramp angle | Normal force (N) | Downslope force (N) | Minimum μs |
|---|---|---|---|
| 15° | 6.747 | 1.808 | 0.268 |
| 20° | 6.563 | 2.389 | 0.364 |
| 30° | 6.049 | 3.492 | 0.577 |

For a two-stance-leg load estimate, the shoulder lever arm is R = 58 + 34 sin 8° = 62.73 mm. Including a scuff allowance of 0.15W gives τshoulder = [(W sin15° + 0.15W)/2]R = 0.0896 N·m = 0.913 kgf·cm. The allowance represents uncertain drag; it is not a measured force. A four-leg sit-to-stand estimate gives τelbow = (W/4)(0.034 sin60°) = 0.0514 N·m = 0.524 kgf·cm.

The source uses nominal stall torques of 9.4/11 kgf·cm for MG995 at 4.8/6 V and 1.8 kgf·cm for SG90 at 4.8 V [5,6]. A ratio to stall torque is only a screening margin. It does not establish continuous-duty capacity, gear life, servo authenticity or safety under an uneven load. The SG90 operating-voltage rating and the shared supply must be resolved before using a 6 V rail.


# 7. Leg kinematics and gait stability

r(α) = L1 + L2 sin α;     R = √(r² + xo²)

ψ = asin(X/R) − atan2(xo, r);     xo = side × 12.05 mm

The inverse kinematics converts the desired fore–aft foot coordinate X and elbow angle α into shoulder yaw ψ. The coordinate includes the side-dependent offset; X cannot be replaced by half the stride without that offset. For the left leg at α = 8° and x = +32 mm excursion, X = 12.05 + 32 = 44.05 mm and ψ ≈ 32.72°. Commands are limited to ±35° shoulder yaw, −5° to 62° elbow angle and ±30° tail yaw. These are software bounds, not measured joint feedback.

![Figure 4. Scheduled stance intervals in the source firmware. Actual contact requires observation or sensing.](../../assets/fig/gaits.png)

The flat schedule uses a 0.55 stance duty factor, 64 mm excursion and 0.80 Hz cycle frequency. The crawl schedule uses 0.75 duty factor, with reduced excursion and frequency as slope increases. Elbow motion from 8° stance toward 48° lift gives an ideal ankle rise of 34(cos8° − cos48°) = 10.92 mm. Passive-foot stops, horn offsets and compliant pad deformation affect actual toe clearance.

A three-foot support polygon is more favourable for slow motion than a two-foot trot, but the nominal crawl is not guaranteed statically stable. A previous centred-CoM planar calculation reaches zero margin, omits CoM height and does not validate an incline. At height h above the ramp, the gravity projection moves downslope by h tanθ; h = 60 mm would shift it by 16.1 mm at 15°. This is an illustrative sensitivity, not a measured CoM. Contact transitions and turning require further checks.


# 8. Power architecture and electrical limits

![Figure 5. Reviewed target power topology. Module ratings and loaded voltages require verification; this is not an as-built certification.](../../assets/fig/power.png)

The documented target uses two 18650 cells in series: 7.4 V nominal and 8.4 V fully charged. Pack positive passes through the holder switch and INA219 high-side shunt before splitting into a servo regulator branch and a logic branch. The INA219 therefore measures the downstream branch total at that location, including regulation losses. All grounds share a common reference. Servo load current uses dedicated wiring rather than breadboard rails or the ESP32 power pins.

The proposed XL4015 setting is 6.0 V. The actual SG90 manufacturer page specifies 4.8 V [6], so a shared 6.0 V rail cannot be approved solely from the servo name. The installed units need a documented rating, or the rail arrangement must be revised to suit them. A “5 A” converter label also does not establish continuous delivery to nine servos under the final cooling and battery conditions.

The L7805 branch supplies nominal 5 V to USB VBUS. Its typical dropout is about 2 V under the datasheet condition [8]; a pack sagging near 6.18 V may not sustain a regulated 5 V output. Separate branches reduce direct rail coupling but do not prevent shared-battery sag or guarantee brownout immunity. The regulator needs its specified local capacitors and thermal review. A suitable 5 V switching regulator is a possible revision, subject to validation.

With a 0.1 Ω shunt and ±320 mV input range, the configured INA219 range is approximately ±3.2 A [7]. The 3.0 A software threshold sits close to that limit. Saturation, shunt heating and wiring ratings must be checked before treating it as a dependable overload detector. The holder switch remains the physical disconnect; detaching PWM leaves the servo supply live.


# 9. Signal wiring and measurement chain

| Channel | Joint / sensor | ESP32 GPIO |
|---|---|---|
| 0 / 1 | FL shoulder / elbow | 13 / 14 |
| 2 / 3 | FR shoulder / elbow | 16 (RX2) / 17 (TX2) |
| 4 / 5 | RL shoulder / elbow | 18 / 19 |
| 6 / 7 | RR shoulder / elbow | 23 / 27 |
| 8 | Tail | 32 |
| I²C | SDA / SCL | 21 / 22 |
| Ultrasonic | TRIG / ECHO | 25 / 26 |
| Status | On-board LED | 2 |
| Optional relay | Disabled: USE_RELAY = 0 | 4 reserved |

The ESP32 variant is the classic ESP-WROOM-32 DevKit. GPIO16/17 are used as servo outputs rather than UART2. The primary console remains UART0 at 115200 baud. GPIO2 is used by the status LED, so it is incorrect to describe every strapping pin as unused. A different ESP32 family or PSRAM-equipped board requires a new pin/resource check.

## 9.1 Sensors

The MPU6050 and INA219 share I²C at addresses 0x68 and 0x40. The tilt filter combines accelerometer pitch with gyro integration, then smooths pitch over roughly 1.5 s for gait decisions. The MPU mounting convention is chip-side up with its X arrow forward. The raw current conversion assumes a 0.1 Ω shunt; a different breakout requires recalibration.

The supplied pin diagram places HC-SR04 VCC on 3.3 V. The HC-SR04 specification lists a 5 V supply [12]; this arrangement therefore needs a module-specific functional check. In a reviewed 5 V arrangement, ECHO must be reduced to a 3.3 V-compatible level. A 10 kΩ upper / 15 kΩ lower divider gives approximately 3.0 V from a 5.0 V echo. This divider is a proposed wiring correction and is not visible as a verified feature in the supplied photographs.

A stationary target board lets decreasing ultrasonic distance approximate forward progress. Pitch, yaw, target angle, beam loss and body oscillation can change the reading without true translation. Sensor resolution is not the same as accuracy: the INA219’s 4 mV bus step and 10 µV shunt step do not establish system uncertainty. Reference-angle, ruler-distance and meter/load checks are needed before quantitative validation.


# 10. Embedded controller and feedback

![Figure 6. Control architecture reconstructed from the supplied source. Servos receive commanded angles; joint position is not measured by the ESP32.](../../assets/fig/architecture.png)

The controller uses Arduino-ESP32 and ESP32Servo [11]. The baseline configuration is phone control: USE_PS4 = 0 and USE_RELAY = 0. The ESP32 creates the open “GeckoBot” Wi-Fi network and serves the interface at http://192.168.4.1. Drive, Trials and Calibrate tabs provide joystick commands, sit/stand/freeze actions, direction/trim adjustment and CSV downloads. Optional Bluepad32 code is present but is outside the default build.

| Layer | Implementation |
|---|---|
| Motion state | OFF, SIT, STAND, WALK, CALIBRATE, FREEZE, E-STOP |
| Control update | Nominal 100 Hz; dt capped at 0.05 s |
| Servo signals | 50 Hz PWM; nominal 1500 µs centre |
| Joint limiting | Angle clamp plus slew limit up to 300°/s |
| Traction scheduling | Filtered pitch, hysteretic climb state, gait blending |
| Progress feedback | Cycle-distance proxy adjusts stride and landing angle |
| Monitoring | Current threshold, low-voltage response, command timeout |
| Data | 20 Hz trial buffer; persistent summary CSV |

Pitch above 8° enters climb mode; pitch below 5° exits it. A separate continuous schedule starts at 5° and reaches full reduction at 25°. At 15°, the scheduling fraction is 0.5, giving a base 50 mm excursion and 0.625 Hz frequency before speed and slip scaling. Crawl duty approaches 0.75 through a gradual blend. The larger landing angle is a contact adjustment, not a measured normal-force controller.

The source’s cycle proxy is s = 1 − Δd/S, where S is the commanded foot excursion. It is not yet calibrated as physical slip: for an ideal body-fixed stance sweep, no-slip body advance per cycle can scale as S/duty. Turning and sonar alignment add further error. A no-slip reference advance or tracked video is needed before reporting this value as a measured slip percentage.


# 11. Calibration, tuning and code review

| Parameter | Source setting | Interpretation |
|---|---|---|
| Stride / frequency endpoints | 64→36 mm; 0.80→0.45 Hz | Pitch-scheduled reduction |
| Stance / lift / sit | 8° / 48° / 60° | Nominal elbow commands |
| Landing / release | 3° / 6° | Geometric contact adjustments |
| High / low proxy threshold | 0.25 / 0.10 | 2 high cycles reduce; 5 low cycles restore |
| Stride scale bounds | 0.50–1.00 | Limits adaptive reduction |
| Current response | >3.0 A for 300 ms | Pause; 3 events in 10 s stop signals |
| Low battery settings | 6.6 V at low load; 5.6 V sag | 5 s persistence; not cell-level protection |
| Command timeout | 700 ms | Manual motion commands return to zero |
| Trial / buffer | 500 mm or 60 s; 1800 rows | Nominal 90 s buffer at 20 Hz |

Calibration begins with the robot supported clear of the floor and the horns unloaded. The centre test applies 1500 µs before the horns are fitted. The Calibrate page stores direction signs and trims in Preferences. Each joint is checked individually at a small angle, followed by ankle freedom, toe orientation, cable clearance and a slow full-body sit/stand check. A 500–2500 µs library attachment range does not establish that every purchased servo safely accepts those endpoints.

The supplied main firmware and tests are preserved to identify the controller revision associated with the bench log. Review found unresolved issues: lost ultrasonic echoes can leave stale distance values; the trial routine refreshes its own command timer, so manual link-loss behaviour does not apply during an automatic trial; and a power-off action can discard an active trial without a summary. Logged frequency omits speedScale and slipScale frequency factors, and pad/peel/auto labels in a detailed-log download are taken from current settings rather than a frozen per-trial record.

The original trial-analysis script has been replaced with a parser that ignores empty planned rows, validates records and uses the Student-t distribution for confidence intervals. No hardware execution or target-board compilation was performed during this documentation review. Existing bench operation and static/source checks are therefore kept separate from a fresh firmware validation. The repository’s code-review notes identify the corrections needed before a new formal data collection.


# 12. Recorded bench results

![Figure 7. Actual serial-log samples from 30 November 2026. Repeated samples are not independent experiment repetitions.](../../assets/fig/bench_sag.png)

| Quantity | Value | Selection / interpretation |
|---|---|---|
| Readable state records | 3,434 | Regex-matched main-firmware serial lines |
| Low-current rest voltage | 7.971 V mean | 593 samples: I <0.01 A and V >7 V |
| STAND/WALK records | 434 | 121 STAND and 313 WALK; V >5 V |
| STAND/WALK mean current | 0.740 A | Descriptive sample mean |
| STAND/WALK mean voltage | 6.741 V | Same paired records |
| STAND/WALK mean V × I | 4.839 W | Mean of individual paired products |
| Largest printed current | 1.10 A | Sampled maximum; not stall-current certification |
| Minimum V in >5 V set | 6.18 V | Selected recorded minimum |

The log also contains OFF, SIT, CALIBRATE, FREEZE and E-STOP states. Their presence proves that those states were recorded, not that every safety response passed a formal test. The current/voltage fit is V ≈ 7.939 − 1.620I across selected operating records. The slope describes the recorded supply path across mixed states; it is not an isolated measurement of battery internal resistance.

The paired-product calculation corrects the earlier use of rest voltage multiplied by loaded current. The log has no reliable elapsed-time column for integrating a run, and the photographs identify an earlier power-wiring stage. Accordingly, these results do not verify the final XL4015 arrangement, establish total usable battery energy or justify a runtime claim.


# 13. Controlled experiment and analysis method

The primary comparison is P1 flat silicone versus P2 lamella-like silicone on the same ramp surface. A second comparison holds pad geometry fixed and switches automatic traction adjustment ON/OFF. P0 hard plastic, reversed P2R and peel ON/OFF are additional conditions, not substitutes for the required repeated primary comparison. These comparisons are specified methods; completed measurements were not included in the archive.

| Control | Method |
|---|---|
| Run length and angle | Mark a 0.5 m along-ramp segment; measure 15° independently |
| Replication | At least 10 independently restarted runs per primary condition |
| Order | Alternate or randomise conditions; record order and battery state |
| Pad condition | Same batch, cure, thickness, cleaning and contact surface |
| Robot configuration | Fixed mass, firmware, tail state, speed and starting pose |
| Progress measurement | Ruler/video reference plus fixed ultrasonic target board |
| Failures | Retain failed runs, stop reason, distance and time |
| Maximum incline | Independent angle-search repetitions per pad with the same pass criterion |

v = d/t;     E = Σ[(Pi + Pi+1)/2] Δt;     e = E/d  (J/m)

s = 1 − dmeasured/dreference;     Δ% = 100(meanP2 − meanP1)/|meanP1|

Distance is measured along the ramp, not as its horizontal projection. The reference distance for slip must be calibrated for the commanded gait; raw stride excursion is not automatically equivalent to robot advance. Energy must use simultaneous voltage/current and actual timestamps. Energy per metre is undefined for zero progress and is not recorded as zero efficiency cost. Maximum traversable incline is recorded separately from a fixed-angle climb.

For each condition, report the number of independent runs, successes/attempts, mean, sample standard deviation and a confidence interval where justified. The mean interval is x̄ ± t0.975,n−1 SD/√n for n≥2. A comparison should use a confidence interval for the difference or another justified method; overlap of two separate confidence intervals is not by itself a valid significance test.

An uncertainty budget should include distance reference, timing, current calibration, voltage calibration, ramp angle and repeatability. For independent small uncertainties, uv/v ≈ √[(ud/d)²+(ut/t)²] and uμ ≈ sec²θ uθ with angular uncertainty in radians. No numerical system uncertainty is claimed without calibration observations.


# 14. Demonstration status and verification

The team reports that GeckoBot completed the 0.5 m traverse on a 15° incline. This is retained as a team-reported demonstration. No video, timestamped ramp log, independent angle record or completed pad-comparison table was supplied. The report therefore does not attach a time, speed, slip percentage, energy-per-metre value, number of successful runs or statistical confidence to that account. A working sensor-triggered response during the climb also remains unverified by the retained records.

| Check | Evidence retained | Assessment |
|---|---|---|
| Original mechanism and manufacture | CAD, drawings and assembly photographs | Documented |
| Sensor/controller bring-up | Bench logs and screenshots | Documented bench activity |
| 0.5 m at 15° | Team account only | Reported; independent record absent |
| Traction response during climb | Firmware implementation | Not established by a retained climb trace |
| 10 trials per pad | Empty trial templates and run plan | Not established |
| Electrical/load validation | Bench voltage/current samples | Partial; final power revision unresolved |
| Fit and tolerance verification | Nominal CAD; blank inspection sheet | Partial |
| Software and physical stop | Code, E-STOP log states, holder switch | Formal disconnect test not recorded |
| Bounded-ramp safety | Protocol specified | Signed/recorded test absent |

## 14.1 Reliability and risk control

A bounded ramp close to floor level limits the consequences of a fall. The test area should remain clear of hands during motion. The physical switch must be reachable without entering a moving linkage. PWM detachment may allow the body to collapse or slide; FREEZE holds its last commanded pose and is not a power isolation function. Cell charging, pack protection and current-path capacity require lab review.

The photograph of the belly is explicitly labelled as preceding the XL4015 rewire. The provided “as built” wiring caption is stronger than the evidence supports, so the reviewed schematic is labelled as a target topology. The same revision must appear in photographs, wiring, code configuration and trial metadata before those records can be treated as one validated system.


# 15. Discussion, conclusions and references

The revised two-joint leg provides a practical mechanism for sweeping a loaded foot and lifting its return stroke. Passive ankles and cast pads offer a clear route to investigating compliant traction. The force calculation supports the feasibility of a modest 15° target, but the minimum friction coefficient is a necessary static condition rather than a guarantee of locomotion. Gait stability, load distribution, pad release and supply sag remain coupled.

The retained evidence supports an assembled custom crawler, functioning bench instrumentation and implemented adaptive-gait logic. The team also reports a successful incline traverse. A quantitative advantage for textured pads, automatic traction control or tail motion cannot be concluded from the available records. Completing the comparative measurements and resolving the mixed-servo power supply would make the design conclusions substantially stronger.

## References

[1] Autumn, K., Hsieh, S. T., Dudek, D. M., Chen, J., Chitaphan, C., & Full, R. J. (2006). Dynamics of geckos running vertically. Journal of Experimental Biology, 209, 260–272. https://doi.org/10.1242/jeb.01980

[2] Wang, Z., Wang, J., Ji, A., Zhang, Y., & Dai, Z. (2011). Behavior and dynamics of gecko’s locomotion: The effects of moving directions on a vertical surface. Chinese Science Bulletin, 56, 573–583. https://doi.org/10.1007/s11434-010-4082-7

[3] Jagnandan, K., & Higham, T. E. (2017). Lateral movements of a massive tail influence gecko locomotion: An integrative study comparing tail restriction and autotomy. Scientific Reports, 7, 10865. https://doi.org/10.1038/s41598-017-11484-7

[4] Autumn, K., et al. (2002). Evidence for van der Waals adhesion in gecko setae. PNAS, 99, 12252–12256. https://doi.org/10.1073/pnas.192252799

[5] Tower Pro. MG995 robot servo product specification (page also carries MG996R naming). https://towerpro.com.tw/product/mg995-robot-servo-180-rotation/

[6] Tower Pro. SG90 Analog: 4.8 V operating-voltage specification. https://towerpro.com.tw/product/sg90-analog/

[7] Texas Instruments. (2015). INA219 datasheet, SBOS448G. https://www.ti.com/lit/ds/symlink/ina219.pdf

[8] STMicroelectronics. (2025). L78 positive voltage regulator ICs, DS0422 Rev. 38. https://www.st.com/resource/en/datasheet/l78.pdf

[9] EcoCation. 20 outstanding examples of biomimicry. Inspiration catalogue. https://ecocation.org/examples-of-biomimicry/

[10] Abu Dhabi University. MEC482: Biomimetic/Bio-inspired Mechatronics Project, supplied course brief, sections 1, L3 and 5–9.

[11] Espressif Systems. Arduino-ESP32 documentation. https://docs.espressif.com/projects/arduino-esp32/en/latest/ ; ESP32Servo source. https://github.com/madhephaestus/ESP32Servo

[12] ElecFreaks. Ultrasonic Ranging Module HC-SR04 specification. https://cdn.sparkfun.com/datasheets/Sensors/Proximity/HCSR04.pdf


# Appendix A. Build evidence and source record

![Figure A1. Assembled robot (left) and belly wiring before the XL4015 rewire (right). Both are supplied photographs; neither documents the ramp demonstration.](../../assets/img/photo_pair.jpg)

![Figure A2. Horn interfaces and passive ankle assembly from the supplied CAD instructions. Commercial horns and retaining screws carry servo torque.](../../assets/img/assembly_pair.jpg)

| Archive | Contents |
|---|---|
| 02_CAD_Drawings | Editable Python geometry, STL parts, assembly viewer and dimensioned drawings |
| 03_Electronics_Control | Main firmware, config, phone UI, tests and reviewed wiring notes |
| 04_Manufacturing | Three print plates, settings and assembly references; Plate 1B excluded |
| 05_RawData_Analysis | Original bench logs, empty trial templates and reviewed analysis |
| 06_Photos_Videos | Supplied component, build, bench and prototype photographs |
| 07_AI_Log | Attribution, representative tasks and verification status |

AI assistance is disclosed for supplied CAD/scripts, embedded code and report drafting, and for this documentation review. Photographs and original bench logs are retained as supplied. Recalculated figures are labelled as analysis; no experimental results are synthesized. The supplied AI log attributes earlier assistance to Claude on 28–30 November 2026. This review used ChatGPT/Codex on 30 November 2026. Student verification and contribution signatures remain for the team to complete. Full source listings and test descriptions are included in the repository and code collection.


# Appendix B. Bill of materials

See BOM.csv for the complete AED 401 supplied estimate.


# Appendix C. Frame drawing

See 02_CAD_Drawings/drawings/GeckoBot_Dimensioned_Drawings.pdf.


# Appendix D. Upper arm drawing

See 02_CAD_Drawings/drawings/GeckoBot_Dimensioned_Drawings.pdf.


# Appendix E. Forearm drawing

See 02_CAD_Drawings/drawings/GeckoBot_Dimensioned_Drawings.pdf.


# Appendix F. Foot drawing

See 02_CAD_Drawings/drawings/GeckoBot_Dimensioned_Drawings.pdf.
