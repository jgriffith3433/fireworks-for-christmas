# The film workshop

This branch renders *Fireworks for Christmas*. Change `job.json` and push: GitHub Actions renders the frames on many machines at once, joins them with the song, and puts the result on the branch `film-out`.

- `shots.py` the film, shot by shot
- `film.py` turns a shot into frames (Blender Cycles, then fireworks, snow and film grain on top)
- `actor.py`, `perform.py`, `dance80.py` people, their recorded movement and their steps
- `takes.py` the second take of most scenes: slower, softer, hands that hold things
- `env.py`, `stage.py`, `wear.py` city, river, park, clothes
- `fire.py`, `fx.c`, `post.py` fireworks and the look of the picture

People and recorded movement: [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox), MIT License (see `people/LICENSE.txt`). The 80s steps come from the CMU motion capture database: the data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217. Building outlines of Lower Manhattan: [deck.gl-data](https://github.com/visgl/deck.gl-data). Rendered with Blender.
