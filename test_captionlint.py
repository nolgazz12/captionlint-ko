import io
import json
import unittest
from contextlib import redirect_stdout, redirect_stderr

from pysubs2 import SSAEvent

from captionlint_ko import inspect_cues, main


class CaptionTests(unittest.TestCase):
    def test_mixed_width(self):
        cue = SSAEvent(start=0, end=100, text="가AB")
        self.assertFalse(inspect_cues([cue], 4, 1))
        self.assertEqual(inspect_cues([cue], 3, 1)[0]["rule"], "width")

    def test_nested_overlap(self):
        cues = [SSAEvent(start=a, end=b, text="a") for a, b in
                [(0, 900), (10, 20), (30, 40), (900, 950)]]
        self.assertEqual([x["cue"] for x in inspect_cues(cues, 5, 1)], [2, 3])

    def test_duration_and_lines(self):
        cue = SSAEvent(start=0, end=101, text=r"a\Nb")
        self.assertEqual([x["rule"] for x in inspect_cues([cue], 2, 1, 100)],
                         ["past-end", "lines"])

    def test_empty_invalid(self):
        cue = SSAEvent(start=10, end=10, text=" ")
        self.assertEqual([x["rule"] for x in inspect_cues([cue], 2, 1)],
                         ["timing", "empty"])

    def test_srt_json(self):
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(["examples/demo.srt", "--json"]), 1)
        self.assertEqual([x["rule"] for x in json.loads(out.getvalue())["issues"]],
                         ["overlap", "width"])

    def test_vtt(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(main(["examples/clean.vtt"]), 0)

    def test_missing(self):
        with redirect_stderr(io.StringIO()):
            self.assertEqual(main(["missing.srt"]), 2)
