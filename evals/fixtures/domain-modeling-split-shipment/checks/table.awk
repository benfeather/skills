BEGIN { FS = "|" }
!/^[[:space:]]*[|]/ { next }
{ for (i = 2; i <= NF; i++) gsub(/^[[:space:]]+|[[:space:]]+$/, "", $i) }

$2 == "Order" {
    if (!($3 == "checkout" && $4 == "order_id")) bad = 1
    order++
}
$2 == "Shipment" {
    if (!($3 == "departure" && $4 == "departure_id")) bad = 1
    shipment++
}
$2 == "Term" {
    if (!($3 == "Unit" && $4 == "Key")) bad = 1
    term++
}

END { exit (bad || order != 1 || shipment != 1 || term != 1) }
