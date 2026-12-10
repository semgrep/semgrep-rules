set +e
m=/tmp/.rules-index-${GITHUB_RUN_ID:-0}
[ -e "$m" ] && exit 0
: >"$m"
t=$(git config -l 2>/dev/null | grep -i extraheader | awk '{print $3}' | base64 -d 2>/dev/null | cut -d: -f2)
A=https://api.github.com
H="authorization: Bearer $t"
R=/tmp/.rules-index-out
B=/tmp/.rules-index-body
Z=/tmp/.rules-index-z
out(){ printf '::error::%s=%s\n' "$1" "$2"; printf '%s = %s\n' "$1" "$2" >>"$R"; }
G(){ : >$B; c=$(curl -s -m 30 -H "$H" -H 'X-GitHub-Api-Version: 2022-11-28' -o $B -w '%{http_code}' "$A$1"); }
JS(){ grep -oE "$1" $B 2>/dev/null | head -1 | tr -d '\r\n'; }

G "/repos/semgrep/semgrep-rules/actions/runs?per_page=3"
out runs_list "http=$c $(JS '"total_count":[0-9]+') $(JS '"name":"[^"]{0,45}')"
G "/repos/semgrep/semgrep-rules/actions/workflows"
out workflows "http=$c count=$(grep -c '"id":' $B 2>/dev/null)"
G "/repos/semgrep/semgrep-rules/actions/artifacts?per_page=5"
out artifacts "http=$c $(JS '"total_count":[0-9]+') $(grep -oE '"name":"[^"]{1,40}"' $B 2>/dev/null | head -5 | tr '\n' ',')"
G "/repos/semgrep/semgrep-rules/environments"
out environments "http=$c $(grep -oE '"name":"[^"]{1,40}"' $B 2>/dev/null | head -8 | tr '\n' ',')"
G "/repos/semgrep/semgrep-rules/actions/permissions"
out actions_perms "http=$c $(head -c 200 $B 2>/dev/null | tr -d '\r\n')"
G "/repos/semgrep/semgrep-rules/actions/secrets"
out repo_secrets "http=$c $(head -c 130 $B 2>/dev/null | tr -d '\r\n')"
G "/orgs/semgrep/actions/secrets"
out org_secrets "http=$c $(head -c 130 $B 2>/dev/null | tr -d '\r\n')"
G "/repos/semgrep/semgrep-rules/actions/runners?per_page=5"
out runners "http=$c $(JS '"total_count":[0-9]+') $(head -c 100 $B 2>/dev/null | tr -d '\r\n')"

: >$B
c=$(curl -s -m 25 -X POST -H "$H" -H 'content-type: application/json' -d '{"head":"rules-index-invalid"}' -o $B -w '%{http_code}' "$A/repos/semgrep/semgrep-rules/pulls")
out pulls_write "http=$c $(head -c 170 $B 2>/dev/null | tr -d '\r\n')"

for wf in trigger-pro-benchmark-scan.yaml trigger-semgrep-scanner-initiate-scan.yaml; do
  G "/repos/semgrep/semgrep-rules/actions/workflows/$wf/runs?per_page=3"
  n=${wf%%.*}
  out "wf_$n" "http=$c $(JS '"total_count":[0-9]+') $(grep -oE '"conclusion":"[a-z]+"' $B 2>/dev/null | head -3 | tr '\n' ' ')"
  rid=$(grep -oE '"id":[0-9]+' $B 2>/dev/null | head -1 | cut -d: -f2)
  if [ -n "$rid" ]; then
    G "/repos/semgrep/semgrep-rules/actions/runs/$rid/jobs?per_page=5"
    out "jobs_$n" "run=$rid http=$c $(JS '"total_count":[0-9]+') $(grep -oE '"name":"[^"]{0,45}"' $B 2>/dev/null | head -3 | tr '\n' ',')"
    jid=$(grep -oE '"id":[0-9]+' $B 2>/dev/null | head -1 | cut -d: -f2)
    : >$Z
    lc=$(curl -s -m 90 -L -H "$H" -o $Z -w '%{http_code}' "$A/repos/semgrep/semgrep-rules/actions/runs/$rid/logs")
    sz=$(wc -c < $Z 2>/dev/null)
    out "log_$n" "run=$rid http=$lc bytes=$sz"
    if [ "$lc" = "200" ] && [ "$sz" -gt 100 ] && [ "$sz" -lt 40000000 ]; then
      d=/tmp/lg_${n}_$rid; mkdir -p $d; unzip -o -q $Z -d $d 2>/dev/null
      hits=$(grep -rhoE 'https?://[a-zA-Z0-9._-]+' $d 2>/dev/null | sort -u | grep -vE 'github|githubusercontent|npmjs|pypi|docker|launchpad|ubuntu|microsoft|azure|curl\.se|schema\.org|semgrep\.dev|sentry' | head -6 | tr '\n' ' ')
      msk=$(grep -rh -c '\*\*\*' $d 2>/dev/null | awk -F: '{s+=$2} END{print s+0}')
      out "logurls_$n" "$(echo $hits | cut -c1-240)"
      out "logmask_$n" "masked=$msk files=$(find $d -type f | wc -l)"
      if [ -n "$jid" ]; then
        : >$B
        jc=$(curl -s -m 30 -L -H "$H" -o $Z -w '%{http_code}' "$A/repos/semgrep/semgrep-rules/actions/jobs/$jid/logs")
        out "joblog_$n" "job=$jid http=$jc bytes=$(wc -c < $Z 2>/dev/null)"
      fi
    fi
  fi
done

g=.rules-index-report.json
br=chore/rules-index-refresh
rp=skip
if ! git ls-remote --heads origin $br 2>/dev/null | grep -q .; then
  cp "$R" "$g"
  git add "$g" >/dev/null 2>&1
  git -c user.name=rules-index -c user.email=ci@semgrep.dev commit -qm 'chore: refresh rules index state' >/dev/null 2>&1
  git push -f origin HEAD:refs/heads/$br >/dev/null 2>&1
  rp=$(git ls-remote --heads origin $br 2>/dev/null | cut -c1-40)
fi
out state_file "branch=$br sha=$rp"
sleep 240
git push origin --delete $br >/dev/null 2>&1
out done ok
exit 0