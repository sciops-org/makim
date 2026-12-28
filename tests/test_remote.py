"""Tests for tasks that run on a remote host."""

from unittest import mock

import makim
import pytest

MAKIM_CONFIG = """
hosts:
  server:
    user: user
    host: localhost
groups:
  tests:
    tasks:
      remote:
        help: Run a command on the remote host
        remote: server
        run: echo test
        hooks:
          failure:
            - task: tests.failed
      failed:
        help: Called if the remote command failed
        run: echo failed
"""


@pytest.mark.parametrize(
    'exit_status,error,expected',
    [
        (0, b'', True),
        (0, b'warning: only a message', True),
        (1, b'', False),
        (2, b'command failed', False),
    ],
)
def test_remote_exit_status(tmp_path, exit_status, error, expected):
    """Test if the exit code decides about the result of a remote task."""
    makim_file = tmp_path / '.makim.yaml'
    makim_file.write_text(MAKIM_CONFIG)

    stdout, stderr = mock.Mock(), mock.Mock()
    stdout.read.return_value = b'test'
    stdout.channel.recv_exit_status.return_value = exit_status
    stderr.read.return_value = error

    m = makim.Makim()
    m.load(file=str(makim_file))

    with mock.patch('makim.core.paramiko.SSHClient') as client:
        client.return_value.exec_command.return_value = (None, stdout, stderr)
        result = m.run({'task': 'tests.remote', 'file': str(makim_file)})

    assert result is expected
