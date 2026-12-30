# Geometry Dash levels

Two Geometry Dash levels made with Python, and the tools that build, draw and check them. Everything in a level, from its route to its art, is written as code and exported as a normal level.

- **Tideglass** is the first one: a harbor, a flooded lock, a clockwork whale and two memory locks. It starts with `compose.py`.
- **Ocean Gate** came next, with its layout in `layout.py` and its art in `ocean_gate/`. The history of that folder follows the level from its first painted bay to the build with a moving camera.

Both are timed to *Aura* by Creo. The song isn't in this repo, and neither are the game's files or the finished exports.

## How it fits together

| Files | What they do |
| --- | --- |
| `canvas.py`, `vectors.py` | Turn shapes, moves and triggers into game objects |
| `route.py`, `phrases.py`, `layout*.py` | The path the player takes, in beats of the song |
| `tide.py`, `quay.py`, `leviathan.py` and the like | The art of Tideglass |
| `ocean_gate/` | The art of Ocean Gate, one scene or animal per file |
| `beats.py`, `phase_study.py`, `score_cuts.py` | Timing measured from the song |
| `physics.py`, `clearance.py`, `sensitivity.py` | Check the route and how forgiving it is |
| `board.py`, `reel.py`, `ocean_gate/last_flight.py` | Draw a level offline, without the game |
| `safe.py`, `take.py`, `nav.py`, `*.swift` | Install a test build on this Mac and record it |

## Setup

It needs a Mac and [uv](https://docs.astral.sh/uv/). The scripts were written for one project folder, so some of them expect exports, a copy of the song or a level backup that aren't here.

```bash
uv sync
for f in live pilot hud tape; do swiftc -O -parse-as-library $f.swift -o $f; done
for f in gdstate onscreen music control; do swiftc -O $f.swift -o $f; done
```

`safe.py` changes a local save, so back yours up before you use it. The test tools press keys only in a local copy of these levels.

## License

The tools and levels here are under the [MIT license](LICENSE). Geometry Dash itself belongs to RobTop Games.
