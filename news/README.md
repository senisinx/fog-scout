# Release notes

One file per release from 1.65 on, `<version>.md`. The page of the GitHub release and the card "New since …" on the program's overview both show it. `HISTORY.md` stays the chronicle.

```
## en
- One short sentence.
## de
- Ein kurzer Satz.
```

- One section per language: `en`, `de`, `it`, `ru`, `zh`, `ja`, `ko`, each with the same points in the same order.
- At most eight points, the most important first. Up to two more only for what has to be said: a changed default, something that is gone, a known limit of something new, a change in what happens to data.
- Only what a user sees, uses or noticed as a fault. No rare cases, no inner changes, no file names, no pull request numbers. Security fixes stay neutral.
- Small things together make one last point, or are left out.

`python tools/release_notes.py --check` says what is wrong with the file of the current version. The release job runs it before anything is published.
