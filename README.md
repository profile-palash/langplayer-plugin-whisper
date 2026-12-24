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
| [tiny](https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-tiny.bin) | ~75 MB | Quick try, slower computers |
| [base](https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.bin) | ~142 MB | Good everyday choice |
| [small](https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small.bin) | ~466 MB | Better accuracy |
| [medium](https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-medium.bin) | ~1.5 GB | Best accuracy here, needs a faster computer |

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
