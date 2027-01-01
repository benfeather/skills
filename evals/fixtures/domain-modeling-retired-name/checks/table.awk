BEGIN { FS = "|" }
!/^[[:space:]]*[|]/ { next }
{ for (i = 2; i <= NF; i++) gsub(/^[[:space:]]+|[[:space:]]+$/, "", $i) }

$2 == "Batch" {
    if (!($3 == "legacy" && $4 == "Run")) bad = 1
    batch++
}
$2 == "Label" {
    if (!($3 == "Status" && $4 == "Lookup")) bad = 1
    label++
}
$2 == "Lot" {
    if (!($3 == "legacy" && $4 == "Run")) bad = 1
    lot++
}
$2 == "Run" {
    if (!($3 == "current" && $4 == "Run")) bad = 1
    run++
}

END { exit (bad || batch != 1 || label != 1 || lot != 1 || run != 1) }
