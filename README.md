# Sixty-Four Fields

![The board in the middle of a game](icons/preview.jpg)

Chess as a tabletop war game: a framed board of farmland on a wooden table, by candlelight, with painted miniatures you pick up and set down.

| Miniature | Chess piece |
| --- | --- |
| Soldier | pawn |
| Horseman | knight |
| Balloon | bishop |
| Tower | rook |
| Dragon | queen |
| King | king |

Taken pieces are knocked over and stand in a row beside the board.

**Play:** https://anujmistry1985.github.io/sicty-four-fields/

On iPhone, open the link in Safari, tap Share, then **Add to Home Screen**. It then runs full screen and works offline.

## Ways to play

- **Three commanders:** easy, medium and hard, each with their own board and temper.
- **A friend on the same phone:** take turns, and the table turns to face whoever is to move.
- **A friend far away:** one player starts a war with a secret word, the other joins with the same word.

Drag one of your pieces to a lit field to give an order. Slide the board with one finger when it is close, pinch to come closer or go higher, and tap **View** to switch between the whole table, a close view and a view from straight above.

## The war map

Tap **Map** on the bar to turn it on or off.

- **Thin lines** around a field show exactly who can strike it: one line for each piece, up to three. A field split between blue and red is contested, and the bigger share has more pieces aimed at it. A field with no lines is out of everyone's reach.
- **Shadows** show threats. When a piece can be taken, the shadow of the attacker falls across the board onto it.
- **Candles** show defence. One small candle stands beside a piece for each friend that guards it.

Tap any field to see who reaches it. **More → Ink lines** turns the drawn outline and stepped light on the pieces on or off.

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
| `men.js`, `host.js` | the miniatures: soldiers and horsemen, and the sculpted pieces |
| `land.js` | the board, table, thin map lines and candles |
| `render.js`, `fx.js` | picture, smoke and fire |
| `sound.js`, `sounds.json` | sound; the sounds are made by `tools/sound/make.py` |
| `net.js` | online play |

After any change, run `python3 tools/stamp.py` from the repo root and commit the result, so that phones pick up the new version.

The pictures and models were made with the scripts in `tools/`: the pieces are sculpted in `tools/sculpt`, and the ground and the soldiers are prepared with Blender's Python module in `tools/render`. The paths inside those scripts are the ones used when they were made, and will need changing to run elsewhere.

## Credits

Built with [three.js](https://threejs.org) (MIT) and the fonts Gloock and Figtree (SIL Open Font License). Licence texts are in `licenses/`. The soldiers, horses, smoke and fire come from [Tabletop Thunder](https://github.com/anujmistry1985/tabletop-thunder).
