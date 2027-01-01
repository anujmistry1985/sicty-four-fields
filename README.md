# Sixty-Four Fields

![The battlefield in the middle of a game](icons/preview.jpg)

Chess as a vast battle, seen the way a king would see it: from a seat on a mountain top, with a white army and a black one drawn up on the plain below, farms burning at its edges and the enemy's fortress rising out of the mist behind them.

Everything is to scale. A field is about 27 metres wide, the board more than 200, and a man stands two metres tall. Pinch to lean down from the mountain until you are among them.

The stronger the piece, the fewer people it needs: each gets 180 divided by its worth in pawns. Each has a formation of its own, so it can be told from high above.

| Battalion | Chess piece | Worth | People | Seen from above, and how it fights |
| --- | --- | --- | --- | --- |
| Infantry | pawn | 1 | 180 | a tight block of spears; kills one step diagonally ahead |
| Cavalry | knight | 3 | 60 | an arrowhead of horses that rides round the flank in an L |
| Archer corps | bishop | 3 | 60 | a cross along the diagonals; volleys of arrows |
| Siege tower | rook | 5 | 36 | a rolling tower drawn by two elephants; straight ahead, through anything |
| Dragon queen | queen | 9 | 20 | the queen on her dragon inside a ring of guards; fire from above |
| King | king | beyond price | 1 | one man in a great crowned car |

Every battalion carries a standard with its chess sign. Standards that are taken are planted along the winner's edge of the field.

**Play:** https://anujmistry1985.github.io/sicty-four-fields/

On iPhone, open the link in Safari, tap Share, then **Add to Home Screen**. It then runs full screen and works offline.

## The two houses

White is **House Aldermere**, the heron: *We outlast the flood.* Black is **House Morrane**, the red moth: *Drawn to the fire.* Every piece has a commander with a name, and a captured piece is a dead commander. **Orders** keeps the roll of the dead, with who killed them. The houses, people, emblems and music are original to this game.

Each opponent fights in their own country: the Burned Vale, the Black Moor and the White March. A new war opens with a sweep from the enemy's gate to your seat. The slow score can be turned off under **More → Music**; the battle sounds have a switch of their own.

## Ways to play

- **Three commanders:** easy, medium and hard, each with their own country and temper.
- **A friend on the same phone:** take turns, and the land turns to face whoever is to move.
- **A friend far away:** one player starts a war with a secret word, the other joins with the same word.

Drag one of your battalions to a lit field to give an order. Drag on empty ground to turn and tilt the view. With two fingers, pinch to lean in and twist to turn it. **View** goes back to your seat on the mountain, then a close view, then straight above. Turning the phone on its side gives a wider view.

## The war map

Tap **Map** on the bar to turn it on or off.

- **Thin lines** around a field show exactly who can strike it: one line for each battalion, up to three. Pale lines belong to White, red lines to Black. A field with both pale and red lines is contested, and the bigger share has more battalions aimed at it. A field with no lines is out of everyone's reach.
- **Shadows** show threats. When a battalion can be taken, the shadow of the attacker falls across the board onto it.
- **Lanterns** show defence. One small lantern stands beside a battalion for each friend that guards it.

Tap any field to see who reaches it. With the map off, only the land and the armies are left.

## Online play

There is no server to run. Moves travel through free public MQTT relays (listed at the top of `net.js`), encrypted on the phone with a key made from the secret word. Several relays are used at once and both phones keep a copy of the war. Each phone checks the other's moves against the rules of chess.

The relays are run by others and come with no guarantee. To use your own, change the list. `check.html` shows which relays a device can reach. Use a word nobody would guess: anyone who has it can read and join that war.

## How it is put together

The site is plain static files with no build step.

| File | What it does |
| --- | --- |
| `app.js` | turns, orders, menus, two-player modes |
| `engine.js` | chess rules, the computer players, judging how good a move was |
| `war.js` | how orders, captures and great moves are staged |
| `men.js`, `host.js` | the battalions: formations, movement, the fallen, standards |
| `land.js` | the fields, grass, water, ruins, fortress and mist, and the map lines |
| `grim.js` | the houses and their people, the roll of the dead, fires, smoke and crows |
| `flora.js` | trees and bushes |
| `render.js`, `fx.js` | picture, smoke and fire |
| `sound.js`, `sounds.json`, `score.json` | sound and music, made by `tools/sound/make.py` and `tools/sound/score.py` |
| `net.js` | online play |

After any change, run `python3 tools/stamp.py` from the repo root and commit the result, so that phones pick up the new version.

The pictures and models were made with the scripts in `tools/`: the figures are sculpted in `tools/sculpt`, and the ground and trees are prepared with Blender's Python module in `tools/render`. The paths inside those scripts are the ones used when they were made, and will need changing to run elsewhere.

## Credits

Built with [three.js](https://threejs.org) (MIT) and the fonts Grenze Gotisch and Alegreya Sans (SIL Open Font License). Licence texts are in `licenses/`. The movements of men and horses, the smoke and the fire come from [Tabletop Thunder](https://github.com/anujmistry1985/tabletop-thunder).
