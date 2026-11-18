#!/usr/bin/env python3

import argparse
import csv
import glob
from html import escape
from pathlib import Path
import re
import unicodedata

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

_PARTICIPANT_TEMPLATE = r'<li><a href="{url}" target="_blank" rel="noopener noreferrer"><img loading="lazy" decoding="async" width="264" height="264" alt="{name}" src="{image_file_path}" />{name}</a>{is_organizer}({affiliation})</li>'

html = r'<ul class="faces">' + "\n"
participants = []
organizers = []
with open(args.input_file, "r") as f:
    reader = csv.DictReader(f)

    # Sort by last name with organizers first.
    sorted_rows = sorted(
        reader, key=lambda row: (not int(row["is_organizer"]), row["last_name"].lower())
    )

    for row in sorted_rows:
        # Normalize names to match image file names.
        normalized_first_name = (
            row["first_name"].lower().replace(" ", "-").replace("'", "-")
        )
        normalized_last_name = (
            row["last_name"].lower().replace(" ", "-").replace("'", "-")
        )

        glob_image_files = glob.glob(
            f"assets/participant/{normalized_first_name}_{normalized_last_name}.*"
        )
        if not glob_image_files:
            # Some portrait filenames omit accents present in the CSV names.
            filename = unicodedata.normalize(
                "NFKD", f"{normalized_first_name}_{normalized_last_name}"
            )
            filename = "".join(c for c in filename if not unicodedata.combining(c))
            glob_image_files = glob.glob(f"assets/participant/{filename}.*")

        if len(glob_image_files) == 0:
            image_file_path = "assets/participant/default.jpg"
            print(
                f"No image file found for {row['first_name']} {row['last_name']}. "
                f"Using default image."
            )
        else:
            image_file_path = glob_image_files[0]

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
            affiliation=escape(row["affiliation"]),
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
