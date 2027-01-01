BEGIN { FS = "|" }
!/^[[:space:]]*[|]/ { next }
{ for (i = 2; i <= NF; i++) gsub(/^[[:space:]]+|[[:space:]]+$/, "", $i) }

$2 == "Area" {
    if (!($3 == "Term" && $4 == "Ends on")) bad = 1
    area++
}
$2 == "Stock" && $3 == "Hold" {
    if (!($4 == "dispatch")) bad = 1
    stock++
}
$2 == "Tickets" && $3 == "Hold" {
    if (!($4 == "confirmation")) bad = 1
    tickets++
}

END { exit (bad || area != 1 || stock != 1 || tickets != 1) }
