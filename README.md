# captionlint-ko

Check Korean and English subtitles before rendering. Runs locally on Python 3.10+.
No upload, API key or GPU required.

한글과 영어가 섞인 SRT·WebVTT 자막의 줄 폭, 줄 수, 시간 겹침, 빈 자막과 영상 길이 초과를 검사합니다. 원본 파일은 수정하지 않습니다.

## Try it / 실행하기

```sh
git clone https://github.com/nolgazz12/captionlint-ko.git
cd captionlint-ko
python -m pip install .
captionlint-ko examples/demo.srt
```

The demo intentionally exits with code 1.

```text
#2 at 1800 ms [overlap] Earlier caption remains until 2000 ms
#2 at 1800 ms [width] Line 1 uses 41 columns (limit 36)
2 cues, 2 issues
```

두 번째 자막을 2초부터 시작하고 두 줄로 나누면 두 경고가 사라집니다. 수정 예시는 [clean.vtt](examples/clean.vtt)에서 확인하세요.

```sh
captionlint-ko examples/clean.vtt --json
captionlint-ko subtitles.srt --columns 32 --max-lines 2 --video final.mp4
```

## Pipeline use

Use UTF-8 input. Exit codes are **0** for clean, **1** for findings and **2** for input or tool errors. JSON contains a cue count and an issues array with 1-based cue number, start_ms, rule and message. Errors go to stderr.

- Default limits are 36 display columns and 2 lines per cue. 한글 uses four columns and ABC uses three. Adjust for your layout.
- Width is a terminal estimate. It cannot predict exact font metrics or screen clipping.
- Use a single chronological caption track. Intentional simultaneous speakers may trigger overlap warnings. Cue numbers refer to parsed order. The parser may skip malformed input, so this is not a syntax validator.
- Optional `--video` requires ffprobe on PATH and checks the container duration.

## Contribute

Run `python -m unittest -v` after installing. For a bug report, include a minimal synthetic subtitle, command and expected output. Please keep private footage out of issues.

## Credits

Uses [pysubs2](https://github.com/tkarabela/pysubs2) for parsing and [wcwidth](https://github.com/jquast/wcwidth) for display width, both MIT licensed. [ffprobe](https://ffmpeg.org/ffprobe.html) is an optional external executable and is not bundled.

[MIT License](LICENSE)
