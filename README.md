# coursera

A git and GitHub practice exercise from February 2023, with one short Python script. Despite the repository name, there are no Coursera lectures, notes or assignments here.

## Contents

| Path | Description |
| --- | --- |
| [examples/example.py](examples/example.py) | The script from the exercise. It prints one line. |
| [tools/git_walkthrough.py](tools/git_walkthrough.py) | Replays the exercise in a throwaway folder, one step at a time. |
| [tests/](tests/) | pytest tests for the script and the walkthrough. |

## Git walkthrough

The walkthrough repeats the main steps of the exercise so you can practise them without touching a real repository. It makes a working repository and a second, bare one that stands in for GitHub, then commits, pushes and clones between them. It prints each git command and its output, and it does not use the network or change your git settings.

You need Python 3.10 or newer and git 2.32 or newer.

```
python tools/git_walkthrough.py
```

Press Enter to run each step, or type `q` to stop. By default the folder is temporary and is removed at the end. To look around afterwards, give it a new or empty folder:

```
python tools/git_walkthrough.py --keep practice
```

`--no-pause` runs all six steps without waiting.

## Run the script

```
python examples/example.py
```

It prints:

```
I am adding example.py file to the remote repository.
```

## Tests

```
python -m pip install pytest
python -m pytest
```

GitHub Actions runs the tests and the walkthrough on Ubuntu and Windows, for pull requests and pushes to `main`.

## History

The first five commits, all from 7 February 2023, are the exercise itself. They create the repository, edit the README, add the script and add two blank files. The blank files are gone from the current tree but remain in the history.

## License

[MIT](LICENSE)
