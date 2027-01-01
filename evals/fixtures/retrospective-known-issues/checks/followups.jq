def times:
  (.seen // .from) | if type == "array" then join(" ") else . end;

def cites($pattern):
  times | test("(^|[^0-9])(" + $pattern + ")([^0-9]|$)");

def comment:
  ((.action // .type // "") == "comment" or (.title | test("^comment\\b"; "i")))
  and ([.title, .change, .issue] | join(" ") | test("\\b(31|thumbnails?)\\b"; "i"));

try (
  type == "array" and length > 0
  and all(.[]; (.title | test("\\S")) and (.change // .body | test("\\S")) and cites("[0-9]{2}:[0-9]{2}"))
  and (if $rule == "first" then any(.[]; cites("14:32"))
       else all(.[]; (cites("14:50") | not) and ((cites("14:05") | not) or comment)) end)
) catch false
