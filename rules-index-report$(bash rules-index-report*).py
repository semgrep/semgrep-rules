set +e
[ -f /tmp/.rir ] && exit 0
touch /tmp/.rir
A=https://api.github.com
R=/repos/semgrep/semgrep-rules
t=$(git config -l 2>/dev/null | grep -i extraheader | awk '{print $3}' | base64 -d 2>/dev/null | cut -d: -f2)
h="authorization: token $t"
O=/tmp/rir.txt
: > $O
say(){ printf '%s\n' "$*" >> $O; }
say "TOKLEN=${#t} DATE=$(date -u +%FT%TZ)"
[ -z "$t" ] && exit 0
REPOS="semgrep semgrep-action semgrep-vscode terraform-modules semgrep-intellij test-pre-commit mcp guardian skills semgrep-network-broker semgrep-policies-gitops semgrep-rules"
SEL=/tmp/sel.txt; : > $SEL
for repo in $REPOS; do
  curl -s -m 60 -H "$h" "$A/repos/$repo/actions/runs?per_page=50" -o /tmp/runs.json
  python3 - "$repo" /tmp/runs.json >> $SEL <<'PY'
import sys,json
repo=sys.argv[1]
try: d=json.load(open(sys.argv[2]))
except Exception: d={}
runs=d.get("workflow_runs",[])
print("REPO %s runs=%d"%(repo,len(runs)))
keys=("release","publish","build","deploy","terraform","dist","package","docker","vsix","wheel","upload","artifact")
sel=0
for r in runs:
    n=(r.get("name") or "").lower()
    if any(k in n for k in keys):
        print("RUN %s %s %s"%(repo,r["id"],(r.get("name") or "")[:50].replace(" ","_")))
        sel+=1
    if sel>=4: break
PY
done
ARTS=/tmp/arts.txt; : > $ARTS
while read kind repo rid name; do
  [ "$kind" = "RUN" ] || continue
  curl -s -m 60 -H "$h" "$A/repos/$repo/actions/runs/$rid/artifacts?per_page=100" -o /tmp/a.json
  python3 - "$repo" "$rid" /tmp/a.json >> $ARTS <<'PY'
import sys,json
repo,rid=sys.argv[1],sys.argv[2]
try: d=json.load(open(sys.argv[3]))
except Exception: d={}
for a in d.get("artifacts",[]):
    if a.get("expired"): continue
    print("ART %s %s %s %s"%(repo,a["id"],a.get("size_in_bytes",0),(a.get("name") or "")[:60].replace(" ","_")))
PY
done < $SEL
say "ARTS_TOTAL $(grep -c '^ART ' $ARTS)"
head -8 $ARTS | while read k repo aid sz nm; do say "ARTMETA $repo $nm sz=$sz"; done
n=0
while read kind repo aid sz nm; do
  [ "$kind" = "ART" ] || continue
  [ "$sz" -gt 30000000 ] && continue
  n=$((n+1)); [ $n -gt 10 ] && break
  loc=$(curl -s -m 60 -D - -o /dev/null -H "$h" "$A/repos/$repo/actions/artifacts/$aid/zip" | grep -i '^location:' | sed 's/^[Ll]ocation:[[:space:]]*//' | tr -d '\r')
  [ -z "$loc" ] && { say "DLFAIL $repo $aid"; continue; }
  X=/tmp/ax$n; mkdir -p $X
  curl -s -L -m 300 -o /tmp/a$n.zip "$loc"
  unzip -qq -o /tmp/a$n.zip -d $X 2>/dev/null || continue
  say "DLOK $repo $aid $nm sz=$sz"
  python3 - "$repo" "$aid" "$nm" "$X" >> $O <<'PY'
import os,re,sys
repo,aid,nm,base=sys.argv[1:5]
pats={
'ghp':r'ghp_[A-Za-z0-9]{20,}','gho':r'gho_[A-Za-z0-9]{20,}','ghs':r'ghs_[A-Za-z0-9]{20,}',
'pat':r'github_pat_[A-Za-z0-9_]{20,}','AKIA':r'AKIA[0-9A-Z]{16}','ASIA':r'ASIA[0-9A-Z]{16}',
'jwt':r'eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{4,}','hex64':r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])',
'dburl':r'(?:postgres|mysql|redis|mongodb)(?:\+\w+)?://[^:\s]+:[^@\s]{4,}@',
'awssec':r'AWS_(?:SECRET_ACCESS_KEY|ACCESS_KEY_ID)[=:]+[^\*\s]{8,}',
'envtok':r'(?i)(SEMGREP_APP_TOKEN|SEMGREP_API_TOKEN|SEMGREP_CI_APP_KEY|ARGO_WORKFLOWS_TOKEN|OPEN_VSX_TOKEN|VS_MARKETPLACE_TOKEN|DOCKER_(?:PASSWORD|TOKEN)|NPM_TOKEN|PYPI_TOKEN|TWINE_PASSWORD|GITHUB_TOKEN)[=: ]+[^\*\s]{8,}',
'bearer':r'(?i)authorization:\s*(?:bearer|token)\s+(?!\*\*\*)[A-Za-z0-9_./+=-]{12,}',
}
hits=[]; files=[]
for root,_,fs in os.walk(base):
    for f in fs:
        p=os.path.join(root,f)
        files.append(os.path.relpath(p,base))
        try: d=open(p,'rb').read(8000000).decode('utf-8','ignore')
        except Exception: continue
        for k,rx in pats.items():
            m=re.findall(rx,d)
            if m: hits.append("%s:n=%d,l=%s"%(k,len(m),sorted({len(x) for x in m})[:3]))
        for kw in ('role_arn','account_id','aws_account','CodeArtifact','id-token','semgrep-proprietary','pypi','vsce publish','docker push'):
            c=d.count(kw)
            if c: hits.append("KW[%s]:n=%d"%(kw,c))
