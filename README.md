# Fireworks for Christmas

A small, silly, heartfelt film that plays live in your browser. You are the firework. The star is the audience.

One Christmas song that everybody is tired of turns a whole world of grey coats into the same happy idiot, for three minutes and forty-seven seconds.

**Watch:** https://jgriffith3433.github.io/fireworks-for-christmas/

## What you are looking at

Nothing here is a video file. Every frame is drawn live with WebGL 2, in step with the song: the city, the river, the snow, the fireworks, and every person in the crowd. There are no libraries and no build step.

* Tap the picture to show the controls. Drag the bar to jump.
* Pause to see the number and name of the shot you are in. That makes giving notes easy ("shot 23, more cat").
* Left and right arrow keys step from shot to shot. `F` is full screen.
* `?t=70` in the address starts at 70 seconds.

## How it is put together

| File | What it does |
| --- | --- |
| `js/show1.js`, `js/show2.js` | The film itself: every shot, camera move and joke, written against the bars of the song |
| `js/film.js` | The timeline: cameras, lenses, slow motion, light |
| `js/fire.js` | Fireworks, sparks and smoke |
| `js/city.js`, `js/sets.js` | The city by the river, and everywhere else we go |
| `js/people.js`, `js/looks.js`, `js/dance.js` | The cast, what they wear, how they move |
| `js/kit.js`, `js/signs.js`, `js/feed.js` | Props, signs and screens |
| `js/sound.js`, `js/main.js` | The song, a few quiet noises, and the player |

## Thanks

The bodies of the cast are built from the [MakeHuman](http://www.makehumancommunity.org/) base mesh and targets (CC0).
