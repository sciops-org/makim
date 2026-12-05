"""Tests for the scheduler helpers."""

import subprocess

from makim import scheduler


def test_run_makim_task_passes_arguments_unquoted(monkeypatch, tmp_path):
    """Arguments are passed as a list, so they must not be shell-quoted."""
    calls = []

    def fake_run(cmd, **kwargs):
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, stdout='', stderr='')

    monkeypatch.setattr(scheduler.subprocess, 'run', fake_run)
    monkeypatch.setattr(scheduler, 'log_execution', lambda *a, **k: None)
    config_file = str(tmp_path / 'my dir' / '.makim.yaml')
    scheduler.init_globals(config_file, None)

    scheduler.run_makim_task('t', 'job', {'msg': 'hello world'})

    assert calls == [
        ['makim', '--file', config_file, 't', '--msg', 'hello world']
    ]
