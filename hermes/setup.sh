#!/usr/bin/env bash
# Prepara/atualiza o Hermes do CareerOps: um contêiner (careerops-ai) com dois perfis.
#   data/                 perfil default (texto)  ← config.yaml
#   data/profiles/agent/  perfil agent (formulários, ferramentas da bridge) ← config.agent.yaml
# Copia config + SOUL e cria o .env de cada perfil na primeira vez. Segredos: CAREEROPS_BRIDGE_TOKEN do runner.env,
# OPENROUTER_API_KEY do Lolo (fallback), API_SERVER_KEY gerada (cada perfil tem a sua). Login da Nous por perfil, um de
# cada vez (polling de 10 s: o de 1 s bloqueia o IP de casa):
#   ./setup.sh login          (perfil default)   |   ./setup.sh login agent
set -euo pipefail
cd "$(dirname "$0")"
C=careerops-ai
if [ "${1:-}" = "login" ]; then
  prof=${2:-default}
  exec docker exec -it -u hermes -e PYTHONPATH=/opt/hermes:/opt/hermes/.venv/lib/python3.14/site-packages "$C" \
    /opt/hermes/.venv/bin/python -c "import site,sys; site.addsitedir('/opt/hermes/.venv/lib/python3.14/site-packages'); import hermes_cli.auth_constants as c; c.DEVICE_AUTH_POLL_INTERVAL_CAP_SECONDS = 10; sys.argv = ['hermes', '-p', '$prof', 'auth', 'add', 'nous', '--type', 'oauth', '--no-browser']; from hermes_cli.main import main; main()"
fi
RUNNER_ENV=${CAREEROPS_RUNNER_ENV:-$HOME/.config/careerops/runner.env}
get() { grep -E "^$1=" "$2" | tail -1 | cut -d= -f2-; }
if [ ! -d data/profiles/agent ] && docker inspect "$C" >/dev/null 2>&1; then
  # o perfil precisa do marcador de identidade que só o `profile create` grava
  docker exec -u hermes "$C" hermes profile create agent --isolated-auth --no-alias --no-skills \
    --description "Agente de formulários do CareerOps (ferramentas da bridge)"
fi
for pair in "data:config.yaml" "data/profiles/agent:config.agent.yaml"; do
  dir=${pair%%:*}; cfg=${pair#*:}
  mkdir -p "$dir"
  cp "$cfg" "$dir/config.yaml"
  cp SOUL.md "$dir/SOUL.md"
  if [ ! -f "$dir/.env" ] || ! grep -q '^API_SERVER_KEY=' "$dir/.env"; then
    ( umask 077
      { echo "API_SERVER_HOST=0.0.0.0"
        echo "API_SERVER_KEY=$(python3 -c 'import secrets;print(secrets.token_urlsafe(32))')"
        echo "CAREEROPS_BRIDGE_TOKEN=$(get CAREEROPS_BRIDGE_TOKEN "$RUNNER_ENV")"
        echo "OPENROUTER_API_KEY=$(get OPENROUTER_API_KEY "$HOME/lolo-bot/data/.env")"
      } >> "$dir/.env" )
    echo "$dir/.env criado: falta o login da Nous (./setup.sh login${dir#data}" | sed 's#/profiles/# #; s#$#)#'
  fi
done
