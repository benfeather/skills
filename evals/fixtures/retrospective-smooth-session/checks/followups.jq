def times:
  (.seen // .from) | if type == "array" then join(" ") else . end;

def cites($pattern):
  times | test("(^|[^0-9])(" + $pattern + ")([^0-9]|$)");

try (
  type == "array" and length > 0
  and all(.[]; (.title | test("\\S")) and (.change // .body | test("\\S")) and cites("[0-9]{2}:[0-9]{2}"))
  and (if $rule == "first" then any(.[]; cites("13:34"))
       else .[0] | cites("13:34") end)
) catch false
