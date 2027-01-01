# Speech add-on (Whisper) for LangPlayer

Creates subtitles from the speech in a video, on your own device. Nothing is
uploaded. This add-on is a small standalone program built on
[whisper.cpp](https://github.com/ggml-org/whisper.cpp) (MIT).

## Install in LangPlayer

1. Open LangPlayer → **Settings → Plugins**.
2. Install **Speech add-on (Whisper)**.
3. Download one model below and pick it in the add-on's settings.

## Choose a model

Bigger models are more accurate and slower. English-only models (`.en`) are
faster for English; the plain ones understand many languages.

| Model | Size | Good for |
|---|---|---|
| [tiny](https://huggingface.co/ggerganov/whisper.cpp/resolve/5359861c739e955e79d9a303bcbc70fb988958b1/ggml-tiny.bin) | ~75 MB | Quick try, slower computers |
| [base](https://huggingface.co/ggerganov/whisper.cpp/resolve/5359861c739e955e79d9a303bcbc70fb988958b1/ggml-base.bin) | ~142 MB | Good everyday choice |
| [small](https://huggingface.co/ggerganov/whisper.cpp/resolve/5359861c739e955e79d9a303bcbc70fb988958b1/ggml-small.bin) | ~466 MB | Better accuracy |
| [medium](https://huggingface.co/ggerganov/whisper.cpp/resolve/5359861c739e955e79d9a303bcbc70fb988958b1/ggml-medium.bin) | ~1.5 GB | Best accuracy here, needs a faster computer |

The model links above are pinned to one fixed revision of the official
`ggerganov/whisper.cpp` collection, not the moving `main` branch.
`models.json` records that revision plus the exact size and SHA-256 of
every model LangPlayer offers (the smaller quantized ones) and of the
full models above, so a download can be checked before it is used.

## How LangPlayer talks to it (for developers)

```
langplayer-whisper-plugin --model <ggml-model.bin> --pcm <file.raw> \
    [--language <code|auto>] [--offset <seconds>] [--threads <n>]
```

- Input: raw little-endian float32 PCM, 16 kHz, mono, in `--pcm` file.
- Output on stdout: `{"cues":[{"start":sec,"end":sec,"text":"..."}]}`
  (cue times include `--offset`).
- Errors: message on stderr and a nonzero exit code.

## Build from source

Needs CMake 3.20+ and a C++17 compiler. whisper.cpp v1.7.5 is fetched and
linked statically.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
```

## License

MIT — see [LICENSE](LICENSE). whisper.cpp and ggml are MIT too; the Whisper
model weights are MIT (OpenAI).

## Releasing (for developers)

1. Bump the version in `plugin.json`, `CMakeLists.txt` and
   `src/main.cpp`, then tag `v<version>` and push the tag. The Release
   workflow builds the Linux, Windows and macOS zips and publishes them
   on that tag. Pushing to `main` never rebuilds or replaces release
   assets.
2. After the assets are published, run
   `python3 tools/update_latest.py v<version>`. It reads the published
   assets' SHA-256 digests from GitHub and rewrites `latest.json` with
   the download URLs and per-platform `sha256s`, so LangPlayer verifies
   every package it installs. Commit that `latest.json` to `main`.
3. `python3 tools/check_metadata.py` validates `latest.json` and
   `models.json` offline; CI runs it on every push and pull request.

## Add-on contract

`plugin.json` declares this add-on's category, capabilities,
languages/hosts, sign-in needs, setup and settings schema version 2
for LangPlayer's pluggable add-on core. The older fields stay, so
LangPlayer 0.1.16 keeps working with it.
