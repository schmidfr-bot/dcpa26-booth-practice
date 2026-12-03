# DCPA26 Booth Practice

A comic-style 3D practice partner for the CPA.com booth at DCPA26. A coach brings eight attendees (four men, four women) up to the booth, one at a time. They are drawn with three.js and lip-sync to the ElevenLabs booth-practice agent. This demo has a limited set of characters: the men share one on-screen look and the women share another, but each attendee has their own voice, story and needs.

- `index.html`: the page (toon shading, ink outlines, blinks, audio-driven mouth, a quick fade between attendees)
- `dale.glb`: the on-screen look for the men, exported from Blender with mouth and blink shapes
- `female.glb`: the on-screen look for the women, exported the same way
- `vendor.js`: three.js and the ElevenLabs client, bundled so the page has no outside dependencies

Open the GitHub Pages link, press **Start practice** and allow the microphone.
