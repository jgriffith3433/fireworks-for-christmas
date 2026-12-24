# The film workshop

This branch renders *Fireworks for Christmas*. Change `job.json` and push: GitHub Actions renders the frames on many machines at once, joins them with the song, and puts the result on the branch `film-out`.

- `shots.py` the film, shot by shot
- `film.py` turns a shot into frames (Blender Cycles, then fireworks, snow and film grain on top)
- `actor.py`, `dance80.py` people and their steps
- `env.py`, `stage.py`, `wear.py` city, river, park, clothes
- `fire.py`, `fx.c`, `post.py` fireworks and the look of the picture

People and recorded movement: [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox), MIT License (see `people/LICENSE.txt`). Building outlines of Lower Manhattan: [deck.gl-data](https://github.com/visgl/deck.gl-data). Rendered with Blender.
