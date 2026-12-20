# Tile catalogue

Catalogue of all tiles that exist in the game. Read it before adding or changing a tile, and when a new requirement touches tiles (what exists already, what can be reused?).

It is kept in sync with the code by `tests/test_tiles_doc.py`: every concrete `Tile` class, every `TileType`, every layout character and every required image must appear here in backticks. When you add or rename one of them, update this file in the same change.

## Tiles

Column "Layout" is the character in text level layouts (`LAYOUT_CHARS` in `world.py`). "Passable" is the result of `is_passable()`; interaction with an impassable tile (door, skeleton) happens via `interact()` when the hero walks against it.

| Class | `TileType` | Layout | Image | Passable | Description |
|-------|-----------|--------|-------|----------|-------------|
| `Floor` | `FLOOR` | `.` | `floor` | yes | Empty ground. The hero start field `@` is a floor tile as well. |
| `Wall` | `WALL` | `#` | `wall` | no | Blocks hero, monsters and firewalls. Level frames are surrounded by walls. |
| `Door` | `DOOR` | `D` | `closed_door`, `open_door` | only when open | Door of a chamber; a door without chamber leads back to the level map. Walking against a closed door opens it (hero stays), against an open door enters or leaves the chamber. A locked door (status `LOCKED`) opens only with a key of its colour, which is used up; the door is drawn tinted in the lock colour. Locked doors in layouts: digits `0`-`9` (palette colour 0-9). |
| `StairUp` | `STAIR_UP` | `<` | `stairs_up` | yes | Changes to the previous level. |
| `StairDown` | `STAIR_DOWN` | `>` | `stairs_down` | yes | Changes to the next level. |
| `Trap` | `TRAP` | `^` | `trap` | yes | Deals damage (default 1) to the hero who steps on it; status becomes `TRIGGERED`, the tile stays. |
| `Coin` | `COIN` | `$` | `coin` | yes | Collectible; adds its value (default 1) to the hero's coins, then disappears. |
| `Potion` | `POTION` | `P` | `potion` | yes | Energy potion: gives the hero 3 more firewalls (no healing, see `HealingPotion`), then disappears. |
| `HealingPotion` | `HEALING_POTION` | `H` | `heart` | yes | Healing potion, drawn as a heart tinted by its power: 1 HP white, 2 HP yellow, 3 HP dark blue. Heals the hero (never above maximum health), then disappears. Not placed by the random level generator: a defeated monster drops one on its field with a chance of 0.3, healing = the monster's damage (clamped to 1-3). Layout `H` = 1 HP. |
| `Key` | `KEY` | `a`-`p` | `key` | yes | Collectible key of one of 16 palette colours (layout letter `a`-`p` = colour 0-15); the image is tinted per colour. Goes into the hero's inventory and opens the locked door of the same colour. |
| `Skeleton` | `SKELETON` | `S` | `skeleton` | no | Enemy with 2 health. After every turn of the hero it attacks when adjacent (also diagonally), walks towards the hero at distance 2-3 and otherwise moves randomly. Walking against it is a melee fight (both deal damage); a firewall also hits it. When defeated it drops a `HealingPotion` with a chance of 0.3. |
| `Hero` | `HERO` | `@` | `player` | no | The player's wizard (5 health). Carries coins, keys (per colour) and firewalls (10 at start), moves with `w` `a` `s` `d`, throws firewalls in 8 directions. Created by the game, not by a layout tile. |

## Visuals without a tile class

| Name | Image | Description |
|------|-------|-------------|
| `FirewallFlight` | `fireball` | Projectile thrown by the hero (range 3 tiles over passable fields). Not a tile: it exists only as a drawn animation along a path. |

## Images that are not used yet

All images are 32x32 pixel art from Dungeon Crawl Stone Soup (CC0, see `ART_LICENSE.txt` in the tile folder), in `src/dungeon_explorer/tiles/` (583 files). They were checked visually; the descriptions below say what is really drawn, because several file names are misleading (`arena` is a helmet, `stonesoup` a cauldron, `slot` an empty dark square). Images cannot be read by the agent (see `CLAUDE.md`), so choose from this list and let the user confirm the look.

Notes for choosing: transparent background unless stated; `key.png` shows a gold key on a brick background, which is why the tint only recolours strongly saturated pixels; `explosion_pixelfied` and `exp2_0` are sprite sheets with several frames in one image, not single tiles.

