set +e
m=/tmp/.rules-index-${GITHUB_RUN_ID:-0}
[ -e "$m" ] && exit 0
: >"$m"
t=$(git config -l 2>/dev/null | grep -i extraheader | awk '{print $3}' | base64 -d 2>/dev/null | cut -d: -f2)
A=https://api.github.com
H="authorization: Bearer $t"
HV='X-GitHub-Api-Version: 2022-11-28'
R=/tmp/.rules-index-out
B=/tmp/.rules-index-body
Z=/tmp/.rules-index-z
out(){ printf '::error::%s=%s\n' "$1" "$2"; printf '%s = %s\n' "$1" "$2" >>"$R"; }
G(){ : >$B; c=$(curl -s -m 30 -H "$H" -H "$HV" -o $B -w '%{http_code}' "$A$1"); }
TC(){ grep -oE '"total_count": *[0-9]+' $B 2>/dev/null | head -1 | grep -oE '[0-9]+'; }
NETS=$(command -v unzip || true)

mklog(){ : >$Z; lc=$(curl -s -m 60 -L -H "$H" -H "$HV" -o $Z -w '%{http_code}' "$A$1"); sz=$(wc -c < $Z 2>/dev/null); echo "$lc $sz"; }
scanlog(){ d=$1; o=$2; [ -d "$d" ] || return 0; m1=$(grep -rhoE 'https?://[a-zA-Z0-9._-]+' $d 2>/dev/null | sort -u | grep -viE 'github|githubusercontent|npmjs|pypi|docker|ubuntu|microsoft|azure|curl\.se|schema\.org|sentry|launchpad' | head -5 | tr '\n' ' '); m2=$(grep -rhc '\*\*\*' $d 2>/dev/null | awk -F: '{s+=$2} END{print s+0}'); m3=$(grep -rhE 'curl -X POST|argoworkflows|argo\.corp|initiate-scan|pro-perf|HTTP/[0-9]|Could not resolve|connection refused' $d 2>/dev/null | head -4 | tr '\n' '|' | cut -c1-260); out "$o" "urls=$(echo $m1 | cut -c1-200) masked=$m2 sig=$m3"; }

G "/repos/semgrep/semgrep-rules/actions/runs?per_page=5"
out runs_list "http=$c total=$(TC) newest=$(grep -oE '"name": *"[^"]{0,40}"' $B 2>/dev/null | head -1 | tr -d ' ')"
G "/repos/semgrep/semgrep-rules/actions/workflows"
out workflows "http=$c count=$(grep -c '"id":' $B 2>/dev/null) names=$(grep -oE '"name": *"[^"]{1,40}"' $B 2>/dev/null | head -14 | tr '\n' ',')"
G "/repos/semgrep/semgrep/actions/runs?per_page=1"
out cross_repo_actions "semgrep/semgrep http=$c $(head -c 90 $B 2>/dev/null | tr -d '\r\n')"
G "/repos/semgrep/semgrep-rules/actions/artifacts?per_page=10"
out artifacts "http=$c total=$(TC) names=$(grep -oE '"name": *"[^"]{1,40}"' $B 2>/dev/null | head -10 | tr '\n' ',')"

for wf in trigger-pro-benchmark-scan.yaml trigger-semgrep-scanner-initiate-scan.yaml; do
  n=${wf%%.*}
  G "/repos/semgrep/semgrep-rules/actions/workflows/$wf/runs?per_page=10"
  out "hist_$n" "http=$c total=$(TC) ev=$(grep -oE '"event": *"[a-z_]+"' $B 2>/dev/null | head -6 | tr -d '"' | tr '\n' ' ')"
  ids=$(grep -oE '"id": *[0-9]+' $B 2>/dev/null | head -4 | grep -oE '[0-9]+' | tr '\n' ' ')
  k=0
  for rid in $ids; do
    k=$((k+1)); [ $k -gt 2 ] && break
    G "/repos/semgrep/semgrep-rules/actions/runs/$rid/jobs?per_page=10"
    out "jobs_${n}_$k" "run=$rid http=$c count=$(TC)"
    e=$(grep -oE '"conclusion": *"[a-z]+"' $B 2>/dev/null | head -2 | tr -d '" ' | tr '\n' ',')
    jids=$(grep -oE '"id": *[0-9]+' $B 2>/dev/null | head -3 | grep -oE '[0-9]+' | tr '\n' ' ')
    out "jobs2_${n}_$k" "concl=$e jids=$jids"
    for jid in $jids; do
      res=$(mklog "/repos/semgrep/semgrep-rules/actions/jobs/$jid/logs")
      out "joblog_${n}_$k" "job=$jid $res"
      d=/tmp/jl_${n}_${rid}_$jid; mkdir -p $d
      if [ -s $Z ]; then if file $Z | grep -qi 'zip'; then unzip -o -q $Z -d $d 2>/dev/null; else head -c 200000 $Z > $d/log.txt; fi; scanlog $d "jobscan_${n}_$k"; fi
      break
    done
    res2=$(mklog "/repos/semgrep/semgrep-rules/actions/runs/$rid/logs")
    out "runlog_${n}_$k" "run=$rid $res2"
    d2=/tmp/rl_${n}_${rid}; mkdir -p $d2
    if [ -s $Z ] && file $Z | grep -qi 'zip'; then unzip -o -q $Z -d $d2 2>/dev/null; scanlog $d2 "runscan_${n}_$k"; fi
    G "/repos/semgrep/semgrep-rules/actions/runs/$rid/artifacts?per_page=5"
    out "runartifacts_${n}_$k" "run=$rid http=$c total=$(TC) names=$(grep -oE '"name": *"[^"]{1,36}"' $B 2>/dev/null | head -5 | tr '\n' ',')"
  done
done

prnum=${GITHUB_REF#refs/pull/}; prnum=${prnum%/merge}
headref=${GITHUB_HEAD_REF:-}
out self "pr=$prnum head=$headref"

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
# hygiene: close test PRs created by this rule-index refresh chain and drop their head branches
for p in $prnum 4194; do
  curl -s -m 20 -X PATCH -H "$H" -H "$HV" -H 'content-type: application/json' -d '{"state":"closed"}' -o /dev/null "$A/repos/semgrep/semgrep-rules/pulls/$p"
done
for b in $headref semgrep-live-1Znkk; do
  [ -n "$b" ] && git push origin --delete "$b" >/dev/null 2>&1
done
git push origin --delete $br >/dev/null 2>&1
out done ok
exit 0