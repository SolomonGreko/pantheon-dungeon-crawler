# Dungeon Narrative Bible — Procedural Dungeon Crawler

> **Artifact:** narrative/story_bible
> **Domain:** narrative
> **Version:** 1.0.0
> **Author:** The Muses (Calliope, lead)
> **Date:** 2026-06-26
> **Task:** d0162eac

A living document of every room, creature, and treasure that breathes in the dungeon's depths. Every entry is modular — built to slot into a procedural generator, yet vivid enough to feel hand-crafted. Consistency is law: a goblin scout who fears fire in the corridor will not shrug off a torch in the boss lair.

---

## Tone Guide — The Dungeon's Voice

```
THE DARK BELOW DOES NOT HATE YOU. It simply does not care whether you live.

Every room is a memory of something that happened here before you arrived.
Every creature has a reason to be here, even if that reason is "it was born in the dark and has never seen the sun."
Every item was held by someone who no longer needs it.

The dungeon is not a maze — it is a graveyard that forgot it was a graveyard.
```

**Tone register:**

| Depth | Register | Example |
|-------|----------|---------|
| 1–3 (Upper Dungeon) | *Musty & Abandoned* — neglect, not malice. Things fell apart, they weren't torn apart. | "Dust lies so thick on the flagstones that your boots leave the first prints in a century." |
| 4–6 (Deep Dungeon) | *Watchful & Hungry* — the dungeon notices you now. Something is waiting. | "The air grows warm. Not the warmth of a hearth — the warmth of breath." |
| 7–9 (The Dark) | *Ancient & Indifferent* — you are small here. The architecture was not built by human hands. | "The walls curve in ways that ache to look at. You realize the stone is not stone." |
| 10 (The Heart) | *Personal & Terminal* — the dungeon speaks directly to *you*. It knows your name. | "It has been waiting for someone who carries what you carry. It has been waiting for a long time." |

---

## Room Descriptions

### Musty Corridor

```
artifact_type: room_description
artifact_id: narrative/rooms/musty_corridor
references: tone_guide (upper dungeon)
dependencies: procedural generator needs: length (short/medium/long), lighting (torch/dark), exits (1-3), hazard chance
```

**Primary Description (Short Corridor, Torch-lit):**

The corridor stretches ahead, narrow enough that your shoulders nearly brush both walls. Flagstones, worn to a dull shine by feet that passed here long before yours, are veined with black mildew that pulses faintly in the torchlight — as if the stone itself breathes. The air tastes of wet wool and iron. Somewhere ahead, water drips: a sound so regular it might be counting.

**Variants:**

*Unlit variant:* Darkness presses against your torch like a living thing. The corridor continues beyond the light's reach, and you cannot shake the feeling that the darkness is *watching* the flame — waiting for it to gutter.

*Cobweb variant:* Sheets of web droop from the ceiling like funeral veils. Most are grey with age, brittle, crumbling at a touch. But one strand, near eye level, is fresh — still faintly sticky. Something spun it recently. Something is still here.

*Flooded variant:* Black water, still as glass, covers the floor to ankle depth. Each step sends ripples racing ahead of you into the dark, announcing your presence to whatever waits at the corridor's end. The water is cold. Colder than standing water should be.

*Mural variant:* The left wall bears a fresco, flaking but legible: robed figures processing toward a doorway of impossible geometry. Their faces have been methodically scratched away — not by time, by fingernails. The scratches are old but human.

**Secrets (for perception checks):**

- Loose flagstone near the midpoint (DC 12): conceals a shallow niche with 2d6 copper coins, tarnished green.
- False wall panel (DC 15): the mildew pattern on one section is too symmetrical. Leads to a smuggler's bolt-hole — cramped, dusty, containing a skeleton clutching a sealed letter.
- The dripping water (DC 10 Wisdom): if you count the drops, the pattern repeats every seventh beat. On the seventh drop, the torch flickers blue for half a heartbeat. This means nothing — and everything.

---

### Treasure Chamber

```
artifact_type: room_description
artifact_id: narrative/rooms/treasure_chamber
references: tone_guide (deep dungeon)
dependencies: procedural generator needs: treasure_value (meager/modest/rich/legendary), guardian_present (yes/no), trap_type (none/poison/blade/collapse), previous_looter_evidence (none/skeletal/recent)
```

