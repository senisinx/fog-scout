# Release notes

One file per release from 1.65 on, `<version>.md`. The page of the GitHub release and the window "What's new", which the program shows once after the update, are made of it. `HISTORY.md` stays the chronicle.

```
tiles: rec, obs

## en
### What this release is about
- **A new thing** – One short sentence.
- **Another one** – One short sentence.
- One short sentence.

## de
### Worum es in dieser Version geht
- **Etwas Neues** – Ein kurzer Satz.
…
```

- One section per language: `en`, `de`, `it`, `ru`, `zh`, `ja`, `ko`, each with the same points in the same order.
- `tiles` names where the first points lead to, at most four (`PLACES` in `fogscout/whatsnew.py`). These points have a title in bold and stand in the window as tiles with a button, the others as short lines below. Without anything to go to, leave the line out.
- The headline (`###`) is one line per language.
- At most eight points, the most important first. Up to two more only for what has to be said: a changed default, something that is gone, a known limit of something new, a change in what happens to data.
- Only what a user sees, uses or noticed as a fault. No rare cases, no inner changes, no file names, no pull request numbers. Security fixes stay neutral.
- Small things together make one last point, or are left out.

`python tools/release_notes.py --check` says what is wrong with the file of the current version. The release job runs it before anything is published.
