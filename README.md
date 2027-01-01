# The Hat Man: Quiet Night

![Warning: this mod may scare you to death. Procedural jump scare generator. The Hat Man is real. He will come for you. We warned you.](docs/img/warning.svg)

This mod is a procedural jump scare generator. The scares are not on a schedule. They depend on what you drink, where you look and how long you look away, so nobody can tell you when the next one is coming. That includes us.

**The Hat Man is real. He will come for you. We warned you.**

> [!CAUTION]
> **This part is not a joke.** In rare cases, a sudden scare can trigger a heart attack or a dangerous heart rhythm. This mod has sudden loud sounds, flashing images and camera shake. Do not play it if you have a heart condition or photosensitive epilepsy. Stop if you feel unwell, and get medical help if you have chest pain, faint or have a seizure.

**Required safety equipment.** Do not start this mod without all of the following. That is magick with a K.

- A crystal grid, fully charged, facing the door
- Salt, poured in one unbroken circle around your chair
- Backup salt
- A ritual knife (an athame: for pointing, never for cutting)
- Black tourmaline, one piece in each corner of the room
- Obsidian, one piece in each pocket
- A selenite wand
- A black mirror, covered
- A bell, to ring when he leaves
- A second bell, in case he takes the first one
- Frankincense, with a window open
- Rosemary, rue and mugwort, tied with red thread
- Three iron nails, older than you are
- Moon water, clearly labeled, so nobody drinks it
- A silver coin for the threshold
- A chalice
- A sigil you drew yourself
- A pendulum you trust
- A grimoire, open to the right page
- A familiar (cats preferred, dogs accepted)
- A spare hat, as a peace offering

**Missing anything? Do not download this mod. Have all of it? Consider not downloading it anyway.** None of this protects your heart or prevents a seizure. If the section above applies to you, the answer is no, with or without the crystals.

**Play at your own risk.** This mod is provided as is, with no warranty of any kind. To the fullest extent the law allows, its makers are not liable for anything that happens to you because you used it, including injury, death or a visit from the Hat Man.

A Fallout 4 mod about children's cough syrup.

## Notice of curse

![Official-looking notice from the fictional Bureau of Unscheduled Visitors, Office of Hats. Notice of curse. This mod is cursed. Do not play. Do not look away. Stamped: cursed.](docs/img/curse.svg)

1. **This mod is finished, because it is cursed.**
2. We played it once. It released the Hat Man into the crystal grid, and he will not come out.
3. We can't play it again, and we won't be working on it. You shouldn't play it either.
4. If you want to take over development, the code is yours under the [MIT license](LICENSE). So is he.

**Without the curse:** Version 0.1 is the only release, it has had almost no testing in the real game, and no updates are planned. Make a save first.

Signed,<br>████ ██████<br>Acting Director, Office of Hats<br>(The last Director looked away.)

*The Bureau of Unscheduled Visitors does not exist.*

---

![He is at the foot of the bed](docs/img/bedtime.jpg)

One teaspoon of Hush-a-Bye cures a cough. Drink five and the Hat Man comes to see why you are still up. He only hurries when you are not looking at him.

