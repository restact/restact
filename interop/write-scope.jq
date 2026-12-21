# jq -sc -f interop/write-scope.jq results.jsonl
# Review only. The runner's exit status and the original rows are authoritative.
def scoped: .id | startswith("OPT/WSCOPE-");
def clean: .result == "PASS" and .detail == null;

if length == 0 then error("empty run") else . end
| (group_by(.id)[] | select(length > 1) | {duplicate: .[0].id}),
  (map(select(scoped)) as $w
   | {feature: "invocation-write-scope",
      counts: (reduce $w[] as $r
        ({PASS:0, FAIL:0, WARN:0, SKIP:0}; .[$r.result] += 1)),
      folded: [$w[] | select(clean) | .id]}),
  (.[] | select((scoped and clean) | not))
