# Barbados Workshop 2027
Clone of [Barbados Workshop 2024](https://mcgill-nlp.github.io/barbados-workshop-2024/).

## Updating the Participant List
Download the CSV from [here](https://docs.google.com/spreadsheets/d/1d2FUdEIBh-7sPyyqt5xeAm1Dr_iGvhilLxpGqtOBRyQ/edit?usp=sharing).
Run the following command:
```bash
python3 scripts/load_participant.py \
    --input_file data/participant.csv \
    --output_file participant.html
```
This updates `participant.html` and the participant and organizer sections embedded in `index.html`. The site needs no JavaScript to display the roster. Custom `--output_file` exports leave the main page unchanged.

This script checks whether an image exists in `assets/participant` for each participant.
Each image should use the naming scheme `{first_name}_{last_name}.*` where `first_name` and `last_name` are all lowercase (and correspond to a record in the CSV).
Last names consisting of multiple words are delimited by `-`.

## Build
No build step is required. Open `index.html` directly in a browser, or serve the project with `python3 -m http.server 8000`.

The workshop dates are March 12–19, 2027. The website currently uses placeholder schedule entries and participants; the existing organizers remain listed. Replace these placeholders when details are confirmed. The CSV retains the previous roster for reference; running the participant generator will replace the placeholder people with the CSV contents.

GitHub pages points to the `main` branch. Any new commits to this branch will trigger a deployment.
