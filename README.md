# Hand Skeleton

A small WebXR hand tracking game for Meta Quest.

**Play: https://buildrandomstuff.github.io/hand-tracking-test/**

- **Passthrough:** finds your hands and draws a thin skeleton over them.
- **White world:** hides your room and your real hands, so only the skeleton shows. Blocks, a ball, a cone and rings to grab, stack and throw.
- **Whole body:** arms, ribs, spine and legs follow you, using the headset's body tracking when the browser shares it. Your skull shows in the mirror.
- **Body tracking switch:** if your hands act up, turn body tracking off on the page before pressing Enter VR. The body is then estimated from your head and hands.
- **Mirror:** on in the white world, off in passthrough. The blue button toggles it.
- **Switch worlds:** hold two thumbs up, or press the green button on your right.

## Gestures on your computer

1. On the Quest, open the game page and note the 6-letter computer code.
2. On the computer, open https://buildrandomstuff.github.io/hand-tracking-test/computer.html and type the code.
3. Enter VR and hold a gesture for half a second. The computer page types it and says it out loud.

To type into Notepad, TextEdit, Notes or any other program, download `type_gestures.py` from the computer page and run it (Python 3.8+, nothing else to install). On a Mac, allow Terminal under Privacy & Security, Accessibility. It types into whichever window is in front.

Gestures: thumbs up, thumbs down, peace sign, pointing, fist, open hand, OK sign, rock on, call me. Detection is in `gesture()` in `index.html`; the names are in `link.js`.

Only gesture names are sent, through two free public MQTT relays (broker.emqx.io and broker.hivemq.com; either one is enough). An ESP32 can listen to the same messages on `hand-skeleton/v1/CODE/gesture`.

## Playing

On the Quest, turn on hand tracking, open the link in the Quest Browser, press **Enter VR** and put the controllers down. On a phone or computer the page runs as a preview.

The game is `index.html`. Colors, line thickness and dot size are in the `LOOK` block near the top of the script. Every push to `main` updates the live page.

The game that used to live here, Event Horizon: The Last Observatory, is on the [`event-horizon-game`](https://github.com/BuildRandomStuff/hand-tracking-test/tree/event-horizon-game) branch.
