# Firmware review

The main firmware, config and phone page are preserved byte-for-byte from the supplied archive. This identifies the controller revision associated with the supplied bench record. Preservation is not certification of all operating states. The default build is phone-only on a classic ESP-WROOM-32 DevKit: USE_PS4=0, USE_RELAY=0.

## Findings before further formal measurements

| Finding | Effect | Required correction or verification |
|---|---|---|
| Sonar updates retain the last valid distance after echo loss | Stale distance may be used for trial termination or progress feedback | Timestamp valid echoes; expire old data; invalidate progress and stop automatic measurement on loss |
| Trial mode refreshes lastCmdMs itself | The manual 700 ms command timeout does not stop a trial when the phone disconnects | Define and test an independent trial link policy; retain physical disconnect access |
| Main-loop frequency is reduced by blocking network/startup work; dt is capped | Fixed-interval energy accumulation can undercount real elapsed time | Integrate with actual elapsed timestamps and document sensor sample age |
| Detailed-log frequency omits speedScale and slipScale factors | Exported commanded frequency can disagree with executed frequency | Log the actual final frequency used by the gait engine |
| Detailed-log metadata uses current pad/auto/peel settings | Changing settings before download can relabel past rows | Freeze trial metadata at start or store it per row; prevent condition changes mid-trial |
| powerOff clears trialOn without calling trialStop | A power action can lose the summary of an active run | Finalise the run with an explicit end reason before detaching PWM |
| stand/calibrate actions can change motion during a trial without finalising it | Trial state and motion mode may diverge | Route state changes through trial finalisation; disallow calibration during a run |
| Trial start does not reject invalid sonar or missing sensors | A run can proceed without usable progress or load feedback | Gate trial start on calibrated, fresh measurements and valid target geometry |
| IMU/INA flags identify initial detection, not continuing health | Later I²C failures can leave stale state active | Track successful reads and apply a documented failure response |
| Proxy slip = 1 − progress / stride excursion | It is not calibrated physical slip; ideal cycle advance can depend on duty factor | Calibrate reference advance against video/ruler data for each gait |
| Default E-STOP detaches PWM; no relay is enabled | Supply remains live and the body can fall or slide | Do not describe it as a power cut; test the holder switch independently |
| INA219 ±320 mV with 0.1 Ω shunt | Approx. ±3.2 A range, close to 3.0 A threshold | Check saturation, shunt power and peaks before relying on the overload response |
| Shared 6 V proposal includes SG90 servos | Installed units may not be rated for that rail | Use actual unit documentation; manufacturer SG90 Analog page specifies 4.8 V |
| Elbow software bound is 62°; collision samples stop at 60° | The full allowed range is not covered by the source check | Inspect both ends of travel and stop contact on the physical assembly |

## Test-sketch context

Test01 checks uploading/LED. Test02 and Test02b belong to the earlier relay experiment and are not the default no-relay topology. A 5 V relay coil is not qualified merely because its LED illuminates at 3.3 V. Test03 scans I²C; Test03b combines sensor readings; Test04 checks tilt sign; Test05 reads the shunt; Test06 checks ultrasonic range; Test07 centres all joints; Test08 checks joint order; Test09 removes saved trim/direction settings; Test10 reads an ADC divider.

The historical Test03b/Test06 3.3 V sonar comments are not a general wiring recommendation. A standard 5 V HC-SR04 needs a level-safe ECHO connection. Test04 does not qualify its initial gyro samples after failed reads, and Test05 does not fully validate I²C reads; neither substitutes for a calibrated meter. Test07/Test09 also toggle the old relay pin. Test09 intentionally erases stored calibration and should not be run casually on a tuned robot. Test10's divider and ADC require a known-voltage check.

The supplied bench evidence supports selected controller operation, not every test or protection pathway. No new ESP32 target-board compile or hardware test was performed in the documentation review. Native kinematics checks do not replace either step. Any changed firmware or power wiring needs a new labelled validation run; original logs cannot validate a later revision.
