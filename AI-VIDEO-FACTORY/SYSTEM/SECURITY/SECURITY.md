# Isolamento — o que é real e o que não é

| Camada | Mecanismo | Força |
|---|---|---|
| Diretório de trabalho | `manager.py abrir` inicia `claude` com cwd = pasta do projeto | organização + memória automática do Claude Code é por diretório |
| Contexto | `CLAUDE.md` do projeto + hook SessionStart injeta só a memória/estado do projeto | lógico (instrução) |
| **Controle de acesso** | hook PreToolUse (`guard.py`) bloqueia Read/Write/Edit/Glob/Grep/Bash/PowerShell que toquem outro projeto, ARCHIVE, MANAGEMENT ou gravem fora do projeto | **aplicado pelo Claude Code, fora do controle do modelo** |
| Renders | `run_in_project.py` define `VF_WORKDIR`: jobs, saídas e logs ficam no projeto | funcional |
| Compartilhamento | só cópia de itens listados em `SHARED_RESOURCES/approved.json` via `manager.py autorizar` | explícito |

## Limitações (sem promessa de isolamento absoluto)
- O hook inspeciona caminhos nos comandos Bash/PowerShell por padrões; um comando que **monte** o caminho dinamicamente (variáveis, base64, script externo) pode escapar.
- Qualquer processo do **mesmo usuário Windows** tem acesso de disco a tudo. Isolamento de sistema operacional exigiria usuários Windows distintos com ACL por projeto, containers ou VMs — não implementado (custo/complexidade); recomendado se houver dados realmente sensíveis.
- Os `CLAUDE.md` de pastas-pai (ex.: `C:\Users\mdini\CLAUDE.md`) e a configuração global do usuário continuam sendo carregados pelo Claude Code; por isso não há conteúdo criativo em nenhuma pasta-pai.
- O hook só vale em sessões iniciadas dentro da pasta do projeto (onde está `.claude/settings.json`).
