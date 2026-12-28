#!/bin/bash
# ./ws docs: the history of the project's documents and small scripts, for a folder that holds several repositories. Any git command works: ./ws docs log, ./ws docs diff.
# ./ws docs save "<message>" records every change, new and moved files included. .docs-ignore says which files belong to it.
# Its Git folder is called .docs-git on purpose. A plain .git here would make `git apply` in unversioned folders below skip patches without a word,
# and `rg` skip every folder this history leaves out.
set -euo pipefail
W=$(cd "$(dirname "$0")/.." && pwd)
g() { git -C "$W" --git-dir="$W/.docs-git" --work-tree="$W" -c core.excludesFile="$W/.docs-ignore" "$@"; }
[[ $# -gt 0 && $1 != -h && $1 != --help ]] || { sed -n 2,3p "$0"; exit 2; }
[[ -d $W/.docs-git ]] || { git init -q --bare "$W/.docs-git"; git --git-dir="$W/.docs-git" config core.bare false; }
if [[ $1 == save ]]; then
  [[ $# == 2 && -n $2 ]] || { echo 'Usage: ./ws docs save "<message>"'; exit 2; }
  g add -A
  if g diff --cached --quiet; then echo "Nothing changed."; else g commit -q -m "$2"; g log -1 --format='%h %s' --shortstat; fi
else
  g "$@"
fi
