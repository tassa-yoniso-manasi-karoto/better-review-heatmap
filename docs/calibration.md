# Effort calibration: operator guide

Everything here runs from Anki, with no coding assistant and no external library. Ratings come from recordings made where you review, which reach this device through media sync. Fit learns from them how hard answers are and how answers add up to a day's work, and tests the result against your own evening ratings. Normal users see none of it.

The reasoning and research findings are in `DESIGN.md`, under Calibration.

## Devmode

Open the debug console with `Ctrl+Shift+;`, run code with `Ctrl+Enter`.

Turn on:

```python
mw.pm.profile["heatmap_devmode"] = True
mw.pm.save()
```

The Calibration tab appears the next time you open Tools > Better Review Heatmap Options, with no restart. The flag is per profile and per device, and stays local. It is a top-level key on purpose: anything written inside `pm.profile["heatmap"]` is erased at the next settings save.

Turn off: press Stop Recording first, then run

```python
mw.pm.profile["heatmap_devmode"] = False
mw.pm.save()
```

Without Stop Recording, the recorder keeps running until the profile closes, and recording resumes by itself if devmode ever comes back on. A local fit also stays active until the profile closes.

With devmode off there is no tab, no recorder and no hidden heatmap. Calibrated effort leaves the measures unless a validated model has shipped. If it was selected, scoring falls back to the default measure and the saved choice stays. The data folder is left alone.

## Runbook

1. Turn devmode on. Ratings come from recording files made where you review: see Recordings from other devices. To time the answers given here as well, open settings, Calibration tab, Start Recording. Recording then restarts by itself at every profile open.
2. Review as usual, and answer the questions as they come: about cards once they are answered, about sittings, and about the day in the evening. Rate every evening you can: those ratings are the judge, and the scarcest.
3. Press Check Phone now and then. It shows how many recorded answers matched the review log, and whether any key failed to resolve.
4. Copy the data folder monthly.
5. Fit unlocks at 150 effort ratings and 20 rated days. Press it to see how answers add up for you. Use This Fit on This Profile colours your own calendar with the result.
6. From 300 effort ratings and 60 rated days, the report tries the ship gate. If it passes, follow Shipping. If it does not, nothing ships, and that is a valid result. Before about 90 rated days the test is weak, so NOT PASSED there isn't final: keep rating days and press Fit again. See Ship gate.

Run the smoke test on a scratch profile before step 1.

The error count in the tab should stay at 0. A failing handler never interrupts a review: it writes to `errors.log` instead, so a rising count means data may be missing.

## Questions

The recording tool asks; this add-on only reads the answers. Every answer is one tap on a row of choices, none preselected, and every question can be skipped.

| Asked | Questions |
| --- | --- |
| About a sampled card once it is answered, on a sheet over whatever follows | `effort`, then `familiar` on a new card, or `gained` or `know` on another. From wording 10, `interfered` on a card not failed; from wording 11, effort in two parts, and `richness` of every note until answered. `wrong` after a failure |
| About a sitting of 15+ cards, once it has ended, or any sitting the rater ends | `work`, `focus`, `deep`; from wording 6, `work` and a drawn `curve` |
| In the evening, once a day | `amount`, `strain`, `rest`, `versus` and `pair` when there is something to name, `learned`, a note |

A card is asked about after its answer, never on it: a control on the card went unseen on quick answers, and a question during the card would land on its clock.

## What each question means

**`effort`, 1 to 6.** How hard did you have to think on this card? Front and back together: None, Slight, Some, Solid, Hard, Maximal. Leave out how long it took and which button you pressed: both are recorded. Each step describes what happened in your head, so it needs no comparison with another review. *Used for:* stage 1 of the fit, which answers are harder.

**`familiar`, 0 to 3.** Before this new card, did you know this word or idea? *Used for:* a control in stage 1. It never scores.

**`gained`, 0 to 3, or `know`, 0 to 100,** taking turns. How much firmer the review left the card, from Nothing to Much firmer, with `fixed`, 0 to 3, on the same view from wording 9: whether it fixed something (see Wording 8 and 9); and how much of the card you know, asked about its main point on a young card and about its details on a mature one, on one scale. *Used for:* nothing scores them. The report tests whether the inputs predict them.

**`wrong`, any number of reasons.** After a failure: blank, another word or meaning, a wrong form, a missed sense, misheard or misread, on purpose, something else. From wording 8, taking the card for another word also says how the two are alike (`confused`). *Used for:* the report's effort by reason, and the classes of `confused`. It can't feed the model: public scoring never has it.

