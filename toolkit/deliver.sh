#!/bin/sh
set -eu
CDPATH='' cd -P "$(dirname "$0")" || exit 1
export LC_ALL=C

task=${1-}
state=${3-}
tested_task=${4-}
if [ "$#" -gt 1 ]; then
    if [ "$2" != "--prompt" ] || [ "$#" -gt 4 ]; then
        printf '%s\n' 'Usage: deliver.sh TASK [--prompt [STATE [TESTED_TASK]]]' >&2
        exit 2
    fi
    cat ./guidance/always.txt
    case "$state" in
        missing-evidence|failed-check) cat "./guidance/$state.txt" ;;
    esac
fi

case "$task" in
    ""|*[!a-z0-9_-]*) ;;
    *)
        while IFS= read -r route || [ -n "$route" ]; do
            if [ "$task" = "$route" ]; then
                if [ "$state" = ready ] && [ "$tested_task" = "$task" ]; then
                    exit 0
                fi
                exec cat "./record-check/$task.txt"
            fi
        done < ./routes.txt
        ;;
esac
exec cat ./guidance/unknown.txt
