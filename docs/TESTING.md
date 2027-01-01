# Test route (fifteen minutes)

> [!CAUTION]
> This mod may scare you to death. In rare cases, a sudden scare can trigger a heart attack or a dangerous heart rhythm. This mod has sudden loud sounds, flashing images and camera shake. Do not play it if you have a heart condition or photosensitive epilepsy. Stop if you feel unwell, and get medical help if you have chest pain, faint or have a seizure. Read the [full warning](../README.md) first. Bring salt.

Make a save first. Any character who has left Vault 111 will do. Open the console with `~`.

1. **Load in, outdoors.** After about ten seconds: "Someone has left cough syrup in your pocket." Check Aid (6 Hush-a-Bye) and Misc (the holotape). Do the bottle and holotape look right in the Pip-Boy?
2. **Drink one at a time**, closing the Pip-Boy between bottles. The message changes each time. On the fourth, someone tall stands ahead of you and is gone.
3. **Fifth.** Fade to black, then he is in front of you with a message box. Pick any answer. You get your controls back.
4. **Watch him,** then **turn your back** for a few seconds. He should be closer each time, and the footstep should come from him.
5. **Let him catch you.** The first time, you wake up in the ward, in bed nineteen. Shortcut: play the holotape and choose "Keep My Appointment", or `coc HatMan_Ward`.
6. **The ward:** read the terminals, meet the Brim, take the holotape from the collection plate, take the last spoonful on the stage. Leave by the front door: you should be back where you were.
7. **Sanctuary:** walk up to the map marker. A clinic door should be standing by itself nearby.
8. **A fight,** after the spoonful. `set HatMan_AllyChance to 100` makes him punctual. Wait up to thirty seconds between visits.
9. **Dunwich Borers:** `coc DunwichBorers01`. Walk past each station terminal.
10. **Museum of Witchcraft:** `coc MuseumOfWitchcraft01`. Go upstairs.
11. **Sleep** in any bed while he is about. He is there when you wake, then leaves.

## What to look for

| Thing | Why it matters |
| --- | --- |
| The ward is too dark, too bright or too pink | lights and image space are guesses until seen in the engine |
| You fall through or get stuck on anything in the ward | collision was generated without the Creation Kit |
| The Brim stand still, or walk into walls | the navmesh was too |
| A Brim raider is missing a face, a hat or clothes | they borrow bodies from vanilla raiders and wear their own outfits |
| He floats or sinks more than a few inches | he is placed on the nearest navmesh |
| *His Hat* sits wrong when you wear it | fitted by measurement, not by eye |
| A deathclaw is still in the museum | the script finds it by keyword, then by record |
| Purple or missing textures | the texture archive did not load; try `HatMan-loose.zip` |

If something fails, Papyrus logging helps: in `Documents/My Games/Fallout4/Fallout4Custom.ini` add

```ini
[Papyrus]
bEnableLogging=1
bEnableTrace=1
```

then attach `Documents/My Games/Fallout4/Logs/Script/Papyrus.0.log` to an issue.