**`interfered`, 0 or 1, from wording 10.** Did another word get in the way, on a card not failed? No, or the word that came to mind instead or had to be pushed aside, with how strong its pull was (`strength`, optional). A confusion was otherwise recorded only when it made a card fail. *Used for:* nothing here yet. It is kept for a recall model that knows which words pull at each other.

**`work`, 1 to 5.** How much Anki work was that sitting, all in all? Tiny to Huge. *Used for:* stage 2, how answers add up.

**`stop`, 1 to 5.** Did that sitting make you want to stop? Not at all to So much that I stopped. *Used for:* nothing yet. It is recorded to see whether sittings with more failures feel worse.

**How learning feels, each evening, 1 to 5 with half steps.** `start`: how starting the day's reviews felt, Dreaded it to Looked forward to it. `outlook`: the feeling about learning right now, Discouraged to Eager. `drift`: whether that feeling got worse or better over the last week. `stuck`: how much failing the same cards again weighed on the day. `survey_load`: how much the questions themselves weighed on the day. *Used for:* nothing yet.

**`focus`, 1 to 5.** How well could you concentrate during it? *Used for:* a control in stage 1. It never scores.

**`deep`, 1 to 5.** How much of the sitting were you deep in it, with no break in your attention? Count stretches of several minutes on demanding cards. *Used for:* a check of sustained concentration, in the report.

**`curve`, from wording 6, in place of `focus` and `deep`.** Concentration has a depth and a length, and one answer folded both. The rater draws the sitting instead: time from its first card to its last across, depth up from Scattered (1) to Absorbed (5), with half steps, and lines where the kind of card changed. *Used for:* the control `focus` in stage 1, read off the curve at each answer, so that it rises and falls within a sitting. The report's check of sustained concentration still reads `deep`, from the sittings rated before the curve.

**`amount`, 1 to 7.** How much Anki work did you do today, all in all? From Almost none to About the most I ever do. Only Anki: a short day is a small day, even when it was all you could manage. *Used for:* stage 2, and the judge of every formula.

**`strain` and `rest`, 1 to 5.** How hard it was to get the day's study done, and how much the rest of the day took out of you. A tired or busy day shows here, not in `amount`. *Used for:* the report checks that they stay out of `amount`.

**`versus`, 1 to 5.** Next to a named earlier study day, today's work was much less, about the same, or much more. It needs no steady sense of a usual day. *Used for:* a second judge.

**`pair`, 1 to 5.** Which was more work today, of the two note types with the most time, each with ten minutes or more? It compares two piles of work done by the same person on the same day, so tiredness and chores cancel out. *Used for:* stage 2. It says most directly how a long answer weighs against a quick one.

**`learned`, 1 to 7.** How much did you learn or improve today? *Used for:* shown beside `amount` in the judge, outside the gate.

The optional note is for anything unusual, such as being ill or changing how you study. Nothing reads it automatically.

## Data folder

```text
<Anki base>/<profile>/better_review_heatmap_calibration/
```

On Linux the base is usually `~/.local/share/Anki2`. Open Data Folder in the tab goes straight there.

| File | Content |
| --- | --- |
| `events-YYYY-MM.jsonl` | All events, one JSON object per line, one file per UTC month |
| `state.json` | Whether recording is on, and since when, replaced atomically |
| `errors.log` | One JSON object per failure: `ts`, `where`, `details` |
| `report-YYYYMMDD.json` | Full report of a fit. A second fit on the same day replaces it |
| `model.json` | The local fit in use, with its note-type offsets, written by Use This Fit on This Profile |
| `state.json.corrupt` | A damaged `state.json`, set aside if that ever happens |

`state.json` holds `recording` and `recording_since` (ms, the first start). One written before the rating dialogs were retired holds their settings too: they are kept and unused.

**Copy the whole folder once a month.** Anki backups don't cover it and sync doesn't touch it. A reinstall or an add-on update leaves it in place, but losing the disk loses it, and these events can't be recovered from the revlog. A copy is safe while Anki runs: at worst the last line is truncated, and truncated lines are skipped on reading. To restore, close Anki and put the folder back.

The folder holds no card text, only sizes.

## Event schema

Version 1. Every line has `v` (1), `t` (the kind), `ts` (ms) and `run` (a random id for each recorder start). Events are raw on purpose, never computed features, so any later formula can re-derive what it needs.

`seq` numbers the presentations of cards inside one run. A redraw of the same card repeats `q` with the same `seq`, and `dataset.py` keeps the first. `seq` is null on `a` and `ans` if recording started while that card was already on screen.

**`meta`**: at each recorder start and at each rollover, including while Anki stays open.