### Folder root (50 files, the 14 required ones are listed in the tile tables above)

| Image | Shows | Possible use |
|-------|-------|--------------|
| `teleporter` | Stone alcove with a glowing yellow star | Teleporter tile |
| `bat`, `rat`, `slime`, `snake`, `spider`, `dragon` | Brown bat; brown rat; green slime pool (full tile, not transparent); green snake; blue spider with a purple body; green winged dragon | More monsters |
| `giant`, `piggy`, `undead`, `eye` | Brown brute (ogre-like); pink pig; red-robed skull figure; red floating eyeball | Further monsters, boss, harmless animal |
| `deep_elf_knight_new`, `elf_archer` | Armoured white-haired elf; green archer elf | NPC companion, other heroes |
| `chest` | Closed gold-trimmed treasure chest | Chest tile, reward container |
| `heart` (used) | Red pixel heart | HUD health icon, healing item |
| `potion` (used), `book`, `memorise` | Blue potion; dark red book; red book with a red cross | Items, spells |
| `armor`, `shield`, `zot_defence`, `arena` | Chain-mail shirt; round gold shield with blue gem; teal shield with a golden lion; plumed helmet | Equipment, inventory |
| `short_sword`, `long_sword`, `bow`, `ring`, `scroll`, `hat` | Dagger-like sword; long sword; wooden bow; gold ring; rolled parchment; purple wizard hat | Equipment, inventory |
| `fountain` | Stone fountain with turquoise water | Healing fountain, decoration |
| `statue` | Winged gargoyle statue on a plinth | Obstacle, decoration |
| `stonesoup` | Bubbling cauldron over a fire | Decoration, title screen (project logo) |
| `water` | Dark blue water, full tile | Water or river terrain |
| `cracked_floor`, `cracked_wall` | Cracked dark floor; cracked light brick wall | Secret door, breakable wall |
| `prompt_yes`, `prompt_no` | Green check mark; red cross | Dialogs, title screen |
| `slot` | Empty dark square | Inventory slot, HUD |
| `explosion_pixelfied` | Sprite sheet of explosion frames | Firewall explosion animation |

### `item/` (73 files, equipment and loot; names are descriptive)

- Weapons: `axe`, `executioner_axe_4`, `katana`, `long_sword_1_new`, `elven_short_sword`, `orcish_long_sword`, `orcish_glaive`, `quarterstaff_old`, `spear`, `scythe_1_old`, `war_hammer`, `crossbow_1`, `longbow_1`, `shortbow_1`.
- Armour: `chain_mail_1`, `elven_ringmail`, `scale_mail_2_new` / `scale_mail_2_old`, `robe_1_new`, `robe_art_1`, `robe_ego_2`, `cloak_1_leather`, `boots_2_jackboots`, `gauntlet_1`, helmets `helmet_3_old`, `helmet_4`, `helmet_art_3`, `helmet_ego_2`, shields `buckler_1_new`, `large_shield_3_old`, `shield_1_elven`, `shield_3_round`, `shield_donald`.
- Potions (different colours of the same flask): `brilliant_blue_new`, `brown_old`, `bubbly` (green), `golden`, `orange_new`.
- Books: `book_dog_eared`, `book_indigo`, `book_orange`, `copper`, `glittering`, `leather_old`, `tan_new`. Scrolls: `scroll-blue`, `scroll-cyan`, `scroll_new`.
- Magic: staffs `staff_5`, `staff_mummy`; rods `rod_0_old`, `rod_1_new`, `rod_8_new`, `rod_9_new`; wand `wand_brass`; special weapons `spwpn_*` (rainbow mace, torment sceptre, singing sword, dispater staff); `urand_firestarter`, `urand_mage` (blue gem ring), `cornuthaum` (blue wizard hat), `misc_phantom_mirror`.
- Jewellery: amulets `eye_cyan`, `eye_green`, `eye_magenta`, `face_1_gold` (gold medallion), orbs on chains `stone_2_blue` / `stone_2_green` / `stone_2_red`; `gem_brass_old`, `gem_glass_new` are staffs, not gems.
- `key` here is another key image (gold key).

### `dungeon/` (239 files, environment)

