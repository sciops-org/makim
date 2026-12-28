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


def test_args_keep_double_dash(tmp_path):
    """The value of an argument reaches hooks and conditions unchanged."""
    output = tmp_path / 'output.txt'
    makim_file = tmp_path / '.makim.yaml'
    makim_file.write_text(f"""
groups:
  notes:
    tasks:
      write:
        help: Write a note
        args:
          text:
            help: The note
            type: string
        run: echo "${{{{ args.text }}}}" >> {output}
      send:
        help: Send a note
        args:
          text:
            help: The note
            type: string
        if: ${{{{ args.text == "a--b" }}}}
        hooks:
          pre-run:
            - task: notes.write
              args:
                text: ${{{{ args.text }}}}
        run: echo "sent" >> {output}
""")
    m = makim.Makim()
    m.load(file=str(makim_file))
    m.run({'task': 'notes.send', '--text': 'a--b', 'file': str(makim_file)})

    assert output.read_text() == 'a--b\nsent\n'
