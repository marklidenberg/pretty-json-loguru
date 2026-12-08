from inline_snapshot import snapshot
from loguru import logger

from pretty_json_loguru.configure_logger import configure_logger


def test_level_and_keys(capsys):
    configure_logger(level="INFO", colorize=False, keys=["msg", "extra"])
    logger.debug("Hidden")
    logger.info("Hello", who="Friend!")
    logger.remove()
    assert capsys.readouterr().out == snapshot(
        '{"msg": "Hello", "extra": {"who": "Friend!"}}\n'
    )
