# Sound effects cut from the reference reels

96 files, all cut from the reels in `references/reels/` (the user has the rights to use them). `index.json` lists
each file's source reel, start/end time and how it was cut. In `audio.Mix` use any file as `'category/name'`;
the common aliases in `audio.ALIASES` (whoosh, pop, boom, riser, glitch, coin, vine_boom …) point here.

| Folder | From | Sounds | Use for |
|---|---|---|---|
| `meme/` | v19 "Sound effects 101" | vine_boom, bruh, roblox_oof, core, bonk, huh, ahhh, taco_bell_bell | comedic beats, punchlines, ironic moments |
| `ui/` | v19 | notification, glitch, mouse_click, digital_loading, keyboard_typing, glitchy_counter, toggle | app taps, toggles, loading, counters |
| `transition/` | v19 | woosh_1, woosh_2, deep_woosh, camera_shutter, film_burn, reverse_playback | cuts, slow transitions, photo/freeze moments |
| `cinematic/` | v19 | metallic_rise, remembering_woosh, boom, downer, hit, heartbeat | build-ups, reveals, sad/serious turns, tension |
| `action/` | v19 | brushing, deck_brushing, sponge, boiling_dishes, stir_ice_in_glass, stir_coffee_tea, pouring_water | foley under real-world footage |
| `cartoon/` | v19 | pop, running, punch, womp_womp, blinking, slide_whistle, boing | caption pops, fails (womp), playful motion |
| `gaming/` | v19 | coin_collect, power_up, level_up, health_low_beeps, pixelated_explosion, level_complete | success, progress, "done" moments, warnings |
| `viral/` | v15 "viral sounds" | faah (grab attention), riser (build suspense), whoosh (smoother transition), among_us_reveal (reveal something unexpected), core (make a statement important), vine_boom (make it comedic) | exactly the uses the creator states |
| `textanim/` | v10, v12 (paired with CapCut text animations) | keyboard_typing (Random Typewriter), rubber_squeak (Squeeze), pi_pi_beeps (Stretch In), glitch (Flicker), mechanical_noise (VHS Error), shutter_burst (Font Change), scroll_ticks (Relentless Typing), deep_woosh (Random Rise) | `Mix.anim()` uses these automatically |
| `motion/` | v20 AI SFX pack | vault (impact), whipcut, capture, fracture, datastream, pressure, ascent | logo slams, fast cuts, screenshots, "broken", data/UI, tension, long riser |
| `music_previews/` | v18 trending tracks | without_me_eminem, gone_gone_thank_you_tyler, blade_runner_2049_synthwave_goose, a_good_man_with_a_broken_heart_lovibe, echo_sax_feeling_blue | ~2.8 s previews for choosing a song (too short for a bed; use the full track if the user supplies it) |

Caveats: `viral/faah` overlaps the creator's voice ("use to grab attention"); `textanim/*` from v12 had the voice
removed with demucs and may carry a faint music bed; soundboard cuts end where the next button starts, so a few
long-tail sounds (boom, heartbeat) may be clipped slightly.
