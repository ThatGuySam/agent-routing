#!/bin/sh
set -eu
CDPATH='' cd -P "$(dirname "$0")" || exit 1
export LC_ALL=C

task=${1-}
state=${3-}
tested_task=${4-}
if [ "$#" -gt 1 ] && { [ "$2" != "--prompt" ] || [ "$#" -gt 4 ]; }; then
    printf '%s\n' 'Usage: deliver.sh TASK [--prompt [STATE [TESTED_TASK]]]' >&2
    exit 2
fi

fail() {
    printf '%s\n' "$1" >&2
    exit 1
}

read_file() {
    content=$(cat "./$1" 2>/dev/null) || fail "Cannot read $1"
    case "$content" in
        *[![:space:]]*) ;;
        *) fail "Empty file: $1" ;;
    esac
}

# Keep extra blank lines visible to the route validator.
listing=$(cat ./routes.txt 2>/dev/null && printf '.') || fail "Cannot read routes.txt"
listing=${listing%.}
listing=${listing%"
"}
selected=guidance/unknown.txt
seen=" "
while IFS= read -r route; do
    case "$route" in
        ""|*[!a-z0-9_-]*) fail "Invalid route in routes.txt" ;;
    esac
    case "$seen" in
        *" $route "*) fail "Duplicate route in routes.txt" ;;
    esac
    seen="$seen$route "
    if [ "$task" = "$route" ]; then
        selected="record-check/$route.txt"
        if [ "$state" = ready ] && [ "$tested_task" = "$task" ]; then
            selected=
        fi
    fi
done <<ROUTES
$listing
ROUTES

# Publish only after every selected file has been read.
output=
append() {
    read_file "$1"
    output="$output$content
"
}

if [ "$#" -gt 1 ]; then
    append guidance/always.txt
    case "$state" in
        missing-evidence|failed-check) append "guidance/$state.txt" ;;
    esac
fi
if [ -n "$selected" ]; then
    append "$selected"
fi
printf '%s' "$output"