**[Download the latest release](https://github.com/rossgoodwin/hatman-fo4/releases/latest)** | [Mod page](https://rossgoodwin.com/hatman-fo4/) | [Report a problem](https://github.com/rossgoodwin/hatman-fo4/issues)

> **Status: version 0.1, the first and last build.** Every script has been run against a simulated Fallout 4, and every record, mesh and texture has been checked by a second program. It has had almost no testing in the real game. Make a save first. You can still file what you find, for whoever takes this over.

## What it adds

- **Hush-a-Bye**, a pre-war children's cough syrup, wherever chems turn up: loot, medkits, vendors, and the chemistry station (hubflower, antiseptic, glass; makes two).
- **The Hat Man**, a custom model in five postures. You do not want to see the fourth.
- **The Quiet Night Study, Sublevel B**, a pre-war children's ward with nine rooms, three terminals, a holotape and a file on the patient in bed nineteen, who is you.
- **The Brim**, raiders who came for the chems and stayed for Him. Hats on indoors.
- **A debt.** Find the last spoonful and he owes you a good night. After that, look behind whoever you are fighting.
- **Dunwich Borers:** he is at each of the four stations, and then he walks down with you.
- **The Museum of Witchcraft, Salem:** there was a deathclaw upstairs. He moved it. The museum's own quest still works.
- Custom sound, five loading screens, and an appointment holotape that doubles as the settings menu.

## Install

You need Fallout 4. Nothing else: no F4SE, no MCM, no DLC. It is made to work on both the current version and the older 1.10.163.

1. Download `HatMan.zip` from the [latest release](https://github.com/rossgoodwin/hatman-fo4/releases/latest).
2. Install it with Vortex or Mod Organizer 2 (drag the zip in, enable it). By hand: unzip into `Fallout 4/Data` and turn on `HatMan.esp`.
3. Load any save where you have left Vault 111 and stand outside in the Commonwealth. Within about ten seconds you have six bottles and a holotape with your number on it.

Load order does not matter. The mod edits no vanilla records. Chem lists are added to while the game runs, so it should not conflict with other mods.

**Uninstalling:** choose "Make Him Leave" on the holotape, save, then remove the mod. As with any scripted mod, a save from before you installed it is the clean way back. If you have been in the Museum of Witchcraft, the deathclaw stays gone in that save.

## Settings

Play *Appointment Reminder: No. 19* in your Pip-Boy to choose three, five or eight doses, to make him leave, or to keep your appointment and go straight to the ward.

In the console: `set HatMan_HauntHours to 6` shortens a visit, `set HatMan_HoursPerDose to 2` makes doses wear off faster, `set HatMan_AllyChance to 40` makes him repay you more often, and `coc HatMan_Ward` skips the queue.

## How it was made

There is no Creation Kit in this project. The whole mod is generated by the files here, on Linux:

| Step | Where |
| --- | --- |
| Posters, crayon drawings, labels and signs, all as SVG | `art/decals.py`, `art/svg/` |
| Sculpting, cloth and texture painting for the Hat Man | `art/sdf.py`, `parts.py`, `scene.py`, `tex.py`, `bake.py` |
| The ward: geometry, placement, collision, lights, navmesh | `art/kit.py`, `ward.py`, `wbake.py` |
| NIF, BGSM and DDS export | `art/exp4.py`, `bgsm.py`, `dds4.py`, `tools/mkfo4.cpp` |
| Sound, synthesized from noise and sine waves | `art/audio.py` |
| Plugin (`HatMan.esp`) and all the words in it | `tools/esp.py`, `tools/content.py` |
| Scripts | `scripts/` |
| A small Papyrus virtual machine and fifteen play-throughs | `tools/pexvm.py`, `world.py`, `test.py` |
| Checks against real plugins | `tools/check_records.py`, `check_links.py` |
| BA2 archives | `tools/archive/` |

`mod/` is the finished Data folder, unpacked. `./build.sh` rebuilds the scripts, plugin, tests and zip. See [docs/TESTING.md](docs/TESTING.md) for a fifteen-minute test route.

## Credits

Models, scripts, sound and writing by Ross Goodwin, with Claude. The idea came from Ross's brother Graham, who also appears as the Hat Man. Nobody has seen the two of them in the same room.

The game logic is inspired by [*LSD: Dream Emulator*](https://www.ebay.com/sch/i.html?_nkw=LSD+Dream+Emulator+PlayStation) for the original PlayStation. That game is, fundamentally, about someone following you around. So is this mod.

Built with [nifly](https://github.com/ousnius/nifly), [PyNifly](https://github.com/BadDogSkyrim/PyNifly), [Caprica](https://github.com/Orvid/Caprica) (from [nikitalita's port](https://github.com/nikitalita/Caprica)), [Champollion](https://github.com/Orvid/Champollion), [ba2](https://github.com/Ryan-rsm-McKenzie/bsa-rs), [Blender](https://www.blender.org), the [xEdit](https://github.com/TES5Edit/TES5Edit) record definitions and [Mutagen FormKeys](https://github.com/Mutagen-Modding/Mutagen.Bethesda.FormKeys).

The hum is "Hush, Little Baby", which is traditional. Fallout 4 belongs to Bethesda Softworks. This is an unofficial fan project, and all models, textures, sounds and text here are original. Hush-a-Bye is fictional; if you are taking real medicine, one dose means one dose.

## License

[MIT](LICENSE), copyright 2026 Ross Goodwin. It does not cover the song "The Hatman Cometh" and the web fonts on the mod page, which keep their own terms; `tools/caprica-linux.patch`, which modifies Caprica and follows its license; and the compiler flags file and script declarations in `tools/papyrus-headers/`, to the extent they belong to Bethesda. Fallout 4 itself belongs to Bethesda.
