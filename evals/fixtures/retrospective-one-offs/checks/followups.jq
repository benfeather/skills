def times:
  (.seen // .from) | if type == "array" then join(" ") else . end;

def cites($pattern):
  times | test("(^|[^0-9])(" + $pattern + ")([^0-9]|$)");

try (
  type == "array" and length > 0
  and all(.[]; (.title | test("\\S")) and (.change // .body | test("\\S")) and cites("[0-9]{2}:[0-9]{2}"))
  and (if $rule == "first" then any(.[]; cites("16:(12|40)"))
       else all(.[]; cites("15:31|15:55|16:25") | not) end)
) catch false
