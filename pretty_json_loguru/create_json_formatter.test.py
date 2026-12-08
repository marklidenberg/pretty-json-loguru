import io
from datetime import datetime, timezone

from inline_snapshot import snapshot
from loguru import logger

from pretty_json_loguru.create_json_formatter import create_json_formatter


def log(write, colorize_sink=False, **options) -> str:
    output = io.StringIO()
    logger.remove()
    logger.add(
        output,
        format=create_json_formatter(**options),
        colorize=colorize_sink,
        level="TRACE",
    )
    write(
        logger.patch(
            lambda record: record.update(
                time=datetime(2025, 1, 2, 3, 4, 5, 678000, tzinfo=timezone.utc)
            )
        )
    )
    logger.remove()
    return output.getvalue()


def test_plain():
    assert log(
        lambda logger: logger.info("Hello", who="Friend!"), colorize=False
    ) == snapshot(
        '{"ts": "2025-01-02 03:04:05.678", "msg": "Hello", "extra": {"who": "Friend!"}, "level": "INFO"}\n'
    )


def test_keys_chosen_and_ordered():
    assert log(
        lambda logger: logger.warning("Hello", source="api"),
        colorize=False,
        keys=[
            "level",
            "msg",
            "source",
            "function",
            "filename",
            "name",
            "process_name",
            "thread_name",
        ],
    ) == snapshot(
        '{"level": "WARNING", "msg": "Hello", "source": "api", "function": "<lambda>", "filename": "create_json_formatter.test.py", "name": "create_json_formatter_test", "process_name": "MainProcess", "thread_name": "MainThread"}\n'
    )


def test_indent():
    assert log(
        lambda logger: logger.info("Hello", data={"a": [1]}),
        colorize=False,
        indent=True,
    ) == snapshot(
        """\
{
  "ts": "2025-01-02 03:04:05.678",
  "msg": "Hello",
  "extra": {
    "data": {
      "a": [
        1
      ]
    }
  },
  "level": "INFO"
}
"""
    )


def test_markup_and_braces_kept_as_text():
    assert log(
        lambda logger: logger.info("<red> {{x}}", data={"a": 1}), colorize=False
    ) == snapshot(
        '{"ts": "2025-01-02 03:04:05.678", "msg": "<red> {x}", "extra": {"data": {"a": 1}}, "level": "INFO"}\n'
    )
    assert log(
        lambda logger: logger.info("<red> {{x}}", data={"a": 1}), colorize=True
    ) == snapshot(
        '{"ts": "2025-01-02 03:04:05.678", "msg": "<red> {x}", "extra": {"data": {"a": 1}}, "level": "INFO"}\n'
    )


def test_colors():
    assert log(
        lambda logger: logger.info("Hello", who="Friend!"), colorize_sink=True
    ) == snapshot("""\
\x1b[37m{\x1b[32m"ts"\x1b[0m\x1b[37m: \x1b[32m"2025-01-02 03:04:05.678"\x1b[0m\x1b[37m, \x1b[97m"msg"\x1b[0m\x1b[37m: \x1b[97m"Hello"\x1b[0m\x1b[37m, \x1b[35m"extra"\x1b[0m\x1b[37m: {\x1b[35m"who"\x1b[0m\x1b[37m: \x1b[33m"Friend!"\x1b[0m\x1b[37m}, \x1b[35m"level"\x1b[0m\x1b[37m: \x1b[33m"INFO"\x1b[0m\x1b[37m}
\x1b[0m\
""")


def test_traceback_of_a_stored_exception():
    try:
        raise ValueError("Boom")
    except ValueError as caught:
        error = caught

    output = log(
        lambda logger: logger.opt(exception=error).error("Failed"),
        colorize=False,
        include_traceback=True,
        print_traceback_below=False,
        keys=["msg", "error"],
    )
    assert output == snapshot('{"msg": "Failed", "error": "ValueError: Boom"}\n')


def test_traceback_below():
    try:
        raise ValueError("Boom")
    except ValueError:
        output = log(
            lambda logger: logger.exception("Failed"), colorize=False, keys=["msg"]
        )
    assert [
        line for line in output.splitlines() if not line.startswith(" ")
    ] == snapshot(
        ['{"msg": "Failed"}', "Traceback (most recent call last):", "ValueError: Boom"]
    )
