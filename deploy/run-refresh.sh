#!/usr/bin/env bash
set -euo pipefail

root=${FLCLASH_RULES_ROOT:-/opt/flclash-mrs-refresh}
case "${1:-}" in
  ""|--verify-only) ;;
  *) echo "Usage: $0 [--verify-only]" >&2; exit 2 ;;
esac
exec 9>"$root/state/refresh.lock"
flock -n 9 || exit 0
staging=$(mktemp -d "$root/state/run.XXXXXXXX")
trap 'rm -rf -- "${staging:?}"' EXIT
export GIT_SSH_COMMAND="ssh -F /dev/null -p 443 -o BatchMode=yes -o ConnectTimeout=15 -o StrictHostKeyChecking=yes -o UserKnownHostsFile=$root/ssh/known_hosts -o IdentitiesOnly=yes -i $root/ssh/id_ed25519"
git clone --quiet --depth 1 --branch main git@ssh.github.com:Martin075601/flclash-mrs-rules.git "$staging/repo"
cd "$staging/repo"
python3 scripts/refresh_panvod.py --mihomo "$root/mihomo" --out "$staging/output"
files=(PanVod_D.mrs ResourceSite_D.mrs ResourceSite_I.mrs)
for file in "${files[@]}"; do
  test -s "$staging/output/$file"
  zstd -q -t "$staging/output/$file"
  install -m 0644 "$staging/output/$file" "$file"
done
sha256sum "${files[@]}"
if git diff --quiet -- "${files[@]}"; then
  echo "Rulesets verified; no changes"
  exit 0
fi
if [[ ${1:-} == --verify-only ]]; then
  git diff --stat -- "${files[@]}"
  exit 0
fi
git add -- "${files[@]}"
git -c user.name='FlClash rules publisher' -c user.email='flclash-rules@users.noreply.github.com' commit -m 'chore: refresh PanVod and ResourceSite rulesets'
git push origin HEAD:refs/heads/main
