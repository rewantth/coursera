# coursera

A git and GitHub practice exercise from February 2023, with one short Python script. Despite the repository name, there are no Coursera lectures, notes or assignments here.

## Contents

| Path | Description |
| --- | --- |
| [examples/example.py](examples/example.py) | The script from the exercise. It prints one line. |
| [tests/test_example.py](tests/test_example.py) | Checks that running the script prints the line and that loading it prints nothing. |

## Run it

You need Python 3.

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

GitHub Actions runs the same tests on pull requests and on pushes to `main`.

## History

The first five commits, all from 7 February 2023, are the exercise itself. They create the repository, edit the README, add the script and add two blank files. The blank files are gone from the current tree but remain in the history.

## License

[MIT](LICENSE)
