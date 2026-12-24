// langplayer-whisper-plugin: speech-to-text add-on for LangPlayer.
// Contract:
//   langplayer-whisper-plugin --model <ggml-model.bin> --pcm <file.raw>
//                             [--language <code|auto>] [--offset <seconds>]
//                             [--threads <n>]
// Input PCM: raw little-endian float32, 16 kHz, mono.
// Output (stdout, JSON): {"cues":[{"start":sec,"end":sec,"text":"..."}]}
// Cue times include --offset. Errors: message on stderr, nonzero exit.
#include "whisper.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <string>
#include <vector>

static void usage(FILE *f) {
    std::fprintf(f,
        "Usage: langplayer-whisper-plugin --model <path> --pcm <file.raw>\n"
        "                                 [--language <code|auto>] [--offset <seconds>]\n"
        "                                 [--threads <n>]\n"
        "Reads raw float32 16 kHz mono PCM and prints JSON cues to stdout:\n"
        "  {\"cues\":[{\"start\":sec,\"end\":sec,\"text\":\"...\"}]}\n");
}
static std::string json_escape(const std::string &s) {
    std::string out;
    for (unsigned char c : s) {
        switch (c) {
            case '"': out += "\\\""; break;
            case '\\': out += "\\\\"; break;
            case '\n': out += "\\n"; break;
            case '\r': out += "\\r"; break;
            case '\t': out += "\\t"; break;
            default:
                if (c < 0x20) { char b[8]; std::snprintf(b, sizeof b, "\\u%04x", c); out += b; }
                else out += static_cast<char>(c);
        }
    }
    return out;
}
static std::string trim(const std::string &s) {
    size_t a = s.find_first_not_of(" \t\r\n"), b = s.find_last_not_of(" \t\r\n");
    return a == std::string::npos ? "" : s.substr(a, b - a + 1);
}
int main(int argc, char **argv) {
    whisper_log_set([](ggml_log_level, const char *, void *) {}, nullptr); // keep stderr for our errors only
    std::string model, pcm_path, language = "auto";
    double offset = 0.0; int threads = 4;
    for (int i = 1; i < argc; ++i) {
        std::string a = argv[i];
        auto need = [&](const char *name) -> const char * {
            if (i + 1 >= argc) { std::fprintf(stderr, "error: %s needs a value\n", name); std::exit(2); }
            return argv[++i];
        };
        if (a == "--help" || a == "-h") { usage(stdout); return 0; }
        else if (a == "--version") { std::printf("langplayer-whisper-plugin 1.0.0 (whisper.cpp v1.7.5)\n"); return 0; }
        else if (a == "--model") model = need("--model");
        else if (a == "--pcm") pcm_path = need("--pcm");
        else if (a == "--language") language = need("--language");
        else if (a == "--offset") offset = std::atof(need("--offset"));
        else if (a == "--threads") threads = std::atoi(need("--threads"));
        else { std::fprintf(stderr, "error: unknown argument: %s\n", a.c_str()); usage(stderr); return 2; }
    }
    if (model.empty() || pcm_path.empty()) {
        std::fprintf(stderr, "error: --model and --pcm are required\n"); usage(stderr); return 2;
    }
    if (threads < 1) threads = 1;
    if (language != "auto" && whisper_lang_id(language.c_str()) < 0) {
        std::fprintf(stderr, "error: unknown language code: %s\n", language.c_str()); return 2;
    }
    std::ifstream in(pcm_path, std::ios::binary);
    if (!in) { std::fprintf(stderr, "error: cannot open PCM file: %s\n", pcm_path.c_str()); return 1; }
    in.seekg(0, std::ios::end); std::streamoff bytes = in.tellg(); in.seekg(0);
    if (bytes <= 0 || bytes % 4 != 0) {
        std::fprintf(stderr, "error: PCM file is empty or not float32-aligned: %s\n", pcm_path.c_str()); return 1;
    }
    std::vector<float> pcm(static_cast<size_t>(bytes) / 4);
    if (!in.read(reinterpret_cast<char *>(pcm.data()), bytes)) {
        std::fprintf(stderr, "error: failed reading PCM file: %s\n", pcm_path.c_str()); return 1;
    }
    whisper_context_params cparams = whisper_context_default_params();
    whisper_context *ctx = whisper_init_from_file_with_params(model.c_str(), cparams);
    if (!ctx) { std::fprintf(stderr, "error: failed to load model: %s\n", model.c_str()); return 1; }
    whisper_full_params params = whisper_full_default_params(WHISPER_SAMPLING_GREEDY);
    params.print_progress = false; params.print_realtime = false;
    params.print_timestamps = false; params.print_special = false;
    params.translate = false; params.no_context = true;
    params.n_threads = threads;
    params.language = language == "auto" ? nullptr : language.c_str();
    params.detect_language = language == "auto";
    if (whisper_full(ctx, params, pcm.data(), static_cast<int>(pcm.size())) != 0) {
        std::fprintf(stderr, "error: transcription failed\n"); whisper_free(ctx); return 1;
    }
    std::printf("{\"cues\":[");
    bool first = true;
    int n = whisper_full_n_segments(ctx);
    for (int i = 0; i < n; ++i) {
        std::string text = trim(whisper_full_get_segment_text(ctx, i));
        if (text.empty()) continue;
        double start = offset + whisper_full_get_segment_t0(ctx, i) / 100.0;
        double end = offset + whisper_full_get_segment_t1(ctx, i) / 100.0;
        std::printf("%s{\"start\":%.3f,\"end\":%.3f,\"text\":\"%s\"}",
                    first ? "" : ",", start, end, json_escape(text).c_str());
        first = false;
    }
    std::printf("]}\n");
    whisper_free(ctx);
    return 0;
}