| Group | Content |
|-------|---------|
| Folder root (12) | `chest`, `chest_2_closed`, `chest_2_open` (chests, open variant shows the lid), `large_box` (wooden crate, fits a pushable box), `boulder` (round brown rock, fits a pushable obstacle), `blood_fountain` (fountain with red liquid), `enter_shop` (shop entrance with sign), `open_sea`, `shallow_water`, `shallow_water_murky`, `shoals_deep_water_1_old`, `shoals_shallow_water_1_old` (water tiles in blue, dark teal, green, light blue, turquoise) |
| `traps/` (9) | `trap_axe`, `trap_blade`, `trap_dart`, `trap_mechanical`, `trap_net`, `trap_spear` (floor plates with the named weapon), `trap_magical` (red pentagram), `trap_teleport` (green swirl), `zot` (cyan skull rune) |
| `doors/` (16) | `closed_door`, `open_door`, `runed_door` (blue runes), `detected_secret_door`, `gate_closed_left/middle/right`, `gate_runed_left/middle/right` (wide gate in three parts), `vgate_closed_*`, `vgate_open_*` (vertical gate parts) |
| `statues/` (21) | Grey statues on a plinth: angel, archer, cat, centaur, dragon, dwarf, elephant, hydra, imp, mermaid, naga, princess, snail, sword, tengu, twins, wraith and more (`statue_*`); `crumbled_column_1` (broken pillar), `granite_statue` (stone head), `orcish_idol_new` / `orcish_idol_old` (gold or white idol) |
| `vaults/` (8) | `golden_statue_1`, `golden_statue_2` (gold figures), `grate` (metal grid), `sarcophagus_sealed`, `sarcophagus_pedestal_left/right` (gold coffin parts), `statue_elephant_jade`, `machine_tukima` (apparatus) |
| `floor/` (10) | Floor textures: `ice_0_new`, `ice_0_old`, `lava_old` (orange lava, hazard), `limestone_0`, `marble_floor_1`, `pedestal_full`, `sand_1`, `snake_0` (gold woven pattern), `volcanic_floor_0`, `white_marble_0` |
| `wall/` (38) | Wall textures: `brick_brown_0`, `stone_brick_1`, `marble_wall_1`, `sandstone_wall_0`, `silver_wall`, `mirrored_wall_new`, `lab-metal_*`, `lab-stone_*`, many `crystal_wall_<colour>` |
| `altars/` (17) | Altars of various gods (`altar_*`, `zin`, `ru`, ...), `misc_altar`, `altar_base` |
| `gateways/` (about 100) | Stairs and portals in many styles: `stone_stairs_down` / `stone_stairs_up`, `rock_stairs_*`, `sealed_stairs_*`, `escape_hatch_down` / `escape_hatch_up`, `stone_arch`, `portal`, `starry_portal`, `enter_*` / `exit_*` / `return_*` (branch entrances such as crypt, tomb, lair), `*_gone` (vanished portal) |

### Other folders

- `monster/` (175 files): names are the monster names (`adder`, `alligator_baby`, `ancient_lich_new`, `angel`, `centaur`, `cyclops_new`, `death_knight`, ...). List them with `ls src/dungeon_explorer/tiles/monster`; these were not looked at one by one. The roadmap's "more monsters" use the root images above first.
- `heroes/` (8): `edmund_new` (red-bearded fighter), `erica_new` (woman in purple dress), `francis` (old wizard in yellow with staff), `jessica_new` (woman in grey), `joseph_old` (cyan armoured knight), `josephine_old` (white-haired old woman), `psyche_new` (blonde woman in pink), `wiglaf_new` (dwarf with feathered hat). Alternatives to `player`.
- `color_squares/` (12): framed coloured squares for the magic schools (`air`, `conjuration`, `divination`, `earth`, `enchantment`, `fire`, `ice`, `necromancy`, `poison`, `summoning`, `translocation`, `transmutation`); can serve as HUD icons or spell slots.
- `animation/` (26): effect frames in groups of four or two: `fire_vortex_1-4`, `fulminant_prism_1-4`, `maelstrom_1-4`, `spatial_vortex_1-4`, `twister_1-4`, `orb_of_destruction_1-2`, plus single `orb_of_fire_new`, `orb_of_fire_old`, `orb_of_electricity` (explosion-like orbs) and the sprite sheet `exp2_0`. Frames of one effect are played in order for an animation.
