#!/bin/sh
set -eu
cd -P "$(dirname "$0")" || exit 1
task=${1-}
case "$task" in
    ""|*[!a-z0-9_-]*) ;;
    *)
        while IFS= read -r route || [ -n "$route" ]; do
            if [ "$task" = "$route" ]; then
                exec cat "./record-check/$task.txt"
            fi
        done < routes.txt
        ;;
esac
printf '%s\n' 'Apply the stated rules and verify the answer against the supplied evidence.'
