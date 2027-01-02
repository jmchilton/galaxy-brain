#!/bin/sh
# Runs Galaxy's own Cut script on small tables. Usage: reproduce.sh <Galaxy folder> <empty folder for the files>
# For the script before the branch cut_reports_skipped_lines, which takes a fifth argument (discard, header or data).
set -e
G=$(cd "$1" && pwd)
cd "$2"
printf '#KEY\ta\tb\nG1\t1\t2\nG2\t3\t4\n' > key.tsv
printf '#1F77B4\tblue\n#FF7F0E\torange\n' > colours.tsv
printf '"gene","description","length","sample_1","sample_2"\n"G1","actin, beta",500,12,27\n"G2","actin",600,5,7\n' > quoted.csv
cut_() {
    echo "== $1, columns $2, delimiter $3"
    perl "$G/tools/filters/cutWrapper.pl" "$1" "$2" "$3" out > stdout 2> stderr
    cat out
    echo "-- $(wc -l < out) lines, $(wc -c < stdout) bytes of stdout, $(wc -c < stderr) bytes of stderr"
}
cut_ key.tsv c1,c3 T
cut_ colours.tsv c1,c2 T
cut_ quoted.csv c1,c4 C
python3 "$G/lib/galaxy/datatypes/converters/tabular_csv.py" -i quoted.csv -o quoted.tsv
cut_ quoted.tsv c1,c4 T
