---
name: promo-video
description: Make promo videos of a web app from scripted recordings, with their storyboards kept in the project's docs. Use to make one, to see which ones exist, to change a storyboard, text, look or music, or to record one again after the app changed.
---

# Promo video

The video is code: a storyboard drives the real app, and a second step draws the titles, captions, pointer, zoom, logo and music over the recording. So a change is an edit and a new render, and the video can be made again when the app changes.

The engine is in this skill's folder. A project keeps only its own part, in its docs, so it needs no copy of this skill:

```text
docs/videos/
  README.md          the index: every video, for whom, its status, when it was last recorded
  app.py             what the videos share: the look, and how to start the app
  <video>/README.md  the script, the design and the owner's decisions, the music, the staging
  <video>/storyboard.py
```

Start from the index. For an existing video, read its `README.md` before changing anything. For a new one, look at the storyboards that are there, and reuse their scenes and helpers. Without an index, `example/` shows each of these files. When the project keeps its docs in another folder, put `videos/` there.

## 1. Agree on the script

Write the script in the video's `README.md`: who the video is for, the message, and per scene its title, the one or two sentences of explanation, what happens in the app and the seconds it takes. Add the video to the index as "Script". Give the script to the owner and wait for their approval: a recording is slow to redo, and the script settles the pacing.

## 2. Write the storyboard

For the project's first video, copy `example/app.py` and replace its parts:

- `BRAND`: the app's own colors, fonts and logo. Use the app's loading animation as the logo when it has one; the `branding:splash-animation` skill makes one.
- `run_app` and `prepare_page`: how to start the app, and how to bring it to where every scene starts.

Then write the video's `storyboard.py`, after `example/tour/storyboard.py`:

- `SCENES`: a function per scene of the script, which drives the app with the `Recorder` of `recorder.py`.
- `MUSIC_PATH`: see step 3.

Move a helper that a second video needs to `app.py`.

## 3. Choose the music

Prefer a finished track over the piece in `music.py`, which is original and free of others' rights but sounds plain. Find candidates whose license allows this use, check the license on the source's own page, and let the owner pick by ear, as you can't hear them. Record the source, license and credit line in the video's `README.md`. The track must last as long as the video.

## 4. Make it

`make.sh` in this skill's folder says what it needs when run without arguments.

1. **Record**: `make.sh <video folder> record [scene ...]`, in the background. A drag costs about half a second per frame. A failed scene leaves a screenshot in `<video folder>/.work`.
2. **Look at stills**: `make.sh <video folder> stills <folder> <second> ...` prints when each scene starts. Look at every text and every scene before rendering.
3. **Render**: `make.sh <video folder> video <out.mp4>`, then look at a contact sheet of the file: `ffmpeg -i <out.mp4> -vf "fps=1/4,scale=480:-1,tile=6x7" -frames:v 1 sheet.png`.
4. **Deliver** the MP4 as a file, outside Git.
5. **Record what is true now**, and commit it with the storyboard: in the video's `README.md` the script as it was recorded and what the owner decided about the design, with the date; in the index the length, the status (Script, Draft or Published) and the date and app version of the recording.

| To change | Edit | Record again |
|---|---|---|
| Colors, fonts, logo, tagline: in every video | `app.py` | no |
| Music track, order of the scenes | `storyboard.py` | no |
| What happens in a scene, its words, pauses and zoom | `storyboard.py` | that scene |
| The style of titles and captions | `STYLE` in `look.py` | no |
| Fades and dissolves | the constants of `compose.py` | no |

The last two belong to the engine: try them in a copy of this skill's folder outside the project, and bring what works back to this skill.

## What makes it look good

- A scene opens with a chapter: the app pauses, dimmed, under a small label, a title and one or two sentences. Then the app moves, with a one-line caption that says what to look at.
- Titles say what the viewer gets; the label names the feature as the app does.
- Zoom only where a control is too small to read.
- Prepare a scene off camera, such as opening its tab, before making its `Recorder`.
- Drive the real controls, found by role and name. When a label in the app changes, the scene fails on it, which is the sign to update the storyboard.
- Show the app as it is. Staging, such as sample data or a hidden build number, goes under "Staging" in the video's `README.md`.

## Not there yet

The owner asked for these; the engine does not do them, so discuss them in step 1 of the next video:

- **Room between explanation and demo**: a fade of about a second, a rest before the app moves, and a chapter's length that follows its word count. Now a fade takes a third of a second and a chapter lasts 4 seconds unless the scene says otherwise.
- **Captions that stand out more**, and appear before the action they describe.
- **Exploring styles**: one short scene in three or four caption and overlay styles, as stills and short clips, for the owner to pick from before everything is recorded. For example a callout with a line to the control, a spotlight that dims the rest, a bold lower third, or a side panel beside a smaller app.