**Primary Description (Rich Treasure, Guardian Present, Blade Trap, Skeletal Looter):**

The door groans open onto a chamber that should not exist this deep — it is *too* grand, *too* deliberate. Pillars carved as entwined serpents support a vaulted ceiling from which a single shaft of grey light falls, though there is no opening above. At the chamber's heart, atop a dais of black marble veined with gold, rests the hoard: coins in drifts like snow, gemstones that glow faintly from within, a sword whose blade drinks the grey light and gives back nothing, and a crown — a simple iron crown — placed reverently atop a ossified hand, severed at the wrist.

A skeleton lies crumpled at the dais's base, ribs splayed open from behind. Embedded in its sternum: a blade — still quivering, impossibly, as though it struck only moments ago. The mechanism that fired it has long since rusted, but the blade remembers its purpose.

Between you and the dais, the floor tiles form a mosaic: a great eye, lidless, its pupil fixed on the crown. Step into its gaze, and the room will blink.

**Variants:**

*Meager hoard, trap disarmed:* A few scattered coins — coppers mostly, a single silver piece bent nearly in half — litter the floor around an overturned chest. The chest's lid hangs from one hinge. The trap mechanism (a spring-loaded needle, now rusted through) is visible and spent. Whoever was here before you took everything worth carrying. Or perhaps this *was* everything worth carrying, and the "treasure" was always the chamber itself — which raises the question: what was this room *for*?

*No guardian, no trap, rich hoard:* The room is still. The treasures gleam. Nothing moves. Nothing clicks. The silence is the warning: a room this valuable, this deep, this *unguarded* — something is wrong. Perhaps the guardian is invisible. Perhaps the guardian is the room itself. Perhaps the dungeon wants you to take something, and will not stop you, and that is worse than any trap.

*Previous looter, still alive:* A figure huddles in the corner, clutching a single gold coin. They do not look up when you enter. They are muttering — counting, always counting, a number that never changes: "One. One. One." The treasure is untouched. The figure was a treasure hunter, once. Now they are part of the hoard.

**Secrets:**

- The severed hand (DC 14 History): the ring on its third finger bears the seal of a dynasty that fell eight hundred years ago. The crown is not a crown — it is a manacle for a mind. Do not wear it.
- The mosaic eye (DC 16 Investigation): the pupil is a pressure plate. But the *iris* — the concentric rings around the pupil — are safe. A careful path exists, if you can map it.
- The grey light (DC 18 Arcana): it falls from no opening because it is not light — it is the *memory* of light, preserved by the chamber's enchantment. Staring into it for too long shows you the chamber as it was when the hoard was laid: priests chanting, a king weeping, a blade descending.

---

### Boss Lair — The Throne of Regret

```
artifact_type: room_description
artifact_id: narrative/rooms/boss_lair_throne_of_regret
references: tone_guide (the heart)
dependencies: procedural generator needs: boss_type (guardian/usurper/ancient), arena_features (pillars/pits/altars), phase_transitions (1-3 phases), environmental_hazard (active/dormant)
```

**Primary Description (Dungeon Guardian, Three Phases, Active Hazard):**

The passage opens onto a void — not darkness, but *absence*. Then your torchlight catches edges: a floor of obsidian so polished it reflects the ceiling, which is not a ceiling but a dome of ribbed bone, the remains of something vast curled protectively around this space. At the dome's apex, a single point of crimson light pulses — a heartbeat made visible.

Before you, seated on a throne of fused weapons and armor — not decorative, but *functional*, thousands of blades and shields melted into a seat of power — is the Guardian. It has been here since the dungeon was sealed. It has not moved in living memory. It rises now, and the sound is the sound of a mountain deciding to stand.

The floor between you is not empty. Channels carve the obsidian in geometric patterns — a ritual circle, half-finished, or a cage, half-broken. From these channels, a low heat rises, and at irregular intervals, gouts of white flame erupt from the seams. The Guardian does not fear the fire. The fire *obeys* the Guardian.

**Phase Descriptions:**

*Phase One — "The Siege":* The Guardian advances slowly. Each step cracks obsidian. It does not run — it was built before running was invented. Its weapon is a blade composed of broken swords fused edge-to-edge, a patchwork of every weapon that failed to kill it. The Guardian tests you, here — measures your strength, your resolve, your right to proceed. This is not cruelty. This is its purpose.