`addon_version`, `anki_version`, `platform`, `utc_offset_min`, `rollover`, `day_cutoff`

**`q`**: question shown.

| Field | Meaning |
| --- | --- |
| `seq` | See above |
| `cid`, `nid`, `did`, `odid`, `mid`, `ord` | Card, note, deck, original deck, note type, template |
| `ctype`, `queue`, `ivl`, `reps`, `lapses`, `left` | Card fields before the answer |
| `memory` | `{"s", "d"}` FSRS stability and difficulty, or null |
| `desired_retention`, `decay`, `last_review_time` | From the card, or null. `last_review_time` is in seconds |
| `max_taken_ms` | The preset's answer time cap |
| `preset` | Deck preset id |
| `q_chars`, `a_chars` | Visible characters per side, without script, style or tags. The answer side includes the front through `{{FrontSide}}` |
| `q_media`, `a_media` | Images, video, audio and sound placeholders per side |
| `note_mod` | Note modification time in seconds |

**`a`**: answer shown. `seq`

**`ans`**: answer given.

| Field | Meaning |
| --- | --- |
| `seq`, `cid`, `ease` | As above, `ease` is the button, 1 to 4 |
| `rev_id` | `max(id)` in the revlog for this card: the exact join key |
| `taken_capped_ms`, `taken_raw_ms` | Time taken with and without the preset's cap. Null if the moment of the answer was missed |
| `ctype_after`, `ivl_after`, `memory_after`, `note_mod_after` | The card after the answer |

