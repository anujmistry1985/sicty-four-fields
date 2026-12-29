# Sixty-Four Fields

![The field in the middle of a war](icons/preview.jpg)

Chess as a war, seen by the eagle above it. The board is farmland. Every piece is a war machine shaped like its chess piece, with troops standing the way it attacks.

**Play:** https://anujmistry1985.github.io/sicty-four-fields/

On iPhone, open the link in Safari, tap Share, then **Add to Home Screen**. It then runs full screen and works offline.

## Ways to play

- **Three commanders:** easy, medium and hard, each with their own country and temper.
- **A friend on the same phone:** take turns, and the field turns to face whoever is to move.
- **A friend far away:** one player starts a war with a secret word, the other joins with the same word.

Drag one of your armies to a lit field to give an order. Slide the field with one finger when it is close, pinch to come closer or go higher, and tap **View** to switch between the whole field, a close view and a view from straight above.

## The war map

Every field shows exactly who can strike it. A blue or red edge means only that side can, and a thicker edge means more armies. A split field is contested, and the bigger share has more armies aimed at it. A bare field is out of everyone's reach. A star fort marks each side's best guarded army, and arrows show where each side is attacking hardest. Tap any field to see who reaches it. Turn the map off under **More**.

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
| `life.js` | the fighting that goes on between moves |
| `men.js`, `host.js` | soldiers and horses, war machines |
| `land.js`, `flora.js` | fields, camps, river, weather, trees and hedges |
| `render.js`, `fx.js` | picture, smoke and fire |
| `sound.js`, `sounds.json` | sound; the sounds are made by `tools/sound/make.py` |
| `net.js` | online play |

After any change, run `python3 tools/stamp.py` from the repo root and commit the result, so that phones pick up the new version.

The pictures and models were made with the scripts in `tools/`: the war machines are sculpted in `tools/sculpt`, and the ground, trees and troop sheets are rendered with Blender's Python module in `tools/render`. The paths inside those scripts are the ones used when they were made, and will need changing to run elsewhere.

## Credits

Built with [three.js](https://threejs.org) (MIT) and the fonts Gloock and Figtree (SIL Open Font License). Licence texts are in `licenses/`. The soldiers, horses, smoke and fire come from [Tabletop Thunder](https://github.com/anujmistry1985/tabletop-thunder).