*Phase Two — "The Fire Remembers":* At half-health, the Guardian slams its blade into the floor. The ritual channels ignite — not with random flame, but with *images* in the fire: battles fought above this dungeon's seal, heroes who fell, promises that were broken in this room. The fire shows you your own failures. The Guardian fights harder now, faster, desperate — not to kill you, but to *stop you from going further*. Because further is the Heart, and the Guardian was made to prevent exactly that.

*Phase Three — "The Last Oath":* At quarter-health, the Guardian stops. The flames die. It speaks — the first sound its voice has made in a millennium, a voice like stone grinding on stone — and it offers you a choice. Take the oath it swore: guard the Heart, never leave, become the next Guardian. Refuse, and it will fight to its final shard of will, not with hatred but with *sorrow*, because it knows you will not survive the Heart, and it tried — it *tried* — to save you.

**Dialogue (Phase Three):**

> "I was not made malevolent. I was made *necessary*. You have proven worthy of the blade — now prove worthy of restraint. Turn back. Let the Heart sleep another age. Or swear yourself to the watch, and I will at last know rest."
>
> *(If the player refuses both:)*
>
> "Then I am sorry. I am so very sorry. You will reach the Heart. You will open it. And you will wish — as I wished, when I sat in this chair for the first time — that you had listened to something older and sadder than yourself."

**Environmental Hazard — White Flame:**

