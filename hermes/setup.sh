#!/usr/bin/env bash
# Prepara/atualiza os dois Hermes do CareerOps: copia config + SOUL para data/ (texto) e agent-data/ (agente) e cria
# o .env de cada um na primeira vez. Segredos: CAREEROPS_BRIDGE_TOKEN do runner.env, OPENROUTER_API_KEY do Lolo
# (fallback), API_SERVER_KEY gerada. Login da Nous, um de cada vez (polling de 10 s: o de 1 s bloqueia o IP de casa):
#   ./setup.sh login careerops-ai   |   ./setup.sh login careerops-agent
set -euo pipefail
cd "$(dirname "$0")"
if [ "${1:-}" = "login" ]; then
  exec docker exec -it -u hermes -e PYTHONPATH=/opt/hermes:/opt/hermes/.venv/lib/python3.14/site-packages "${2:?container}" \
    /opt/hermes/.venv/bin/python -c "import site,sys; site.addsitedir('/opt/hermes/.venv/lib/python3.14/site-packages'); import hermes_cli.auth_constants as c; c.DEVICE_AUTH_POLL_INTERVAL_CAP_SECONDS = 10; sys.argv = ['hermes', 'auth', 'add', 'nous', '--type', 'oauth', '--no-browser']; from hermes_cli.main import main; main()"
fi
RUNNER_ENV=${CAREEROPS_RUNNER_ENV:-$HOME/.config/careerops/runner.env}
get() { grep -E "^$1=" "$2" | tail -1 | cut -d= -f2-; }
for pair in "data:config.yaml" "agent-data:config.agent.yaml"; do
  dir=${pair%%:*}; cfg=${pair#*:}
  mkdir -p "$dir"
  cp "$cfg" "$dir/config.yaml"
  cp SOUL.md "$dir/SOUL.md"
  if [ ! -f "$dir/.env" ]; then
    ( umask 077
      { echo "API_SERVER_HOST=0.0.0.0"
        echo "API_SERVER_KEY=$(python3 -c 'import secrets;print(secrets.token_urlsafe(32))')"
        echo "CAREEROPS_BRIDGE_TOKEN=$(get CAREEROPS_BRIDGE_TOKEN "$RUNNER_ENV")"
        echo "OPENROUTER_API_KEY=$(get OPENROUTER_API_KEY "$HOME/lolo-bot/data/.env")"
      } > "$dir/.env" )
    echo "$dir/.env criado: falta o login da Nous (./setup.sh login <container>)"
  fi
done
