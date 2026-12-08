import re
import sys

from inline_snapshot import snapshot

from pretty_json_loguru.format_traceback import format_traceback


def test_plain_outside_except():
    try:
        raise ValueError("Boom")
    except ValueError:
        exception = sys.exc_info()

    lines = format_traceback(exception=exception, colorize=False).splitlines()
    assert [lines[0], lines[-1]] == snapshot(
        ["Traceback (most recent call last):", "ValueError: Boom"]
    )


def test_colorized():
    try:
        raise ValueError("Boom")
    except ValueError:
        exception = sys.exc_info()

    plain = re.sub(
        r"\x1b\[[0-9;]*m", "", format_traceback(exception=exception, colorize=True)
    )
    assert plain.strip().splitlines()[-1] == snapshot("ValueError: Boom")
