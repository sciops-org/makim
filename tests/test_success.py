"""Tests for `makim` package."""

from pathlib import Path

import makim
import pytest


@pytest.mark.parametrize(
    'task,args',
    [
        ('tests.test-1', {}),
        ('tests.test-1', {'--all': False}),
        ('tests.test-2', {'--all': True}),
        ('tests.test-3-a', {}),
        ('tests.test-3-b', {}),
        ('tests.test-4', {}),
        ('tests.test-4', {'--trigger-dep': True}),
        ('tests.test-5', {}),
        ('tests.test-6', {}),
    ],
)
def test_success(task, args):
    """Test makim when expects success."""
    makim_file = Path(__file__).parent / 'smoke' / '.makim-unittest.yaml'

    m = makim.Makim()
    m.load(file=makim_file)

    args.update(
        {
            'task': task,
            'file': makim_file,
        }
    )

    m.run(args)


def test_hook_args_with_vars(tmp_path):
    """Test if the arguments of a hook can use variables."""
    output = tmp_path / 'output.txt'
    makim_file = tmp_path / '.makim.yaml'
    makim_file.write_text(
        f"""
vars:
  target: staging
groups:
  tests:
    tasks:
      notify:
        help: Write the target to a file
        args:
          target:
            help: Name of the target
            type: string
        run: echo "${{{{ args.target }}}}" > {output}
      deploy:
        help: Call the hook with a variable
        hooks:
          pre-run:
            - task: tests.notify
              args:
                target: ${{{{ vars.target }}}}
        run: echo "done"
"""
    )

    m = makim.Makim()
    m.load(file=str(makim_file))
    assert m.run({'task': 'tests.deploy', 'file': str(makim_file)})
    assert output.read_text().strip() == 'staging'
