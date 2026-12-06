# GestureForge work session · Sunday, December 6, 2026

## Session plan

1. **Start in parallel.** The Unity group sets up one shared desktop scene and walks each teammate through editing and running it. On the collection side, one person connects the Neural Band to a Mac while another builds the laptop GUI against synthetic samples.
2. **Run one collection session together.** A wearer names a gesture, records it, discards a bad attempt, and saves a good one. Reopen that trial and check the signal and label before collecting the rest of the pilot.
3. **Demo and handoff.** The session targets are a scene a second teammate can edit and a labeled live dataset collected through the GUI. As soon as the scene runs, the integration owner can test a game action with a synthetic gesture. The next milestone is triggering that same action with a newly trained gesture.

## GitHub issues

### [#1 Set up a shared Unity scene and lead a hands-on walkthrough](https://github.com/CUXR/GestureForge/issues/1)

Create a desktop scene under `unity/` with a floor, camera, and cube. Add a short C# component that moves the cube side to side with a speed field exposed in the Inspector.

- [ ] Document the exact Unity Editor version, scene path, and Play Mode steps in `unity/README.md`. A second teammate can open a fresh checkout and see the cube moving without Console errors.
- [ ] Have each learner find the cube in the Hierarchy, change its speed in the Inspector outside Play Mode, run the scene, then save and reopen it to verify the edit.

### [#2 Connect the Neural Band to the laptop and expose live wrist samples](https://github.com/CUXR/GestureForge/issues/2)

Start with the existing [Mac sEMG dashboard](https://github.com/callbacked/neural-band-poc#run-it). Give the GUI one way to read timestamped channel samples and connection status from either the band or a synthetic source.

- [ ] On the team Mac, connect the band, observe new samples during rest and movement, then disconnect. The GUI can distinguish “receiving samples” from “disconnected.”
- [ ] Supply a short synthetic sample stream with the same fields so another teammate can develop the recorder without the band.

### [#3 Build the laptop collection GUI and record a labeled pilot](https://github.com/CUXR/GestureForge/issues/3)

Use one local window with a band connection control and signal preview at the top, a gesture name and saved-trial count in the middle, and **Record → Stop → Keep / Discard** controls below. Let the wearer enter their own gesture names and select rest or ordinary activity.

- [ ] A wearer can start a session, record two different labels, discard a take, and retry it. Only kept trials increment the count. A disconnect visibly interrupts the current take.
- [ ] Reopen a kept trial from `data/raw/` and verify its label, raw channel samples, start/end times, session/trial IDs, source mode, and wrist placement.
- [ ] With one wearer, collect 10 kept live trials for each of three gestures plus labeled periods of rest and ordinary activity. Report the saved counts by label and any gaps. Keep personal recordings local.

### [#4 Train and test a recognizer for the wearer’s gesture names](https://github.com/CUXR/GestureForge/issues/4)

Use the GUI recordings to train a first personal classifier with per-channel RMS features and logistic regression. Reserve whole trials for testing before dividing recordings into windows.

- [ ] One documented command trains from a saved session. On held-out trials, report expected versus predicted labels, including rest and ordinary activity.
- [ ] Replay a held-out gesture through the predictor and emit its gesture ID when accepted. Treat negative classes and low-confidence predictions as idle. Report any false activations on the held-out negatives.

### [#5 Map one recognized gesture to Freeze in Unity](https://github.com/CUXR/GestureForge/issues/5)

Let the wearer choose which recorded gesture freezes the moving cube. Send its gesture ID from Python over a local WebSocket and apply the mapping in Unity. Start with a synthetic sender while the recognizer is being developed.

- [ ] A synthetic event freezes the cube once. Reset restores motion so a teammate can repeat the demo.
- [ ] With the trained recognizer and live band connected, the wearer performs the mapped gesture and the cube freezes. Show the detected label in Unity and record what happens during a rest trial and an unmapped gesture.
