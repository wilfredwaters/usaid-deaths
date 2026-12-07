# "Not a Single Name": Deaths After the USAID Cuts

Month-by-month map of people reported to have died after the US froze and
cancelled foreign aid in 2025, set against official claims that no one did.
Content warning: deaths of children, suicide.

Live: https://wilfredwaters.github.io/usaid-deaths/

## Evidence

    data/*.csv --> data/evidence.db (SQLite, checked by schema.sql) --> data.js

    python3 tools/build.py

- `person`: individuals described in published reports, most of them named.
- `local_count`: tallies by clinics, aid groups, reporters and researchers.
- `model_country`: Center for Global Development, Table A1 (2025).
- `claim`: official statements and key dates.
- `source`: every source, and whether we read the original.

The three kinds of evidence are never added together: they overlap and
measure different things. Nobody can prove what would have happened to one
person had aid continued, so `person.link` records who makes the link.

Static page: Leaflet, d3, Equal Earth projection, Natural Earth borders.
