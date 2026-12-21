#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 prepare.py "$@"
"${CXX:-c++}" -std=c++20 -O3 -Wall -Wextra direct.cpp -o direct
./direct < cases.txt > solutions.txt
./direct --exclude-natural < fixed.txt > runnerup.txt
./direct < leave1.txt > leave1.out
python3 check.py > verification.txt
cat verification.txt
python3 threshold.py > weights.txt
cat weights.txt
"${CXX:-c++}" -std=c++20 -O3 -Wall -Wextra laps.cpp -o laps
python3 -B compare.py