**`audio`**: `kind` is `begin` with `tag` (the tag's type name, never the filename), `end`, or `replay` with `cid` and `front`.

**`focus`**: `state`, the Qt application state name.

**`undo`**: `op`, `reverted_to`. Nothing reads these to pair undos: an undone answer has no revlog row any more, so `dataset.py` drops it by `rev_id`.

**`prompt`**: one per rating dialog, in folders from before the dialogs were retired. They are read for the counts and never fitted. Fields: `kind` (`answer`, `sharpness` or `day`), `wording_v`, `answers`, `rt_ms` and `skipped`; an answer adds `cid`, `rev_id`, `seq`, `ease` and the chances it was sampled with, a day `day_end_ms`, `day_answers` and its `note`. Their answers: `cost` 0 to 10 on ¼ to 8+ routine reviews, `gain` 0 to 6, `grasp` 0 to 10 in tens of percent, `why` 0 to 4, and `sharpness`, `tiring` and `learned` 1 to 7. Wordings before 4 offered every other position of `cost` and `why`.

**`complaint`**: the red button, from `wording_v` 12, a tap with `side` and `sheet`, then events naming it (`of`) for a `reason` or `withdrawn`. See Wording 12.

**`request`**: from `wording_v` 13, a button on the card that asks for the sheet of this answer (`on` true), or takes the request back (`on` false). See Wording 13.

**`missed`**: from `wording_v` 13, a question always asked may have been due, but what became of the card could not be read (`why`: `outcome`; with `verdict`, `fail`, `rival`, `p`, `drawn`, `always`). Counted in Check Phone.

## Fit and report

Fit is the machine learning step, in pure Python with no library. It runs in the background, and is enabled from 150 effort ratings and 20 rated days. Nothing is learned until you press Fit, and nothing changes your heatmap until you press Use This Fit on This Profile. DESIGN.md has the formulas. There are two stages:

1. **Cards.** An ordered logistic regression of the effort ratings on the inputs below. Its cut points are fitted too, so it learns which answers are harder, not by how much: every answer gets a difficulty. The two time inputs inform it and stay out of the difficulty. Three controls explain the ratings and never score: the sitting's `focus`, a new card's `familiar`, and drift over the months.
2. **Work.** An answer's credit is its duration to the power b, times exp(k × difficulty). b and k are found so that summed credit explains how sittings, days and pairs were rated. b is the whole time exponent: 0 counts answers, 0.4 is review-weighted, 1 is recorded time.

If the ratings can't place b, its 90% range holds both 0.2 and 0.8. b then stays at 0.4, review-weighted's exponent, and only k is fitted. The report says so.

There are two fits:

- The **shared fit** has no note-type offsets. It is what the report's weights, the judge and the gate describe, and what Copy Weights as JSON gives you, as it's the only one that can work on someone else's collection.
- The **profile fit** adds, in stage 1, one offset for each template with 30+ effort ratings. It's what Use This Fit on This Profile uses, because your own heatmap can know your own note types.

Use This Fit on This Profile writes `model.json` and scores with it at once, and at each profile open while devmode is on. Calibrated effort then appears under Color by the next time settings open. Each fit gets a new version, so saved references recompute. To go back to the shipped weights, delete `model.json` and reopen the profile.

Copy Weights as JSON copies the model body for shipping. It says `"status": "local"`, so pasting it alone releases nothing. It never holds offsets. Both buttons wait for a report with a fit in it.

The report appears in the tab, top to bottom:

**Counts.** Effort ratings, rated days, rated sittings, days with a pair, and the skip rate. `unlogged` counts revlog answers since recording began with no recorded answer: reviews of templates nothing records, or while recording was off. `undone` counts recorded answers whose revlog row is gone. Then how often each choice of each question was taken: if nearly everything sits on one or two choices, the scale isn't being used.

**Cards.** Each line is `name: weight ± standard error`, per raw input unit, on the effort ratings' own scale. A weight within about two standard errors of 0 hasn't earned its place. `(time, scored through b)` marks the time inputs, `(control)` the controls.

| Input | Meaning |
| --- | --- |
| `log_d` | ln(seconds / 10) |
| `rich` | ln(time-weighted median / median) of the template, 0 to 3 |
| `t_med` | ln(template median seconds / 10) |
| `log_d·rich`, `reps·rich` | Interactions |
| `new`, `step` | First answer, learning step |
| `again`, `hard`, `easy` | The button pressed |
| `overdue` | ln(elapsed / last interval), 0 unless interday |
| `reps` | ln(1 + interday answers so far on the card) |
| `recall` | Recall gap a day or more after the card's previous answer: logit(desired retention) − logit(R), FSRS-6 with the preset's parameters, −4 to 4 |
| `same_day_recall` | The same on the same study day, from FSRS-7 with its default parameters |
| `day_load` | ln(1 + answers given earlier that study day) |

**Note-type offsets.** From the profile fit: how much harder each template's answers felt than their inputs show. Only their differences mean anything, since the cut points take any common level. Only this profile scores with them.

**Work.** b and its 90% range, and whether the rule kept 0.4. Then k, as what an answer one standard deviation harder counts for, and what the fit loses without difficulty, in deviance: 3.8 is p 0.05. Last, the share of answers at a limit of credit.

**Judge.** The result that matters, explained under Ship gate. For each measure, its rank correlation with `amount` and with `learned` on the judged days, then what fitted adds to review-weighted, block by block, and the same on `versus`.

**Questions.** What each question shows so far, so that one showing nothing can stop being asked: how well every input, or the button alone, predicts `effort`, `gained`, `fixed` and `know` on later days; the weights of `familiar` and `focus`; effort by `wrong` reason, and the classes of `confused`; whether `rest` goes with `strain` and stays out of `amount`; how often `versus` agrees with its two days' `amount`; b from evenings alone, with pairs, and with sittings too; and `deep` against the share of a sitting that sustained concentration rewards.

**Front share.** Median front and back time per template, from recorded answers.

**Pace.** Reactivity checks on comparable answers (same template, button and phase): answers since the first question against the 30 days before it, on the revlog's own times, and the answer right after a question against the others. ×1.00 means no change, above 1 means slower. A ratio far from 1 means questions change how you review.

## Ship gate

The label above the report says PASSED or NOT PASSED with every reason. All of these must hold:

- At least 300 effort ratings and 60 rated days.
- Every fit converged.
- On days no fit of it had seen, fitted explains `amount` beyond review-weighted: the judge's z reaches 1.645, one-sided p < 0.05. And it is no worse than review-weighted in plain rank correlation with `amount`.

The judge cuts the rated days into four blocks in time order. Every block but the first is scored by a fit on everything rated before it, so no day is scored by a fit that saw it, and three quarters of the days are judged. In each block, an ordered logistic regression of `amount` on log review-weighted and log(fitted / review-weighted) gives the t of the second, and the blocks' t add up to z.

There is no fixed margin: day scores agree so closely that even a perfect fit gains only about 0.02 to 0.05 in plain rank correlation. Nor is the test a rank correlation with review-weighted removed from both sides, as it was before. Ranking bends the tails of the ratings and of the candidate alike, and a straight line on ranks leaves that bend behind, so review-weighted plus pure noise passed in 8 to 14% of simulated cases. The ordered logit works on the scale the fit itself assumes, and passes such candidates about 5% of the time.

Simulated odds of passing, on one person's real days, with a fitted measure that really is better (a time exponent of 0.7 and a difficulty effect), and with none:

| Rated days (study days) | Mixing a quick and a slow note type | One quick note type only | No real gain |
| --- | --- | --- | --- |
| about 68 (90) | 73% | 25% | 5% |
| about 90 (120) | 86% | 32% | 5% |
| about 135 (180) | 95% | 53% | 4% |

So 60 rated days is a minimum, not a fair trial: from about 90, a real gain passes most of the time. On days of one quick note type every measure ranks days almost alike, so NOT PASSED there says little. Day ratings keep coming: keep rating, and press Fit again.

## Shipping

Do this only after PASSED.

1. Press Copy Weights as JSON and replace the whole of `src/review_heatmap/effort_model.json` with it.
2. Set `status` to `validated`.
3. Check `version`. The copied value is already above every earlier fit and the shipped file, so keep it unless it fails to beat the value you just replaced.
4. Eight tests pin the unshipped `{"status": "none"}` file and fail after this edit: one each in `tests/test_activity.py`, `tests/test_metrics.py`, `tests/test_metrics_cli.py` and `tests/test_options.py`, and four in `tests/test_calibration_report.py`. Change them to patch in the model they need. The rest of the suite passes with a validated model.
5. Add a user-facing line under Added in `CHANGELOG.md`, following the rules at the top of that file.
6. Run `python -m pytest -q tests` and `npm test`, then `python scripts/build_worktree.py`.

No other code changes are needed. The measure then appears for every user as 🧪 Calibrated effort (exp.), while the default measure and `FSRS_CALIBRATION_DEFAULTS` stay as they are. Changing the default is a separate decision.

To score a model outside Anki, with `answers.json` as described in `AGENTS.md`:

```sh
python scripts/metrics_cli.py --answers-json answers.json --metric effort_model \
  --effort-model model.json --json
```

Note-type offsets never ship: public users have no ratings to fit them, and other collections have other note types. Only Use This Fit on This Profile scores with them.

Known items:

- A cold read of the measure takes about 680 ms on 117k answers, against sustained concentration 712 ms; cached, about 10 ms. Appending only new revlog rows would be faster but risks stale scores after card deletions or note type changes, so it was left out on purpose.
- The chance of recall behind `recall` and `same_day_recall` is replayed once per session, about 0.3 s on 133k answers, then extended answer by answer; DESIGN.md, Chance of recall, has the rules. Without FSRS both inputs are 0.
- `scripts/research/` matches the `research` rule in `.gitignore`, so those scripts stay local unless you re-include them.

## Smoke test

Do this on a scratch profile before the real one. Build first: `python scripts/build_worktree.py`.

```sh
ANKI_SINGLE_INSTANCE_KEY=rh-smoke anki -b <empty folder>
```

Without that key a second Anki only raises the running window and exits.

1. In the scratch Anki, install `build/better-review-heatmap-<version>.ankiaddon` through Tools > Add-ons > Install from file, restart it the same way, and add some cards.
2. Turn devmode on and Start Recording.
3. Review a few cards. In the data folder, confirm `q`, `a` and `ans` lines, each `ans` with a `rev_id`, and that a card's `taken_raw_ms` matches its own `ans` `ts` minus `q` `ts`.
4. Undo an answer: an `undo` line appears.
5. Close Anki mid-session and reopen it: recording resumes under a new `run`.
6. Leave Anki open past rollover: a new `meta` line appears at the next card.
7. Confirm the Errors count in the tab is still 0, and that reviewing feels no slower.

Then turn devmode on in the real profile and follow the Runbook.

## Known limits

- The recorder sees this desktop only, and asks nothing. Reviews from elsewhere join through recording files, see below. Without them they count as unlogged, though they still score through the revlog.
- Split timing and the ratings themselves can't score historic days or public users. They explain the fit; only revlog-derived inputs score.
- The weights describe one person. Ordering transferred to an unseen note type in the research, level did not.
- Ratings measure felt effort and felt work, not truth.

## Recordings from other devices

The recorder only runs on desktop. Reviews done elsewhere can reach Fit as recording files, which a separate tool has to write: none ships with the add-on. Fit reads every file named `_brh_cal_*` in the media folder, so media sync carries them. Check Phone in the tab shows matched answers, front and back medians, how many cards were asked about and how, and key failures, without waiting for a fit. Their effort ratings and rated days count towards Fit's thresholds before they are matched.

Write each file once and never touch it again. Media sync doesn't notice a file growing in place, and re-uploads a whole file on any change.

Each file is JSON lines, beginning with a `meta` event. Every event has `v` (1), a unique `id` for deduplication, `t` and `ts` (ms). Card events also carry `card`, as `Note type/Template`, and `key`, which is the note id or the raw text of the note's first field. A key that doesn't name exactly one card is dropped and counted.

| Event | Fields |
| --- | --- |
| `q`, `a` | Question or answer shown |
| `size` | `side`, `chars`, `media` |
| `focus` | `state`, `hidden` or `visible` |
| `audio` | `kind` `replay`, `front` |
| `state` | `phase`, `before` or `after`, with card fields and FSRS memory |
| `offer` | `cost` with `rotation`, `show_at_ms`, `p_base`, `p_long`, then `why_p` and `why`. Or `sharpness` |
| `due` | A delayed cost offer reached the card |
| `prompt` | `kind` `answer`, `sharpness` or `day`, with `wording_v`, `answers`, `rt_ms`, `skipped`, `panel_ms`. `day` adds `day_answers` and `note` |

Files never hold the answer button. Fit matches each interval ending in a real revlog answer to the card's events, within one hour: a redraw keeps the first question and flip, and another card or a reopened app starts a new presentation. Events waiting for a revlog sync are picked up by a later Fit.

- An offer with no matching answer counts as skipped, once it could have been seen: a delayed offer needs the answer to have run that long.
- `why` is kept only for a real Again on a review card, since the survey comes before the button.
- `panel_ms` is removed from that answer's duration for fitting only. Heatmap scores keep it.

Wordings before 5 asked on the card itself, with the `offer`, `due` and `prompt` events above: their answers are counted and never fitted. Split timing remains a diagnostic, never a scoring input. Files are never deleted or rewritten here.

### Wording 5

From `wording_v` 5 on, files are read as follows. These are the answers Fit reads.

A card is asked about once it is answered, on a sheet shown over whatever follows it. That keeps the question off the card being rated, and off its clock.

| Event | Fields |
| --- | --- |
| `offer` | `ask`, the question ids planned for this answer, and `p`, the chance it had of being asked about |
| `prompt`, `kind` `answer` | `wording_v` 5, `answers`, `rt_ms`, `skipped`, `after` true, `at` (ms, when the sheet closed) and `sheet_ms`. Its `ts` lies inside its own card's review, after the answer side was shown. `timer_credit_ms` when the recording tool already took the sheet's time off the clock of the card under it |
| `prompt`, `kind` `session` | A sitting: `answers`, `from_ms`, `to_ms`. No `card` |
| `prompt`, `kind` `day` | As before, with the answers below, and `versus_day` and `pair_cards` naming what `versus` and `pair` compare |
| `revision` | A later change to a card's answers: `of`, the prompt's id, then `answers`, `skipped` and `withdrawn`. No `card` |

| Answer | Values |
| --- | --- |
| `effort` | 1 to 6: how hard the card made you think, with no reference review and no time in it |
| `familiar` | 0 to 3: what was known of a new card before it |
| `know` | 0 to 100: how much of the card is known |
| `gained` | 0 to 4: what the review left behind; read as in Wording 8 and 9 |
| `wrong` | A list from `blank`, `other`, `form`, `sense`, `misread`, `purpose`, `else` |
| `work`, `focus` | 1 to 5, about a sitting: how much work it was, and how well you could concentrate |
| `deep` | 1 to 5: how much of the sitting was spent in unbroken concentration on demanding cards |
| `curve` | Session prompts from wording 6: `[[ts_ms, depth], ...]` inside `from_ms`..`to_ms`, depth 1 to 5 on whole or half steps, in time order |
| `amount` | 1 to 7, about the day: how much study was done |
| `strain`, `rest`, `versus`, `pair` | 1 to 5, about the day: how hard it felt, what the rest of the day took, and two comparisons |

`deep` was added within wording 5: sittings rated before it remain valid without it.

- An `offer` with no `prompt` for its answer was never shown. It is counted as such, never as a skip.
- A prompt with revisions is read with the answers and skips of its newest one, and the revisions themselves are dropped. The file keeps the original. A withdrawn revision answers nothing: the sheet still counts as shown, its questions as skipped. Check Phone counts changed and withdrawn answers. A revision whose prompt isn't read yet waits for it.
- `wrong` is kept only after a real Again.
- `sheet_ms` is removed from the duration of the card that was on screen while the sheet was up, for fitting only.
- `timer_credit_ms` says how much of that time the recording tool already gave back to that card's clock, so the revlog never held it. The revlog time then matches the time without the sheet, and nothing is removed twice. Check Phone shows how far recorded times sit from it under such sheets: near 0 when the credit works, about a sheet's length when it doesn't.
- A rated day holds the answers of its study day given before the rating: what came later that day wasn't rated. The last answer before the rating names the day.
- A sitting holds every answer from its first card's to its last's, found by when its cards were shown, with five minutes before `from_ms` allowed for: its bounds say when the tool received them. A day or a sitting rated twice keeps the later rating.
- `pair_cards` names the two templates `pair` compares, as `Note type/Template`, and the rating grows with the second. A day on which either wasn't answered has no pair.

### Wording 6

From `wording_v` 6, a card prompt can say more about each answer, and so can the evening and sitting prompts. Earlier prompts read as before.

- **Half steps.** An answer may lie halfway between two neighbouring levels: `effort` 2.5 lies between Slight and Some, and `know` 27.5 between 20 and 35. Only values on a half step are read, and only from wording 6. The fit treats a half step as a level of its own: its cut points are fitted, so the levels that occur are all it needs.
- **`confidence`.** From question id to 0 to 100: how sure the rater was of that answer. It is kept only for answers given; untouched means no rating. A revision carrying `confidence` replaces the prompt's, as its answers do. Check Phone and the report count it per question. No fit reads it yet. Wording 7 drops the slider, since the half steps give the same granularity: its prompts carry no `confidence`, and wording 6's are kept as recorded.
- **`fresh`**, 1 to 5: how fresh and solid the card felt in memory once its answer was seen. It is asked on cards seen a day or more before. The report tests it like `gained` and `know`.
- **Evening and sitting ratings** take half steps too, on every question: `amount` 4.5 lies between Usual and More than usual. The fits of `amount`, `work` and `pair` treat a half step as a level of its own, as for `effort`.
- **`curve`** replaces `focus` and `deep` on sitting prompts (see above). Only points inside the sitting, on a half step, are read, and at most 200 of them. A sitting with a curve and no answer is still a rated sitting for the control, never for `work`. Between two points the depth runs straight; before the first and after the last it stays at that point's.
- **`richness`**, 1 to 5: the rater's forecast of how much work the whole note will take before it is known well, asked once per note. The report tests whether it explains effort beyond the inputs, counting every rated card of a rated note. It is never a scoring input: no other collection has it.

### Wording 8 and 9

From `wording_v` 8, a failure can say what the card was taken for (`confused`). Wording 8 also put `gained` on eleven levels of its own that mixed two things: how much firmer the card was, and whether something was fixed. Wording 9 asks them apart.

- **`gained`**, from wording 9, says only how much firmer the review left the card:

  | Value | Level |
  | --- | --- |
  | 0 | Nothing |
  | 1 | Kept it alive |
  | 2 | Firmer |
  | 3 | Much firmer |

  Half steps lie between neighbours. Up to wording 7, 0 to 2 meant the same, and are read as they are. Its 3 and 4 (Fixed something, Something new) were never answered: they are dropped, as is 2.5.

  Wording 8's levels were Nothing 0, Kept it alive 1, Usual 2, Cleared a small thing 3, Feels firmer 4 and Cleared a big thing 5, with an in-between at each half. Only its answers about firmness alone are read:

  | Wording 8 | Read as |
  | --- | --- |
  | 0, 0.5, 1, 1.5 | The same |
  | 4, Feels firmer | 2 |
  | 4.5, Much firmer | 3 |
  | Any other | Dropped |

  A revision is read with its prompt's wording. The file keeps the answer as recorded.
- **`fixed`**, 0 to 3, from wording 9, is asked with `gained` on the same view: did the review fix something? No 0, A slip 1, Something real 2, Something big 3, with half steps between. The report tests it like `gained`.
- **`confused`**: with `other` among the `wrong` reasons, how the word the card was taken for is alike. It is one of `homophone`, `similar-sound`, `tone-pair`, `similar-spelling`, `similar-kanji`, `similar-meaning`, `pair` and `false-friend`.
  - The prompt's `confused_word` names that word, and `confused_listed` says whether the card already listed it among its related words.
  - It is kept only with `other`, so only after a real Again.
  - The report counts the classes under the reasons.

### Wording 10

From `wording_v` 10, a card not failed can say whether another word got in the way, and a word named can say how strong its pull was.

- **`interfered`**, 0 or 1: 0 for No, 1 with the word in the prompt's `interfered_word`. `interfered_listed` says whether the card listed that word among its related words, and `interfered_type` gives the listed entry's class. Unlike `confused`, it is kept whatever the button: a word in the way is worth knowing even on a card that turned out failed.
- **`strength`**: from question id (`confused` or `interfered`) to 0 to 100, how strong the named word's pull was, from Faint to It took over. Optional: untouched means no rating. It is kept only beside an answer that names a word, so never with `interfered` 0, and it goes with `confused` when that is dropped. A revision keeps the prompt's.
- Nothing scores them, and the report doesn't show them yet.
- Recording files may also hold `links` events: when the words a note names as related were added or removed. The add-on doesn't read them.

### Wording 11

From `wording_v` 11, effort is asked in two parts on one view, and richness of every note.

- **`effort_recall`**, 1 to 5: how hard it was to search for the word, on the front. **`effort_reading`**, 1 to 5: how much of the back had to be read with attention. Both from None to Hard, with half steps.
- **`effort`**, which the fit takes as one rating, is read as the larger of the two: the hardest part of the card. A prompt with one part only gives that part. The parts are kept as given, and wording 11's `effort` never reaches 6.
- **`richness`** is asked of every note until answered, from its first sight, and once more when its card is mature. The prompt's `richness_q` says which: `first` or `mature`.

### Wording 12

From `wording_v` 12, some questions are asked whatever the chance drew, and every sheet says what that chance was.

- **Per sheet:** `p` (the chance the sheet had of being drawn; `answer_p` reads it, and earlier sheets keep their offer's), `drawn`, `always` (questions asked whatever was drawn), `forced`.
- **`closeness`**, 0–3 with half steps, on the reasons' view. Left unanswered with `purpose`, it is no skip. It is kept with the reasons.
- **`wrong`** replaces `form` (still read on earlier sheets) with `reading` and `pitch` (pitch or tone), and adds `prompt` and `unfocused`.
- **`recalled`**, 0 or 1, after a Hard. 0 keeps the reasons, closeness and the word taken as after an Again, with `admitted_failure`. `recalled` is kept only after a Hard.
- **`confused_alike`, `interfered_alike`:** several classes, the main one first, asked fresh. Up to wording 11, `confused` held one class. They go with `other` and with a word in the way respectively; `strength.confused` goes with `confused_alike`. The report counts each class.
- **`timing`**, 1–5 with half steps. **`familiar_prompt`**, 0–2. **`grouped`** (did the showing help): `no`, `little`, `yes`. **`grouped_gave`**, asked on the same view (did the first card give the second away): `no`, `partly`, `yes`.
- **`skipped_ms`:** milliseconds on screen for each skipped question.
- **`complaint` events:** a tap with `side` and `sheet`; later events naming it (`of`) give a `reason` (the newest counts) or `withdrawn`. Each tap is joined to its showing's answer (`cid`, `rev_id`) and counted in Check Phone. Nothing scores them.
- `confused_from`, `interfered_from` and `grouped_with` are not read yet.

### Wording 13

From `wording_v` 13, several words can be named where wording 12 took one, a card in its learning steps is asked about another word after an Again, and a sheet can be asked for on the card.

- **`confused_words`, `interfered_words`:** lists in place of `confused_word`, `interfered_word` and their fields, one entry per word: `word`, `listed`, `from` (`entries`, `space` or `typed`), `type` (its entry's class), `alike` (the classes ticked under that word, the main one first) and `strength` (its pull, 0–100). The answers no longer hold `confused_alike` or `interfered_alike`, nor the prompt a `strength` object. The words a card was taken for are kept only after a real Again (or a Hard admitted as one) with `other`, `taken` 1 or `familiar_taken` 1; the words in the way only with `interfered` 1. The report counts each word's classes.
- **`taken`**, 0 or 1, after an Again in a card's learning steps: was it taken for another word. Kept only after an Again.
- **`familiar_taken`**, 1, optional on the first sight's view: another word came to mind. It is named next, as a word taken after an Again or as one in the way after a pass. Left, it is no skip.
- **`interfered`** also follows a Hard recalled (`recalled` 1), whatever the chance drew. Its "No" moves on in one tap.
- **`requested`**, per sheet: it was asked for on the card. Its `p` stays the card's chance; such a sheet is not a random draw.
- **Readings on the word chips** show in romaji as the notes write it, long vowels with a macron.

### Wording 14

From `wording_v` 14 no question is new. One reason is added, one question comes more often, and three things are recorded with nothing asked.

- **`fits`**, among the reasons of `wrong`, on the card types that offer it: the answer given was right for the prompt too. The prompt is at fault there, not the memory. It keeps its place in the list, after `prompt`.
- **`fresh`** is asked on every sheet drawn for a card last seen on an earlier study day. Up to wording 13 it took turns with `gained` and `know`, so it never came beside them.
- **An earlier day** is told by the study day, not by 24 hours: a card failed in the evening and seen again the next morning is asked whether it came at the right moment (`timing`).
- **`capped`**, per sheet: a daily cap had shut the chance of drawing it. Its `p` is then not the chance that applied.
- **`hint`**, on an answer side's event: a hint was opened on the front. Only that it was opened.
- **An `audio` event of kind `rival`:** a related word was played from the card's table, with `word` and `entry` (its entry's type).
