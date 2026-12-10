# Personal agent skills

Reusable Codex skills for feature branches, GitHub pull requests and reviews, and Unity builds and validation. Each folder under `skills/` is a complete skill, including any references or scripts it needs.

## Install and check

From the repository root, use Python 3.9 or newer. GNU Make is optional.

```sh
make install
make check
```

By default, the installer uses `~/.agents/skills` in your home directory. To use a different directory, pass `DEST` to Make. Use `PYTHON` if you need to select a different Python executable.

```sh
make install DEST="./local skills"
make check DEST="./local skills"
```

You can run the same commands with Python directly. Use `python3` on systems where that is the Python 3 command.

```sh
python manage_skills.py install
python manage_skills.py check
python manage_skills.py check --dest "./local skills"
```

`install` copies the skill files from this checkout and replaces modified copies at the destination. It preserves other installed skills and any local-only files within the copied skill folders. If a link or a file-versus-directory mismatch blocks an update, the command reports the path so you can resolve it.

`check` compares the contents and paths of files in the repository's skill folders against their installed copies. It reports missing, changed, and extra entries within those folders. It exits with status `0` when they match, `1` when they differ, and `2` when it cannot complete the comparison.

Both commands group results by skill and list matching files even when every skill is up to date. Changed UTF-8 files show before and after character counts, the number of lines added and removed, and a unified diff from the installed copy to the repository copy. Character counts include line endings. Differences limited to line endings are flagged explicitly. Binary and non-UTF-8 files show byte counts. After copying files, `install` reports them as `Added` or `Updated` and shows the changes it applied.

Edit and commit the files under `skills/` to carry changes to another computer. After pulling those changes there, run `make install` and `make check`.
