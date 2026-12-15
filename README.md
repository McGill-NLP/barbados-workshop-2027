# Barbados Workshop 2027
Clone of [Barbados Workshop 2024](https://mcgill-nlp.github.io/barbados-workshop-2024/).

## Updating the Participant List
Edit the 2027 roster in [data/participant.csv](data/participant.csv). The `url` column links to each participant’s profile. The `photo_source` and `photo_credit` columns record sources and named credits for newly sourced portraits.
Within each group, CSV row order determines the portrait order. Separate multiple affiliations with a middle dot (` · `) to display each institution on its own line.

Regenerate the roster with the following command.
```bash
python3 scripts/load_participant.py \
    --input_file data/participant.csv \
    --output_file participant.html
```
This updates `participant.html` and the participant and organizer sections embedded in `index.html`. The site needs no JavaScript to display the roster. Custom `--output_file` exports leave the main page unchanged.

Store participant and organizer portraits in `assets/participant` as `first_last.jpg`. Use lowercase letters, omit accent marks, and use hyphens within compound names. For example, Raúl Pérez Peláez uses `raul_perez-pelaez.jpg`. Keep the original spelling in the CSV for display. The generator uses `default.jpg` when a portrait is missing.

## Build
No build step is required. Open `index.html` directly in a browser, or serve the project with `python3 -m http.server 8000`.

The workshop dates are March 12–19, 2027. The schedule uses placeholder entries until the program is confirmed.

GitHub pages points to the `main` branch. Any new commits to this branch will trigger a deployment.
