"""Tests for task file logging streams."""

import io
import sys

from pathlib import Path

import pytest

from makim.core import Makim


def _make_makim(tmp_path: Path, level: str, log_format: str = '') -> Makim:
    log_config = {'path': str(tmp_path / 'task.log'), 'level': level}
    if log_format:
        log_config['format'] = log_format
    makim = Makim()
    makim.task_name = 'demo'
    makim.file = '.makim.yaml'
    makim.task_data = {'log': log_config}
    return makim


def _close_log_streams(*streams: object) -> None:
    for stream in streams:
        for inner in getattr(stream, 'streams', ()):
            target = getattr(inner, 'stream', inner)
            if isinstance(target, io.IOBase) and not target.closed:
                target.close()


@pytest.mark.parametrize(
    'level,log_format',
    [
        ('out', ''),
        ('out', '%(message)s'),
        ('err', ''),
        ('err', '%(message)s'),
        ('both', ''),
        ('both', '%(message)s'),
    ],
)
def test_output_streams_are_not_duplicated(
    tmp_path, monkeypatch, level, log_format
):
    """Each stream writes once to the terminal and once to the log file."""
    fake_stdout = io.StringIO()
    fake_stderr = io.StringIO()
    monkeypatch.setattr(sys, 'stdout', fake_stdout)
    monkeypatch.setattr(sys, 'stderr', fake_stderr)

    makim = _make_makim(tmp_path, level, log_format)
    stdout_stream, stderr_stream = makim._get_output_stream()

    try:
        stdout_stream.write('out line\n')
        stderr_stream.write('err line\n')
        stdout_stream.flush()
        stderr_stream.flush()

        assert fake_stdout.getvalue() == 'out line\n'
        assert fake_stderr.getvalue() == 'err line\n'

        log_content = (tmp_path / 'task.log').read_text()
        assert log_content.count('out line') == (
            1 if level in ('out', 'both') else 0
        )
        assert log_content.count('err line') == (
            1 if level in ('err', 'both') else 0
        )
    finally:
        _close_log_streams(stdout_stream, stderr_stream)
