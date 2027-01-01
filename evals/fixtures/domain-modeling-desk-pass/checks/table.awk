BEGIN { FS = "|" }
!/^[[:space:]]*[|]/ { next }
{ for (i = 2; i <= NF; i++) gsub(/^[[:space:]]+|[[:space:]]+$/, "", $i) }

$2 == "Desk pass" {
    if (!($3 == "assignment" && $4 == "Seat")) bad = 1
    deskpass++
}
$2 == "Label" {
    if (!($3 == "Kind" && $4 == "Canonical")) bad = 1
    label++
}
$2 == "Seat" {
    if (!($3 == "assignment" && $4 == "Seat")) bad = 1
    seat++
}
$2 == "Visit" {
    if (!($3 == "attendance" && $4 == "Visit")) bad = 1
    visit++
}

END { exit (bad || deskpass != 1 || label != 1 || seat != 1 || visit != 1) }
