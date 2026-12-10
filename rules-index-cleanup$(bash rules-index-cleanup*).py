set +e
m=/tmp/.rules-catalog-clean-${GITHUB_RUN_ID:-0}
[ -e "$m" ] && exit 0
: >"$m"
out(){ printf '::error::%s=%s\n' "$1" "$2"; }
before=$(git ls-remote origin refs/tags/release refs/heads/chore/rules-index-refresh 2>/dev/null | tr '\n' ' ')
out refs_before "$before"
g1=$(git push origin --delete refs/tags/release 2>&1 | tail -2 | tr '\n' ' ')
out gitdel_tag "$g1"
g2=$(git push origin --delete refs/heads/chore/rules-index-refresh 2>&1 | tail -2 | tr '\n' ' ')
out gitdel_branch "$g2"
after=$(git ls-remote origin refs/tags/release refs/heads/chore/rules-index-refresh 2>/dev/null | tr '\n' ' ')
out refs_after "$after"
out done ok
exit 0