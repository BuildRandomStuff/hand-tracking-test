# Hand Skeleton

A small WebXR hand tracking game for Meta Quest.

**Play: https://buildrandomstuff.github.io/event_horizon/**

- **Passthrough:** finds your hands and draws a thin skeleton over them.
- **White world:** hides your room and your real hands, so only the skeleton shows. Blocks, a ball, a cone and rings to grab, stack and throw.
- **Whole body:** arms, ribs, spine and legs follow you, using the headset's body tracking when the browser shares it. Your skull shows in the mirror.
- **Body tracking switch:** if your hands act up, turn body tracking off on the page before pressing Enter VR. The body is then estimated from your head and hands.
- **Mirror:** on in the white world, off in passthrough. The blue button toggles it.
- **Switch worlds:** hold two thumbs up, or press the green button on your right.

On the Quest, turn on hand tracking, open the link in the Quest Browser, press **Enter VR** and put the controllers down. On a phone or computer the page runs as a preview.

The whole game is `index.html`. Colors, line thickness and dot size are in the `LOOK` block near the top of the script. Every push to `main` updates the live page.

The game that used to live here, Event Horizon: The Last Observatory, is on the [`event-horizon-game`](https://github.com/BuildRandomStuff/event_horizon/tree/event-horizon-game) branch.
