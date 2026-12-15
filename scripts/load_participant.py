#!/usr/bin/env python3

import argparse
import csv
from html import escape
from pathlib import Path
import re
import unicodedata


def filename_part(name):
    decomposed = unicodedata.normalize("NFKD", name.casefold())
    letters = "".join(c for c in decomposed if not unicodedata.combining(c))
    return re.sub(r"[\W_]+", "-", letters).strip("-")


parser = argparse.ArgumentParser(
    description="Load participant data from CSV and format as HTML."
)
parser.add_argument(
    "--input_file",
    action="store",
    type=str,
    default="data/participant.csv",
    help="Path to CSV file containing the participant data.",
)
parser.add_argument(
    "--output_file",
    action="store",
    type=str,
    default="participant.html",
    help="Path to write formatted HTML file to.",
)
args = parser.parse_args()

_PARTICIPANT_TEMPLATE = (
    '<li><a href="{url}" target="_blank" rel="noopener noreferrer">'
    '<img loading="lazy" decoding="async" width="264" height="264" alt="" '
    'src="{image_file_path}" />{name}</a>{is_organizer}'
    '<div class="affiliations">{affiliation}</div></li>'
)

html = r'<ul class="faces">' + "\n"
participants = []
organizers = []
with open(args.input_file, "r") as f:
    reader = csv.DictReader(f)

    # Keep organizers first in the combined export and preserve CSV order within each group.
    for row in sorted(reader, key=lambda row: not int(row["is_organizer"])):
        first = filename_part(row["first_name"])
        last = filename_part(row["last_name"])
        image_file_path = f"assets/participant/{first}_{last}.jpg"
        if not Path(image_file_path).is_file():
            image_file_path = "assets/participant/default.jpg"
            print(
                f"No image file found for {row['first_name']} {row['last_name']}. "
                f"Using default image."
            )

        # Mark organizers.
        if int(row["is_organizer"]):
            is_organizer = "<b>Organizer</b><br />"
        else:
            is_organizer = ""

        item = _PARTICIPANT_TEMPLATE.format(
            url=escape(row["url"], quote=True),
            image_file_path=escape(image_file_path, quote=True),
            name=escape(f"{row['first_name']} {row['last_name']}", quote=True),
            is_organizer=is_organizer,
            affiliation="<br />".join(
                escape(part.strip()) for part in row["affiliation"].split("·")
            ),
        )
        html += "\t" + item + "\n"
        if int(row["is_organizer"]):
            organizers.append(item.replace(is_organizer, ""))
        else:
            participants.append(item)

html += "</ul>"
html = html.expandtabs(4)

with open(args.output_file, "w") as f:
    f.write(html)

# The main page embeds the roster so it also works without JavaScript or a server.
# Keep it in sync when updating the standard participant file, while leaving
# custom --output_file exports independent of the website.
if Path(args.output_file).resolve() == Path("participant.html").resolve():
    page = Path("index.html")
    if page.exists():
        content = page.read_text()
        for name, items, classes in (
            ("participants", participants, "people"),
            ("organizers", organizers, "people organizers"),
        ):
            pattern = rf"(<!-- {name}:start -->).*?(<!-- {name}:end -->)"
            replacement = f'<ul class="{classes}">\n' + "\n".join(items) + "\n</ul>"
            content = re.sub(
                pattern,
                lambda match: match[1] + "\n" + replacement + "\n" + match[2],
                content,
                flags=re.DOTALL,
            )
        page.write_text(content)
