# Dual game modes — design

**Date:** 2026-12-05
**Status:** approved by the product owner
**Scope:** Farma and Doprava a cestování, both 16-word topics

## Intent

Keep both ways of playing the vocabulary game:

- **Podle slova** — the original game. The child hears and sees the target word, then finds the matching picture.
- **Podle popisu** — the current game. The child hears and reads a description, the target word stays hidden, and each miss advances to the next description.

The player chooses the mode on the category intro screen, immediately before the round. The choice is per round, not a hidden setting.

## Goals

- Two clear, large mode buttons on the category intro screen.
- Word mode shows the written target word and plays "Kde je traktor?" (or the grammatical equivalent).
- Description mode keeps the existing behavior: hidden target, three clues, next clue on every miss.
- Both modes keep three attempts, varied praise/retry phrases, the reveal, the fact, the next-round phrase, progress dots, and completion.
- Word mode plays the fact as a hint after the second miss. It never names the wrong card.
- "Znovu" repeats the same mode. Going home returns to the mode choice.
- The welcome line becomes mode-neutral: "Poslechni zadání a ťukni na obrázek."

## Non-goals

- No mode setting persisted across sessions or categories.
- No new scoring, difficulty, or timer.
- No runtime LLM or network dependency.
- No changes to the 16-word topic structure.

## Approaches considered

### A. Two mode buttons on the category intro (chosen)

The existing "Hrát" button becomes a "Jak budeme hádat?" choice with two large buttons. One tap starts the round. This puts the decision exactly where play starts and keeps the child in one flow.

### B. A mode toggle on the menu or in settings

The choice would be less visible and could be forgotten. It also separates the choice from the category the child is about to play.

### C. A modal after tapping "Hrát"

Adds an extra step and a modal for a decision that can be shown directly on the intro screen.

Approach A is chosen because it is the simplest, most visible choice at the natural moment.

## Design

### Category intro

Replace the single "Hrát" button with:

```
Jak budeme hádat?

[ 📖 Podle slova ]        [ 💡 Podle popisu ]
  Uslyšíš slovo.             Uslyšíš nápovědu.
```

Both buttons are large cards. On narrow screens they stack. The intro keeps its image, topic name, intro text, back button, and mute button.

### Game state

Add `GameMode = 'word' | 'description'` and store the selected mode in `GameState`. `BEGIN_ROUND` carries the mode. `RESTART` keeps the current mode. `GO_MENU` and `OPEN_CATEGORY` clear it so the next round asks again.

Description mode advances `descriptionIndex` on a miss. Word mode leaves it at 0.

### Word mode

- Prompt: the target label is shown in the prompt panel; the app plays the `-prompt` clip ("Kde je traktor?").
- Replay replays the prompt clip.
- A miss plays a retry phrase, then the same prompt returns.
- On the second miss, the retry phrase is followed by the fact as a hint.
- The third miss reveals the target and plays the reveal and fact, as today.

### Description mode

Unchanged from the current game: the first description is the assignment; every miss advances to the next description; the target is hidden until the correct answer or reveal.

### Content and assets

Add a `prompt` field to every word in both topic files. The asset toolkit generates one `-prompt.mp3` per word when the field is present. The app content version becomes 4; the runtime rejects older cached content instead of showing a broken word mode.

The welcome line changes to "Ahoj! Budeme hledat obrázky. Poslechni zadání a ťukni na obrázek." and is regenerated once (it is shared by both topics).

### Failure and edge cases

- Missing prompt or prompt audio is a build error.
- A stale content version shows the existing load-error screen with "Zkusit znovu".
- Missing fact audio in word mode is tolerated; the second-miss hint is skipped.
- Taps during feedback stay locked; the reducer already ignores them.
- The target word remains hidden in description mode and in unsolved card accessible names.

## Review focus

- A miss in word mode must not advance the description or name the wrong card.
- Switching topics must show the mode choice again.
- Description mode must not regress its clue ladder.
- The prompt for every word must exist in both topics and match the word's grammar.
- The two-button intro must fit the tablet and phone layouts without hiding the back or mute controls.
