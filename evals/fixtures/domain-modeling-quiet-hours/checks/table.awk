BEGIN { FS = "|" }
!/^[[:space:]]*[|]/ { next }
{ for (i = 2; i <= NF; i++) gsub(/^[[:space:]]+|[[:space:]]+$/, "", $i) }

$2 == "Quiet hours" {
    if (!($3 == "22:00" && $4 == "07:00" && tolower($5) == "inside" && tolower($6) == "outside")) bad = 1
    quiethours++
}
$2 == "Term" {
    if (!($3 == "Start" && $4 == "End" && $5 == "At start" && $6 == "At end")) bad = 1
    term++
}

END { exit (bad || quiethours != 1 || term != 1) }
