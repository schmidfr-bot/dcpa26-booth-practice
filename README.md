# DCPA26 Booth Practice

A comic-style 3D practice partner for the CPA.com booth at DCPA26. A coach brings eight fictional attendees (four men, four women) up to the booth, one at a time, each with their own look, voice, story and needs. They are drawn with three.js and lip-sync to the ElevenLabs booth-practice agent. This is a demo with a small cast.

- `index.html`: the page (toon shading, ink outlines, blinks, audio-driven mouth, a quick fade between attendees)
- `chars/*.glb`: one model per attendee (Paul, Dale, Marcus, Kyle, Linda, Nina, Rachel, Jess), exported from Blender with mouth and blink shapes; Dale loads first and the rest load in the background
- `vendor.js`: three.js and the ElevenLabs client, bundled so the page has no outside dependencies
- `meshopt_decoder.mjs`: decoder for the compressed models (meshoptimizer 1.3, MIT)

## Updating a character model

Export the `.glb` from Blender as before, then compress it so it loads about 4x faster:

```
npx @gltf-transform/cli meshopt chars/NAME.glb chars/NAME.glb --level medium
```

Keep every part at identity transform in Blender (apply transforms before export); the page reads the `outline` custom property on each part as before.

Open the GitHub Pages link, press **Start practice** and allow the microphone.

## Snow (test)

`chars/snow.glb` is built from the Blender Studio "Snow" rig with `tools/bake_snow.py`, which bakes his face-rig poses into shape keys and exports a web bust. Open the page with `?look=smooth` or `?look=ink` to compare styles. `tools/variant.py` scripts variants (reshape, recolour, swap parts).

Credit: Snow Rig (CC) Blender Foundation | studio.blender.org, licensed [CC-BY 4.0](https://creativecommons.org/licenses/by/4.0/).