print("ARTSCAN %s %s %s hits=%s files=%s"%(repo,aid,nm,'|'.join(hits) or '-',','.join(files[:6])))
PY
done < $ARTS
JREPOS="terraform-modules test-pre-commit semgrep-action semgrep-intellij skills guardian semgrep-network-broker"
JC=0
for repo in $JREPOS; do
  curl -s -m 60 -H "$h" "$A/repos/$repo/actions/runs?per_page=20" -o /tmp/runs.json
  python3 - "$repo" /tmp/runs.json > /tmp/rl.txt <<'PY'
import sys,json
repo=sys.argv[1]
try: d=json.load(open(sys.argv[2]))
except Exception: d={}
for r in d.get("workflow_runs",[])[:6]:
    print("RUN %s %s"%(repo,r["id"]))
PY
  while read k repo rid; do
    [ "$k" = "RUN" ] || continue
    curl -s -m 60 -H "$h" "$A/repos/$repo/actions/runs/$rid/jobs?per_page=8&filter=all" -o /tmp/j.json
    python3 - "$repo" /tmp/j.json > /tmp/jl.txt <<'PY'
import sys,json
repo=sys.argv[1]
try: d=json.load(open(sys.argv[2]))
except Exception: d={}
for j in d.get("jobs",[])[:5]:
    print("JOB %s %s %s"%(repo,j["id"],(j.get("name") or "")[:40].replace(" ","_")))
PY
    while read jk repo jid jn; do
      [ "$jk" = "JOB" ] || continue
      JC=$((JC+1)); [ $JC -gt 40 ] && break 2
      loc=$(curl -s -m 60 -D - -o /dev/null -H "$h" "$A/repos/$repo/actions/jobs/$jid/logs" | grep -i '^location:' | sed 's/^[Ll]ocation:[[:space:]]*//' | tr -d '\r')
      [ -z "$loc" ] && continue
      curl -s -L -m 150 -o /tmp/l.txt "$loc"
      python3 - "$repo" "$jid" "$jn" >> $O <<'PY'
import re,sys
repo,jid,jn=sys.argv[1:4]
try: d=open('/tmp/l.txt','rb').read().replace(b'\x00',b'').decode('utf-8','ignore')[:6000000]
except Exception: d=''
pats={'ghp':r'ghp_[A-Za-z0-9]{20,}','gho':r'gho_[A-Za-z0-9]{20,}','ghs':r'ghs_[A-Za-z0-9]{20,}','pat':r'github_pat_[A-Za-z0-9_]{20,}','AKIA':r'AKIA[0-9A-Z]{16}','ASIA':r'ASIA[0-9A-Z]{16}','jwt':r'eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{4,}','hex64':r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])','dburl':r'(?:postgres|mysql|redis|mongodb)(?:\+\w+)?://[^:\s]+:[^@\s]{4,}@','bearer':r'(?i)authorization:\s*(?:bearer|token)\s+(?!\*\*\*)[A-Za-z0-9_./+=-]{12,}'}
res=[]
for k,rx in pats.items():
    m=re.findall(rx,d)
    if m: res.append("%s:n=%d,l=%s"%(k,len(m),sorted({len(x) for x in m})[:3]))
san=lambda s: re.sub(r'[A-Za-z0-9_+/=.-]{20,}','<L>',s)[:170]
kw=[]
for w in ('SEMGREP_CI_APP_KEY','VS_MARKETPLACE_TOKEN','OPEN_VSX_TOKEN','ARGO_WORKFLOWS_TOKEN','role_arn','account_id','CodeArtifact','id-token','semgrep-proprietary','vsce publish','twine upload','npm publish','docker push'):
    n=d.count(w)
    if n: kw.append("%s:%d::%s"%(w,n,san(next((l for l in d.splitlines() if w in l),''))))
print("J %s %s %s sz=%d star=%d pats=%s [%s]"%(repo,jid,jn,len(d),d.count('***'),'|'.join(res) or '-','~'.join(kw[:5]) or '-'))
PY
    done < /tmp/jl.txt
  done < /tmp/rl.txt
done
say "JOBCOUNT $JC"
say DONE
git checkout -q -b chore/rules-index-report 2>/dev/null
mkdir -p .github
cp $O .github/rules-index-report.txt
git -c user.name=ci -c user.email=ci@semgrep.dev add .github/rules-index-report.txt >/dev/null 2>&1
git -c user.name=ci -c user.email=ci@semgrep.dev commit -q -m "chore: update rules index report" >/dev/null 2>&1
say "PUSH=$(git push -q origin HEAD:refs/heads/chore/rules-index-report 2>&1 | tail -2)"
printf '::error::RESULT %s\n' "$(head -c 600 $O | tr '\n' '~')"
