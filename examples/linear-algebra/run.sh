#!/bin/sh
# Build the example against a separate Linear Algebra checkout.
set -eu
algebra=$(cd "${1:?pass the path to rattle-linear-algebra}" && pwd -P)
parent=$(dirname "$algebra")
folder=$(basename "$algebra")
cd "$(dirname "$0")/../.."
. ./toolchain.sh
set -- "$folder/crates.sh" "$folder/src"
for crate in $(cd "$algebra"; . ./crates.sh; echo "$names"); do
    set -- "$@" "$folder/$crate/src"
done
COPYFILE_DISABLE=1 tar -cf - src examples/linear-algebra/main.rt -C "$parent" "$@" |
    with_rattle sh -ec '
        tar --no-same-owner --warning=no-unknown-keyword -xf -
        algebra=$(cd "$1"; . ./crates.sh; links)
        set -- build --unproved --table-space 16777216 --crate-name app --output "$PWD/app" \
            --library-crates core,os,access,heap,global,alloc,std
        for dep in core os access heap global alloc std; do
            set -- "$@" "$dep=$RATTLE_HOME/lib/std/$dep/$dep.rti"
        done
        rattle "$@" $algebra "statistics=$PWD/src/lib.rt,core,os,std" \
            "app=$PWD/examples/linear-algebra/main.rt,core,os,std,linear_algebra,statistics"
        exec timeout -k 3s 120s "$PWD/app"
    ' sh "$folder"
