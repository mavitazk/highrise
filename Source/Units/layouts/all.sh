#!/bin/bash
# writes the plan files of all homes again (4704 is typed by hand); prints only what is not fine
cd "$(dirname "$0")"; ls [45][0-9][0-9][0-9].json | sed 's/.json//' | grep -v 4704 | xargs -P 8 -I{} sh -c 'python recipes.py {} 2>&1 | grep -v "fine |" | cut -c1-420 | sed "s/^/{}: /"'
