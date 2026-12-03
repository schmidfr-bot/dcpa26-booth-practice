# DCPA26 Booth Practice

A comic-style 3D practice partner for the CPA.com booth at DCPA26. A coach brings eight fictional attendees (four men, four women) up to the booth, one at a time, each with their own look, voice, story and needs. They are drawn with three.js and lip-sync to the ElevenLabs booth-practice agent. This is a demo with a small cast.

- `index.html`: the page (toon shading, ink outlines, blinks, audio-driven mouth, a quick fade between attendees)
- `chars/*.glb`: one model per attendee (Paul, Dale, Marcus, Kyle, Linda, Nina, Rachel, Jess), exported from Blender with mouth and blink shapes; Dale loads first and the rest load in the background
- `vendor.js`: three.js and the ElevenLabs client, bundled so the page has no outside dependencies

Open the GitHub Pages link, press **Start practice** and allow the microphone.
