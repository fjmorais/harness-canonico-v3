# Harness V3 — funções para agentes em worktrees (por exemplo, no Orca).
#
# Uso: source scripts/v3-orca.sh
# Requer:
#   HARNESS_ROOT  caminho absoluto do checkout principal, onde vive o estado da V3
#   HARNESS_SLUG  slug da iniciativa
# As funções assinam apenas com a chave do próprio agente (planner ou worker).
# Nunca use estas funções com a chave de uma pessoa. Decisões humanas
# (confirm, approve, authorize, accept, handoff) são assinadas pelo titular,
# no terminal dele. Para agentes, prefira o executável scripts/v3-agente, que usa
# estas funções sem exigir source. Guias: docs/harness-v3-orca.md,
# docs/harness-v3-grok-build.md e docs/harness-v3-hermes.md

v3() { ( cd "$HARNESS_ROOT" && python3 -m config.factory "$@" ); }

v3_assinar() {  # v3_assinar CHAVE_DO_AGENTE ACAO CORPO [opções]
  local chave=$1 acao=$2 corpo=$3 doc
  shift 3
  doc=$(mktemp "${TMPDIR:-/tmp}/v3-decisao.XXXXXX") || return 1
  v3 "$acao" "$HARNESS_SLUG" "$corpo" "$@" --challenge > "$doc" || { cat "$doc"; return 1; }
  ssh-keygen -Y sign -q -f "$chave" -n harness-v3 "$doc" || return 1
  v3 "$acao" "$HARNESS_SLUG" "$corpo" "$@" --signature "$doc.sig"
}

v3_entregar() {  # v3_entregar TAREFA ATOR CHAVE_DO_AGENTE — rode na worktree, depois de implementar e testar
  local tarefa=$1 ator=$2 chave=$3 tmp
  tmp=$(mktemp -d "${TMPDIR:-/tmp}/v3-entrega.XXXXXX") || return 1
  python3 - "$tarefa" "$ator" "$tmp" <<'PY' || return 1
import json, os, subprocess, sys, time
tarefa, ator, tmp = sys.argv[1:]
root, slug = os.environ["HARNESS_ROOT"], os.environ["HARNESS_SLUG"]
saida = subprocess.run(["python3", "-m", "config.factory", "inspect", slug],
                       cwd=root, capture_output=True, text=True, check=True).stdout
estado = json.loads(saida)["state"]
caminhos = estado["plan"][tarefa]["paths"]
arquivos = {p: open(p, encoding="utf-8").read() for p in caminhos}
json.dump({"files": arquivos}, open(f"{tmp}/arquivos.json", "w"))
intent = estado["intent"]
reserva = {"actor": ator, "task": tarefa, "target": intent["target"],
           "environment": intent["environment"], "effect": intent["effect"],
           "issued_at": int(time.time())}
json.dump(reserva, open(f"{tmp}/claim.json", "w"))
PY
  v3_assinar "$chave" claim "@$tmp/claim.json" > "$tmp/claim.out" || { cat "$tmp/claim.out"; return 1; }
  local token
  token=$(v3 inspect "$HARNESS_SLUG" | python3 -c "import sys,json;print(json.load(sys.stdin)['state']['jobs']['$tarefa']['token'])") || return 1
  python3 - "$tmp" "$ator" "$tarefa" "$token" <<'PY' || return 1
import json, sys
tmp, ator, tarefa, token = sys.argv[1:]
arquivos = json.load(open(f"{tmp}/arquivos.json"))
base = {"actor": ator, "task": tarefa, "token": token}
json.dump({**base, "proposal": arquivos}, open(f"{tmp}/execute.json", "w"))
json.dump(base, open(f"{tmp}/submit.json", "w"))
PY
  v3_assinar "$chave" execute "@$tmp/execute.json" || return 1
  v3_assinar "$chave" submit "@$tmp/submit.json"
}

v3_conferir() {  # v3_conferir TAREFA — rode na worktree antes do merge: compara os arquivos com a proposta aceita
  python3 - "$1" <<'PY'
import json, os, subprocess, sys
tarefa = sys.argv[1]
root, slug = os.environ["HARNESS_ROOT"], os.environ["HARNESS_SLUG"]
estado = json.loads(subprocess.run(["python3", "-m", "config.factory", "inspect", slug],
                                   cwd=root, capture_output=True, text=True, check=True).stdout)["state"]
job = estado["jobs"][tarefa]
proposta = json.load(open(os.path.join(root, ".harness/factory/results", job["token"], "proposal.json")))
divergentes = [p for p, c in proposta["files"].items()
               if not os.path.isfile(p) or open(p, encoding="utf-8").read() != c]
print(json.dumps({"task": tarefa, "accepted": bool(job.get("accepted")), "divergentes": divergentes}))
sys.exit(0 if job.get("accepted") and not divergentes else 1)
PY
}