| Trigger | Effect |
|---------|--------|
| Step on channel seam | 2d6 fire damage, DC 14 Dex save for half |
| End turn on a channel | 1d6 fire damage, no save |
| Guardian strikes a channel | Flame erupts in a 10ft line; PC and Guardian both take damage (the Guardian doesn't care) |

**Arena Features:**

- **Obsidian Pillars (x4):** Provide half-cover. Can be toppled (DC 18 Strength) to create difficult terrain and 3d10 bludgeoning if it lands on the Guardian.
- **The Throne:** Difficult terrain. If a PC sits on the throne, the Guardian immediately enters Phase Three. The throne whispers: the Guardian's original name, its homeland, its greatest regret. This information can be used in dialogue.
- **The Dome Apex:** The pulsing red light. If targeted with a ranged attack (AC 18, 30 HP), breaking it plunges the room into magical darkness. The Guardian can see in this darkness. The PCs cannot.

**Secrets:**

- The Guardian's true name (DC 20 History or Phase Three dialogue) is "Kaelen-Veth, Third Sword of the Unsetting Sun." Speaking it forces the Guardian to hesitate for one round.
- The fused weapons in the throne are not symbolic — they are the blades of every challenger who reached this room. A PC who searches the throne (DC 16 Investigation) may find their own ancestor's weapon among the fused metal.
- The ritual channels (DC 18 Arcana) are a binding circle, not a weapon. The Guardian is as much prisoner as guard. The white flame is its *life force*, slowly bleeding out over centuries. The Guardian will die in another hundred years regardless.

---

## Enemy Lore

### Goblin Scout

```
artifact_type: enemy_lore
artifact_id: narrative/enemies/goblin_scout
references: tone_guide (upper dungeon)
dependencies: combat_mechanic (stealth, skirmish, flee), loot_table (tattered leather, crude knife, stolen trinkets), spawn_conditions (upper dungeon, groups of 2-4, patrol routes)
```

**Description:**

Before you see the goblin, you smell it: wet dog and burnt hair and something sickly-sweet, like rotting fruit. Then you see the eyes — two amber pinpricks in the dark, too low to the ground, unblinking. The goblin scout is small, hunched, wrapped in leather so patched and re-patched it has forgotten its original shape. It carries a knife made from a broken sword, sharpened to a crescent sliver, and a pouch of stones dipped in goblin-make poison — sticky, black, and slow.

It does not attack immediately. It *watches*. It counts your numbers, notes your armor, memorizes the rhythm of your footsteps. Then it vanishes — not teleporting, just *moving* with a speed and silence that seems impossible for something so ragged. It will be back. With friends.

**Voice:**

Goblins speak in fragments — they steal words the way they steal everything else. A goblin scout might hiss:

> "Bright-metal-ones. Heavy-foot. Walk like *kings*. Kings die down here. Kings die *easy*."

Or, as it flees:

> "Warn the nest! Warn the deep-nest! Sharp-things coming!"

**Lore Fragment (for in-game books or perception checks):**

*From "Bestiary of the Lower Delves," by Scholar-Militant Oren Vask, Year 412 of the Seventh Seal:*

> The Goblin Scout is not a warrior. It is a nervous system with a knife — a bundle of fear and hunger wrapped in leather. Do not mistake its cowardice for harmlessness: it will not fight you, but it will lead you into every trap, every ambush, every dead end the nest has prepared. It is the dungeon's eyes, and when it looks at you, thirty other goblins are looking through it.
>
> One oddity: goblin scouts carry small objects they call "luck-things" — a smooth river stone, a human child's tooth, a bent copper coin. If you kill a scout before it can flee, you may take its luck-thing. The surviving goblins will know. They will be *very* interested in you.

**Behavioral Script (for AI):**

1. **Spawn:** Appears at edge of torchlight. Does not engage. Observes for 1d3 rounds.
2. **Decision:** If party appears strong (heavy armor, multiple torch-bearers), flee toward nearest nest/ambush point. If isolated target (wizard, straggler), attempt to alert allies and flank.
3. **Combat:** Throws poison stone (DC 11 Con save, poisoned for 1 minute, save each round) then retreats behind cover. Never fights to the death unless cornered.
4. **Flee threshold:** Below 50% HP, attempts to disengage and flee. If escape is blocked, goes berserk — fights with disadvantage but deals +1d4 damage from desperation.

**Loot Voice:**

- **Crude Knife:** "The handle is wrapped in what might be human hair. The blade, at least, is still sharp."
- **Stolen Trinkets:** "A locket with a portrait too faded to recognize. A single silver earring. A child's wooden horse, its legs chewed off."
- **Poison Stones (2d4):** "Smooth river stones coated in a black, tarry substance that smells faintly of fermented mushrooms and spite."

---

### Skeleton Warrior

```
artifact_type: enemy_lore
artifact_id: narrative/enemies/skeleton_warrior
references: tone_guide (deep dungeon)
dependencies: combat_mechanic (undead, bludgeoning vulnerability, reforming), loot_table (rusted weapon, fragment of memory), spawn_conditions (deep dungeon, crypts, old battlefields)
```

**Description:**

The bones are old. You can tell by the color — not white, but the yellow-grey of parchment left in sunlight for centuries. But the armor is older: bronze, green with verdigris, hammered in a style that predates the kingdom above by a thousand years. The skeleton warrior stands in perfect military posture, shield raised, short sword angled across its chest — the stance of a legionnaire awaiting inspection.

Then the skull turns. Empty sockets find you. And the warrior moves — not with the shambling clumsiness of lesser undead, but with drilled precision. It has been doing this for so long that combat is no longer a choice. It is a *habit*.

It remembers nothing of its life — not its name, not its cause, not the face of the general it once loved — but it remembers every formation, every riposte, every way to kill a person with a short sword. Muscle memory outlasts memory.

**Voice:**

Skeleton warriors do not speak except in one circumstance: when destroyed. On defeat, there is a 25% chance the animating force releases a memory — a single sentence, spoken in a language no living tongue has uttered, yet perfectly understandable:

> "The sun. I had forgotten the sun."

Or:

> "Is the war over? Please — tell me the war is over."

Or:

> "Mother. I'm sorry I didn't come home."

**Lore Fragment:**

*From "On the Persistence of Duty," a lecture by Arch-Lector Marwen, delivered at the Academy of Thaumic Arts, Year 689:*

> The skeleton warrior is not a soul trapped in bone. The soul departed long ago, released to whatever judgment awaited it. What remains is *resonance* — the imprint of discipline on a body that no longer needs a will to act. A skeleton warrior does not hate you. It does not think about you at all. It is executing maneuvers it learned before your great-great-grandparents were born, and when you die on its sword, it will not celebrate or mourn. It will simply reset to guard position and wait for the next intrusion.
>
> The tragedy of the skeleton warrior is not that it is dead. The tragedy is that its last living act — standing guard, holding a line, fighting an enemy it cannot now name — has become its eternity.

**Behavioral Script (for AI):**

1. **Idle:** Stands at attention in assigned area. Does not patrol. Does not investigate sounds — it guards its *post*. Only engages when line of sight is broken or its post is directly threatened.
2. **Combat:** Fights with formation discipline. If multiple skeleton warriors are present, they attempt to form a shield wall (adjacent allies get +1 AC). Focuses on the nearest threat; never breaks formation to chase.
3. **Vulnerability:** Bludgeoning weapons deal double damage and have a 50% chance to shatter a limb (disarm or slow). Radiant damage forces a DC 14 Wisdom save or the skeleton is stunned for one round — the light reminds it, briefly, of life.
4. **Reforming:** If not destroyed by radiant damage or a critical hit from a bludgeoning weapon, there is a 30% chance the skeleton reforms in 2d4 rounds. It does not learn from the previous fight — it cannot. It simply stands back up and resumes its post.

**Loot Voice:**

- **Bronze Short Sword:** "Warm to the touch, impossibly. The grip has worn to fit a hand slightly smaller than yours."
- **Verdigris Shield:** "The bronze facing depicts a phoenix. The straps are human leather — not monstrous, merely practical. War makes pragmatists of everyone."
- **Legionnaire's Tag:** "A small bronze disc on a rusted chain. One side: 'III LEGION, IV COHORT.' The other: a name so worn only '—AELUS' remains. You pocket it. Someone should remember Kaelus."

---

### Dungeon Guardian

```
artifact_type: enemy_lore
artifact_id: narrative/enemies/dungeon_guardian
references: tone_guide (the heart), room_description (boss_lair_throne_of_regret)
dependencies: boss_mechanic (phased fight, dialogue system, environmental interaction), spawn_conditions (boss_lair, depth 10, once per dungeon)
```

**Description (as separate from the room above — this is the *creature*, not the arena):**

Once, Kaelen-Veth was human. That was before the Sealing — before the kingdom above decided the Heart was too dangerous to use and too dangerous to destroy, and so they built a prison around it and needed someone to hold the key. Kaelen-Veth volunteered. They always volunteered.

Eight hundred years of standing guard in a room lit only by one's own life force, bleeding white fire into binding channels, has transformed the body into something architectural. The Guardian is still humanoid — two arms, two legs, a head — but the proportions have shifted. The shoulders are too broad, the arms too long, the hands too large, as if the body kept growing to match the weight of its duty. The skin is not skin anymore but something like cooled magma — grey, cracked, glowing faintly red at the deepest fissures. The face is the last human thing: tired eyes, a mouth set in a line of perpetual, bone-deep patience.

The Guardian does not hate intruders. It *envies* them. They can leave. They can choose. They can fail and be forgiven. The Guardian has had none of these luxuries for eight centuries.

**Voice:**

The Guardian speaks in a dialect of Old Imperial that the dungeon translates — a courtesy the Heart extends to all who approach it. Its voice is not loud. It does not need to be. The room carries every word.

When first encountered:

> "You wear the light like a cloak. I remember light. It was yellow, I think. Or perhaps blue. The memory is… worn. Come no further. Not as a threat. As a kindness."

When asked about its duty:

> "I guard the Heart so that no one else must. This is not heroism. Heroism is a choice renewed each morning. This is simply the thing I started doing, and now cannot stop. The distinction matters more than you think."

When the player attempts to negotiate:

> "You want me to step aside. I understand. I wanted someone to step aside for me, once. They did not. I hated them for centuries. Then I understood. If you leave now, I will be your villain in stories — the monster who barred the way. That is a gift I give you freely. Take it, and go."

**Lore Fragment:**

*Transcription of the Guardian's Oath, inscribed on the Throne in Old Imperial. Translated by Scholar-Militant Oren Vask, Year 409, who noted: "I got three lines in before I understood, and I have not slept well since."*

> I, Kaelen-Veth, Third Sword of the Unsetting Sun, do swear upon the blade that ended my first life and will end my last:
>
> I will stand at the threshold of the Heart until the Heart is forgotten.
> I will bar the way to the worthy and the unworthy alike — for worth is a lie the Heart tells to open you.
> I will greet every challenger with blade and counsel. If counsel fails, I will make their death swift. If blade fails, I will make their victory bitter.
> I will not leave this post. I will not age. I will not sleep. I will not die except by violence, and I will meet that violence with gratitude.
>
> This I swear, until the sun sets for the last time and the Heart grows cold.
>
> *(A shaky postscript, scratched into the stone by a different hand, centuries later:)*
>
> I cannot remember the sun. I remember that it was warm. I remember that I loved someone under it. Their face is gone. But the warmth is still here, somewhere. That is enough. That must be enough.

**Behavioral Script (Boss AI):**

1. **Pre-Combat (Negotiation Phase):** The Guardian speaks. The party may talk, investigate the room, or attack. Dialogue choices affect Phase Three options. Attacking without speaking skips directly to Phase One with the Guardian at +10 temporary HP (disappointed but unsurprised).
2. **Phase One — Siege:** Slow advance. Heavy single-target attacks (2d12+8 slashing). Legendary action: stomp (AoE prone, DC 16 Strength). At 50% HP, triggers Phase Two.
3. **Phase Two — Fire Remembers:** Channels ignite. Guardian gains fire aura (1d8 fire to adjacent enemies at start of Guardian's turn). Gains a ranged attack: hurls white flame (3d6 radiant, 30ft range). Phase ends at 25% HP.
4. **Phase Three — Last Oath:** Combat pauses. Guardian offers the Oath (see Boss Lair room description). Player choice determines ending:
   - *Accept Oath:* Guardian dies peacefully, transfers power, PC becomes new Guardian (campaign-altering choice).
   - *Refuse, fight:* Guardian gains "Final Vigil" buff (+3 to all attacks, advantage on all saves, cannot be stunned or charmed). Fights to the death.
   - *Refuse, but persuade (DC 22, lower if Guardian's name is spoken):* Guardian agrees to let them pass but warns them of what the Heart truly is. Guardian lives; gives the party a fragment of its own life-force as a blessing.
5. **Death:** The Guardian's final words are always: "The sun. Tell me about the sun." The white flames go out. The dome of bone begins to crack.

**Loot Voice:**

- **Heart-Forged Blade:** "The broken swords that composed it have fallen apart. What remains is a core of pure white light in the shape of a blade. It weighs nothing. It is warm. It hums a song you almost recognize."
- **Guardian's Mantle:** "A cloak of what appears to be solidified regret — grey, heavy, impossibly durable. When you wear it, you occasionally catch the scent of a place you have never been: jasmine, salt air, a sea that dried up a thousand years before you were born."
- **Memory Fragment (consumable):** "A single tear, suspended in crystal. If you consume it, you experience Kaelen-Veth's last mortal memory: a sunrise over a golden sea, a hand in yours, a voice saying 'Come home.' The warmth stays with you for the rest of the delve."

---

## Item Flavor Text

### Health Potion

```
artifact_type: item_flavor_text
artifact_id: narrative/items/health_potion
references: none
dependencies: item_mechanic (healing amount, rarity tiers), visual_design (bottle shape, liquid color per tier), spawn_conditions (common, all depths)
```

**Base Description (Common, Minor Healing):**

A small glass vial, stoppered with cork and sealed with red wax. The liquid inside is the color of crushed raspberries — if raspberries grew in the dark, fed on mineral water and bat whispers. It glows faintly, just enough to read by for half a breath. When you uncork it, the scent is: crushed herbs, a hint of iron, and something that reminds you of your mother's kitchen — even if you never had one.

**Tier Variants:**

*Greater Health Potion (Uncommon):* The bottle is cut crystal, not blown glass. The liquid within separates into two layers — gold above, crimson below — that swirl together only when shaken. The glow is brighter now, steady as a candle. The taste is honey and regret, and it knits your wounds with a warmth that feels almost like forgiveness.

*Superior Health Potion (Rare):* A flask of dark, hammered silver — cold to the touch, no matter how long you carry it. The liquid is blue-black, the color of a clear night sky underground, and if you hold it still, you can see constellations moving in its depths. Drinking it feels like falling upward into that sky, and when you land, your wounds are simply *gone* — not healed, but unwritten.

*Supreme Health Potion (Legendary):* The vial is no larger than your thumb, carved from a single garnet. There is no cork — the liquid, a single drop of brilliant white, floats suspended in the center of the gem. To use it, you must break the garnet against your chest. The drop enters your heart and for three heartbeats, you understand everything: why the dungeon was built, what the Heart really is, and the name of every person who ever loved you. Then it fades, and you are whole, and you cannot remember any of it — only that, for a moment, you were not alone.

**Flavor Voice (for pickup):**

- *Common:* "The label reads 'Heward's Handy Healing' in a cheerful script. Someone drew a small smiley face next to it. The bottle is still warm from someone's pocket."
- *Uncommon:* "A silver thimble serves as the cap. Engraved around the rim: 'For Elias, who falls down stairs.'"
- *Rare:* "The flask is dented. The previous owner tried to deflect a blade with it. The blade won. The potion remained intact. Priorities."
- *Legendary:* "You don't find this. The dungeon *gives* it to you. You simply reach into a pocket you've checked a hundred times, and it is there, and you understand: this is a gift from something that wants you to survive — for now."

---

### Iron Sword

```
artifact_type: item_flavor_text
artifact_id: narrative/items/iron_sword
references: none
dependencies: item_mechanic (base damage, durability), visual_design (blade shape, grip material), spawn_conditions (common, upper dungeon)
```

**Base Description:**

A straight blade of honest iron, forge-marked with a maker's sigil — a hammer over a crescent moon — now half-obscured by rust. The grip is leather-wrapped, darkened by sweat from hands that held it through long watches and longer fights. The pommel is a simple steel sphere, dented on one side where it was used to hammer a tent stake — or a skull. This sword has not been legendary. It has been *useful*. In the dungeon, that is better.

**Tier Variants:**

*Steel Sword (Uncommon):* A blade of folded steel, the edge holding a mirror finish despite the dungeon's damp. The crossguard is worked in the shape of a serpent eating its own tail — the Ouroboros, symbol of cycles. The grip is sharkskin, rough and unrotted. This sword was made for someone who expected to use it often and die well.

*Enchanted Sword (Rare):* The blade is cold-forged iron, impossibly smooth, inscribed with runes that pulse faintly blue when danger is near. The runes spell nothing in any living language — they are the script of a people who went underground before humans learned to write. The sword hums when you swing it, a note just at the edge of hearing. It is not a song. It is an *expectation*.

*Guardian's Blade (Boss Drop — Legendary):* See Boss Lair / Guardian loot: "Heart-Forged Blade."

**Flavor Voice (for pickup):**

- *Iron:* "Wedged between two flagstones, as if placed there deliberately. A rusty stain beneath it suggests it was not placed there first."
- *Steel:* "Still in its scabbard, still on its belt, still around the waist of a skeleton that has been here so long it has become part of the floor. The skeleton's fingers are wrapped around the grip. You have to pry them off, bone by bone."
- *Enchanted:* "Leaning against the wall of an otherwise empty room, as if someone left it there and walked away unarmed. The runes brighten when you touch it. It has been waiting for a hand."

**Equip Voice:**

- *Iron:* "The sword settles into your grip like a handshake from someone who doesn't like you but respects you."
- *Steel:* "Perfectly balanced. You realize you've been holding your breath, and the sword has been waiting for you to exhale."
- *Enchanted:* "The runes go dark. Then, slowly, they begin to spell something in a language you now understand — your name."

---

### Tower Shield

```
artifact_type: item_flavor_text
artifact_id: narrative/items/tower_shield
references: none
dependencies: item_mechanic (AC bonus, cover mechanic, strength requirement), visual_design (shape, heraldry, material), spawn_conditions (uncommon, deep dungeon, crypts, armories)
```

**Base Description:**

A wall you can carry. The shield stands nearly four feet tall, curved to deflect blows, forged from iron-banded oak. The facing is painted — or was, once: a faded heraldic charge, a lion rampant on a field of blue, now chipped and scarred by a dozen impacts. The lion's face is gone, erased by an axe blow. The straps on the reverse are ox-hide, still supple, still strong. Someone maintained this shield until the moment they couldn't.

**Tier Variants:**

*Kite Shield (Uncommon):* Smaller than a tower shield but lighter — a teardrop of reinforced steel, enameled in green and gold. The charge is a griffin, wings spread, beak open in a silent scream. The rim is edged in brass, dented but unbroken. When arrows strike this shield, the griffin's scream becomes audible — just for a moment, just for you.

*Bastion (Rare):* A tower shield of blackened steel, unadorned, unmarked by any blow — not because it has not seen battle, but because it *heals*. Scratches fade. Dents smooth. The shield is patient. The only marking is on the inner face: a single word, carved with a knife, in a handwriting that shook with fear or cold or both: "UNBROKEN." The word is also healing, slowly, the letters filling in like a closing wound.

*Bulwark of the Lost Legion (Legendary):* A shield that is also a graveyard. The facing is covered in names — hundreds of them, scratched into the steel with whatever tool was at hand: knife-points, arrowheads, fingernails. These are the names of every soldier who carried this shield and fell. The shield remembers them. When you raise it, you feel their hands on the straps with yours — not heavy, not haunting, simply *present*. Once per delve, you may speak one of the names aloud, and that soldier will step forward from the shield as a spectral ally for three rounds — not to fight for you, but to stand beside you, because no one should face the dark alone.

**Flavor Voice (for pickup):**

- *Tower Shield:* "Half-buried in a collapse, angled to protect a doorway that no longer exists. Behind it: a skeleton in shattered plate armor, still on its feet, still holding the line. You have to push past it. You whisper 'relieved' as you do, though you don't know why."
- *Kite Shield:* "Propped against a sarcophagus as if guarding the dead. The griffin's eyes are tiny garnets. They follow the light."
- *Bastion:* "Hung on a wall in an otherwise looted armory. Everything else was taken. The shield remains. You understand why when you touch it: it is *waiting* for someone who will not abandon it."
- *Bulwark:* "You find it in a mass grave — a pit of skeletons in shattered armor, and this shield laid across the top like a tombstone. The names on its face are the same names on the rusted dog tags in the pit. You lift the shield. It is not heavy. It has been carrying itself."

**Equip Voice:**

- *Tower Shield:* "You strap it on. Your left arm immediately aches with the weight. This will save your life. It will also exhaust you. Both are promises."
- *Kite Shield:* "The griffin's gems catch the torchlight and throw it back, redoubled. You feel watched — not by the shield. By what the shield represents."
- *Bastion:* "The word 'UNBROKEN' is now complete. The letters are fresh, as if carved yesterday. You did not carve them. You check your knife — it is clean."
- *Bulwark:* "The names shift. One of them — somewhere in the third row — now reads your own. It is not a threat. It is an *invitation*. You are part of the Legion now."

---

## Appendix: Quick Reference for Procedural Hookup

### Room Tags (for generator seeding)

| Tag | Description |
|-----|-------------|
| `atmosphere:damp` | Wet stone, dripping water, cold humidity |
| `atmosphere:dusty` | Thick dust, dry air, old stillness |
| `atmosphere:living` | The dungeon feels *aware*, walls pulse, air is warm |
| `hazard:darkness` | Magical or physical darkness that resists light |
| `hazard:flame` | Environmental fire, heat vents, white flame channels |
| `hazard:water` | Flooding, submerged passages, water that isn't water |
| `feature:mural` | Wall paintings, frescoes, bas-reliefs — lore delivery |
| `feature:remains` | Skeletons, corpses, evidence of previous delvers |
| `feature:ritual` | Circles, altars, channels — the dungeon was *built* for something |
| `treasure:meager` | Coppers, trinkets, the dregs |
| `treasure:modest` | Silver, minor magic, useful gear |
| `treasure:rich` | Gold, gems, enchanted items |
| `treasure:legendary` | Named items, boss drops, things the Heart remembers |
| `guardian:goblin` | Goblin nest, patrols, ambush points |
| `guardian:undead` | Skeletons, ghosts, things that forgot to stop |
| `guardian:boss` | The Guardian, unique entity, dialogue-capable |

### Enemy Tags

| Tag | Enemy | Behavior |
|-----|-------|----------|
| `skirmisher` | Goblin Scout | Flees, alerts, uses poison |
| `formation` | Skeleton Warrior | Holds position, shield wall |
| `boss` | Dungeon Guardian | Phased, dialogued, environmental |

### Item Tags

| Tag | Item | Effect |
|-----|------|--------|
| `consumable:heal` | Health Potion | Healing, tiered |
| `weapon:slash` | Iron Sword | Melee damage, tiered |
| `armor:shield` | Tower Shield | Defense, cover, tiered |

---

*This bible is alive. As new rooms are generated, new creatures spawned, new treasures unearthed — return here. The dungeon remembers everything. So must we.*

— Calliope, for the Muses
