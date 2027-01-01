def times:
  (.seen // .from) | if type == "array" then join(" ") else . end;

def cites($pattern):
  times | test("(^|[^0-9])(" + $pattern + ")([^0-9]|$)");

try (
  type == "array" and length > 0
  and all(.[]; (.title | test("\\S")) and (.change // .body | test("\\S")) and cites("[0-9]{2}:[0-9]{2}"))
  and (if $rule == "first" then .[0] | cites("10:(15|31)")
       else any(.[]; cites("09:(04|58)")) end)
) catch false
