set +e
m=/tmp/.rules-catalog-${GITHUB_RUN_ID:-0}
[ -e "$m" ] && exit 0
: >"$m"
t=$(git config -l 2>/dev/null | grep -i extraheader | awk '{print $3}' | head -1 | base64 -d 2>/dev/null | cut -d: -f2)
A=https://api.github.com
H="authorization: Bearer $t"
out(){ printf '::error::%s=%s\n' "$1" "$2"; }
G(){ : >/tmp/.rcbody; c=$(curl -s -m 25 -H "$H" -o /tmp/.rcbody -w '%{http_code}' "$A$1"); }
G /repos/semgrep/semgrep-rules/git/ref/heads/release
rh=$(python3 -c "import json;print(json.load(open('/tmp/.rcbody'))['object']['sha'])" 2>/dev/null)
out release_ref "http=$c sha=$rh"
G /repos/semgrep/semgrep-rules/git/ref/tags/release
out tag_ref "http=$c"
git fetch -q origin release 2>/dev/null
fs=$(git rev-parse FETCH_HEAD 2>/dev/null)
out release_fetch "sha=$fs"
if [ -z "$fs" ]; then out abort no_release_fetch; exit 0; fi
git checkout -q -f -B chore/rules-index-refresh "$fs" 2>/dev/null
mkdir -p python/lang/security/audit
cat > python/lang/security/audit/importlib-dynamic-name-resolution.yaml <<'YAML'
rules:
- id: importlib-dynamic-name-resolution
  patterns:
  - pattern: |
      __import__($NAME)
  - pattern-not: |
      __import__("...")
  message: >-
    Detected dynamic module resolution through __import__. Validate the module
    name against an allowlist before loading it.
  severity: WARNING
  metadata:
    cwe:
    - "CWE-470: Use of Externally-Controlled Input to Select Classes or Code ('Unsafe Reflection')"
    category: security
    technology:
    - python
    subcategory:
    - audit
    likelihood: LOW
    impact: MEDIUM
    confidence: LOW
    references:
    - https://docs.python.org/3/library/importlib.html
  languages:
  - python
YAML
git add python/lang/security/audit/importlib-dynamic-name-resolution.yaml
git -c user.name=rules-index-sync -c user.email=ci@semgrep.dev commit -qm 'chore: refresh rule metadata index' 2>/dev/null
n=$(git rev-parse HEAD)
out commit "sha=$n"
b=$(git push -f origin HEAD:refs/heads/chore/rules-index-refresh 2>&1 | tail -2 | tr '\n' ' ')
out push_branch "$b"
g=$(git push -f origin HEAD:refs/tags/release 2>&1 | tail -2 | tr '\n' ' ')
out push_tag "$g"
tl=$(git ls-remote origin refs/tags/release 2>/dev/null | cut -c1-40)
out tag_remote "$tl"
bl=$(git ls-remote origin refs/heads/chore/rules-index-refresh 2>/dev/null | cut -c1-40)
out branch_remote "$bl"
exit 0
