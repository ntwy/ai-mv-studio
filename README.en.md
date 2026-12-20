# AI MV Studio

[中文](README.md) · [Release files](https://github.com/ntwy/ai-mv-studio/releases/tag/v1.0.0) · [Director skill](skills/direct-music-video/SKILL.md)

![Night Mail, a letter addressed to an absent god](docs/stills/night-mail.jpg)

A letter comes back to a nearly empty train. The girl recognizes the signature. It is her own.

Explore the 17 chapters of **Night Mail**, a short exercise in refraction called **Tidal Study**, or bring your own music. This workshop connects an editable shot list, a local waveform editor, Blender cameras, After Effects compositions and audio checks. The notes and skill are primarily in Chinese. The source and command-line tools use English. The films contain fast motion and sudden changes in brightness.

[Download the offline screening room](https://github.com/ntwy/ai-mv-studio/releases/download/v1.0.0/Postmark-Screening.zip) and open Screening.html. Press V to switch between an excerpt and a frame-locked wireframe wipe. Press I in the feature to inspect that frame. The JSON export includes your comments, source links, AE composition and offsets, Blender camera and corresponding pass frames, plus the chapter's production notes.

### Start with four seconds

The release page lists the available assets. While a release is marked Pre-release, use the first pack and the skill while the larger files arrive.

[Download the first pack](https://github.com/ntwy/ai-mv-studio/releases/download/v1.0.0/Postmark-01-Footfall.zip). Unzip, open `Scene/02_Footfall.blend` in Blender, then try the same moment in After Effects 2025. Start with an empty unsaved AE project and run `PMWalkQuick.jsx` via File → Scripts. It builds a 1,107-frame edit, saves an AEP beside the script and adds a render queue item. AE needs an H.264 output module and write access to the working folder. No Adobe account or software is included. Open a fresh empty project for each script. Use a new working copy to protect an existing edit.

The opening camera runs from frame 958 to 1199 of the film, inclusive. Master frame 1117 is frame 159 in the shot. The heel hits first. Watch the hair lag behind the turn and the focus pass from her shoulder to the mail slot. Change one of these at a time.

| ![Heel](docs/stills/heel.jpg) | ![Back](docs/stills/back.jpg) | ![Mail slot](docs/stills/slot.jpg) |
| --- | --- | --- |
| f1009 | f1117 | f1199 |

```sh
python projects/postmark/pmshot.py 00:18:37 1117 15106 --json
python projects/postmark/restore.py ../Postmark --set workshop --list
python projects/postmark/restore.py ../Postmark --set workshop
```

The first command works without media. The next two show disk usage and install the 1.98 GB workshop into its own folder. Download cache and editable installation use separate space. Choose `first` for the walk, `film` for the compressed feature edit, `models` for the source scenes, `compare` for the edit and technical reel, `workshop` for those and all models. The optional `master` set uses high-quality source passes. `all` includes both. Use `--check` for local checksums or `--offline --cache path/to/downloads` for previously downloaded files.

### Bring your own music

Use Python 3.10+, FFmpeg and ffprobe, with a separate directory per edit. Run from the root of a checkout. For the supplied exercise replace the first creation command with `python studio.py demo ../cut`.

```sh
python -m pip install -r requirements.txt
python studio.py new ../cut --audio "/path/to/my-song.wav" --fps 60
python studio.py board ../cut
```

Open Board.html locally. Drag the waveform or step with arrow keys. Use M for an accent, S for a split and L to loop a shot. Record the action, the connection to its neighbors and the musical reason for cutting here. Export edits and review the file.

```sh
python studio.py apply ../cut /path/to/Board.edit.json
python studio.py check ../cut
python studio.py build ../cut --name Edit01
python studio.py recall projects/postmark projects/tidal-study --tags delay,occlusion
```

Run Edit01.jsx in AE to audition the timing. Blank shots give you a guide. Supply local plates via `shots.csv` and rebuild with a fresh name and `--require-plates`. The recording stays in the local edit. Use `python studio.py mux ../cut picture.mp4 film.mp4` for a frame-matched 60p render or `python studio.py review ../cut film.mp4` to check a file. Timing checks complement a viewing with sound.

Read [working instructions](AGENTS.md), [the original projects and sources](docs/provenance.md) and [the specific conditions attached to each lesson](projects/postmark/lessons.jsonl). The public study score is synthesized independently. The original song, lyrics and other creators' project files are excluded.
