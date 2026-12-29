# Sixty-Four Fields

![The living diorama in the middle of a game](icons/preview.jpg)

Chess, fought in a living country. The board is sixty-four rice paddies, wet and dry, between a cliff, a pond and a village. Grass moves in the wind, mist drifts over the edges, and every piece is a person or an animal that walks, rides, splashes, raises dust and fights.

| Character | Chess piece |
| --- | --- |
| Soldier with a spear | pawn |
| Horseman | knight |
| Sage with a staff of light | bishop |
| War elephant | rook |
| Dragon | queen |
| King under a parasol | king |

Those who are taken wait at the other side's edge of the field.

**Play:** https://anujmistry1985.github.io/sicty-four-fields/

On iPhone, open the link in Safari, tap Share, then **Add to Home Screen**. It then runs full screen and works offline.

## Ways to play

- **Three commanders:** easy, medium and hard, each with their own country and temper.
- **A friend on the same phone:** take turns, and the land turns to face whoever is to move.
- **A friend far away:** one player starts a war with a secret word, the other joins with the same word.

Drag one of your pieces to a lit field to give an order. Drag on empty ground to turn and tilt the view. With two fingers, pinch to lean in and twist to turn it. **View** goes back to the whole country, then a close view, then straight above. Turning the phone on its side gives a wider view.

## The war map

Tap **Map** on the bar to turn it on or off.

- **Thin lines** around a field show exactly who can strike it: one line for each piece, up to three. A field split between blue and red is contested, and the bigger share has more pieces aimed at it. A field with no lines is out of everyone's reach.
- **Shadows** show threats. When a piece can be taken, the shadow of the attacker falls across the board onto it.
- **Lanterns** show defence. One small lantern stands beside a piece for each friend that guards it.

Tap any field to see who reaches it. With the map off, only the country and the characters are left.

## Turning the site on

In the repository on GitHub: **Settings → Pages → Deploy from a branch → `main` / root → Save**. The link above works a minute or two later.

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
| `men.js`, `host.js` | the characters and how they move |
| `land.js` | the paddies, grass, water, village and mist, and the map lines |
| `flora.js` | trees and bushes |
| `render.js`, `fx.js` | picture, smoke and fire |
| `sound.js`, `sounds.json` | sound; the sounds are made by `tools/sound/make.py` |
| `net.js` | online play |

After any change, run `python3 tools/stamp.py` from the repo root and commit the result, so that phones pick up the new version.

The pictures and models were made with the scripts in `tools/`: the pieces are sculpted in `tools/sculpt`, and the ground and the soldiers are prepared with Blender's Python module in `tools/render`. The paths inside those scripts are the ones used when they were made, and will need changing to run elsewhere.

## Credits

Built with [three.js](https://threejs.org) (MIT) and the fonts Gloock and Figtree (SIL Open Font License). Licence texts are in `licenses/`. The soldiers, horses, smoke and fire come from [Tabletop Thunder](https://github.com/anujmistry1985/tabletop-thunder).
