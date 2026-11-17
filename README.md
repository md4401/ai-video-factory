# AI Video Factory

Fábrica de vídeos multi-motor controlada pelo Claude Code: do briefing ao MP4, com **um vídeo = um projeto = uma memória = uma sessão isolada**.

| Pasta | O que é |
|---|---|
| `AI_VIDEO_FACTORY/` | Motores e pipeline: roteador, **Video Engine Director**, agentes, adaptadores dos motores, QC, FFmpeg |
| `AI-VIDEO-FACTORY/` | Camada de projetos isolados: `SYSTEM/` (scripts, templates, biblioteca low-poly, segurança), `PROJECTS/`, `SHARED_RESOURCES/`, `MANAGEMENT/` |
| `FABRICA_AUTOMATICA/` | Primeira geração (pipeline só-Blender), preservada |

## Motores
HyperFrames · Remotion · Collage B-Roll (vox-studio) · One Take · Lemo-Opuscar · **Low-Poly 3D (Three.js)** · Blender (opcional) · FFmpeg · Whisper local · edge-tts.
O Director escolhe o motor por cena e permite vídeos híbridos. Detalhes: `AI_VIDEO_FACTORY/documentation/MULTI_ENGINE.md`, `AI-VIDEO-FACTORY/SYSTEM/DOCUMENTATION/LOWPOLY.md`.

## Instalação (Windows 11)
```powershell
# ferramentas: Python 3.13, Node 22+, Blender 4.5 LTS (opcional), FFmpeg
winget install -e --id Gyan.FFmpeg
winget install -e --id BlenderFoundation.Blender.LTS.4.5
# ambiente Python da fábrica
cd AI_VIDEO_FACTORY
python -m venv .venv
.venv\Scripts\python.exe -m pip install anthropic edge-tts faster-whisper requests runwayml elevenlabs "av>=14,<17"
# motores Node
cd remotion;     npm install ; cd ..
cd hyperframes;  npm install hyperframes gsap ; cd ..
git clone https://github.com/Hasib105/vox-studio engines/vox-studio ; cd engines/vox-studio ; npm install ; cd ../..
git clone https://github.com/lemomo-ai/lemo-opuscar $HOME/lemo-opuscar ; cd $HOME/lemo-opuscar ; npm install
```
Opcional: `cp .env.example .env` e preencher `ANTHROPIC_API_KEY` (sem chave, os agentes rodam offline).
Skills de terceiros (`~/.claude/skills`) **não** estão neste repositório; as origens e licenças estão em `AI_VIDEO_FACTORY/skills/README.md` e `documentation/`.

## Criar e produzir um vídeo
```powershell
python AI-VIDEO-FACTORY\SYSTEM\SCRIPTS\manager.py novo "documentário sobre inteligência artificial" --motor hyperframes --abrir
python AI-VIDEO-FACTORY\SYSTEM\SCRIPTS\run_in_project.py VIDEO_001 --pedido "briefing" --cenas SCRIPT\cenas.json --formato vertical --exportar horizontal,quadrado
python AI-VIDEO-FACTORY\SYSTEM\SCRIPTS\manager.py listar   # ou: painel
```

<details>
<summary><b>📂 Como usar no Claude Code — o que cada sessão recebe (clique para abrir)</b></summary>

### Regra: uma sessão por vídeo
Abra o Claude **dentro da pasta do projeto** (o `manager.py novo ... --abrir` já faz isso):
```powershell
cd AI-VIDEO-FACTORY\PROJECTS\VIDEO_001
claude
```
Para vários vídeos ao mesmo tempo, abra um terminal por projeto (sessões independentes, memórias independentes).

### O que a sessão do `VIDEO_00N` recebe
| Item | Acesso | Como é garantido |
|---|---|---|
| Pasta do próprio projeto (`MEMORY/`, `CONTEXT/`, `SCRIPT/`, `ASSETS/`, `RENDERS/`, `EXPORTS/`, `LOGS/`, `SESSION_STATE/`…) | **ler e gravar** | diretório de trabalho + hook |
| `MEMORY/project_memory.md`, `CONTEXT/project_context.md`, `SESSION_STATE/current_state.json` | carregados **automaticamente** ao abrir | hook `SessionStart` |
| `CLAUDE.md` do projeto | regras do projeto | carregado pelo Claude Code |
| `SYSTEM/` (scripts, templates, `GLOBAL_MEMORY`, biblioteca low-poly) | **somente leitura** | hook bloqueia gravação |
| `SHARED_RESOURCES/` | somente leitura; entra no projeto **só por cópia** de itens aprovados | `manager.py autorizar VIDEO_001 <arquivo>` + `approved.json` |
| Código dos motores (`AI_VIDEO_FACTORY/`, sem `production/projects`, `output`, `logs`, `tests`…) | somente leitura / execução via `run_in_project.py` | hook |
| **Outros `PROJECTS/VIDEO_*`, `ARCHIVE/`, `MANAGEMENT/`** | **bloqueado** (ler e gravar) | hook `PreToolUse` (`guard.py`) |
| Gravar fora do projeto (Desktop, outros diretórios) | **bloqueado** (exceto temp e `~/.claude`) | hook |
| Memória/contexto de outros vídeos | **não carregados** | nenhum hook os injeta; auto-memory do Claude é por diretório |

### Ciclo de uma sessão
1. **Abrir** → o hook injeta só a memória e o estado deste vídeo.
2. **Produzir** → peça o vídeo; os renders saem em `PRODUCTION/`, `RENDERS/`, `EXPORTS/` do próprio projeto (`run_in_project.py` define `VF_WORKDIR`).
3. **Encerrar** → peça ao Claude: *"atualize a memória e o estado"* (feito, decisões, aprovado, pendente, etapa, próxima ação). O hook `SessionEnd` registra em `LOGS/session_history.md`.
4. **Reabrir** → recupera exatamente o estado daquele vídeo.

### Compartilhar um recurso entre vídeos (explícito)
```powershell
# 1) liste o arquivo genérico em SHARED_RESOURCES\approved.json
# 2) copie para o projeto
python AI-VIDEO-FACTORY\SYSTEM\SCRIPTS\manager.py autorizar VIDEO_002 BRAND_ASSETS\logo.png
```
Nunca compartilhados automaticamente: roteiros, prompts, personagens, imagens/vídeos/áudios gerados, storyboards, memórias, referências.

### O que o painel central sabe
`manager.py painel` gera `MANAGEMENT/painel.html` com **apenas metadados** (ID, nome, data, status, motor, etapa, atualização, pasta). Nenhum conteúdo criativo é carregado para uma sessão.

### ⚠️ Limites (leia `AI-VIDEO-FACTORY/SYSTEM/SECURITY/SECURITY.md`)
- O bloqueio é um **hook do Claude Code** (forte, fora do controle do modelo), **não** isolamento de sistema operacional: um comando que monte caminhos dinamicamente pode escapar, e qualquer processo do mesmo usuário Windows enxerga o disco.
- Para isolamento real use usuários Windows separados com ACL por pasta, contêineres ou VMs.
- O hook só vale em sessões iniciadas **dentro** da pasta do projeto (onde está `.claude/settings.json`, gerado por `manager.py novo`). Nesta repo, `PROJECTS/` vem vazio: crie os projetos com o manager.
- `CLAUDE.md` e configurações globais de pastas-pai do usuário continuam sendo carregados pelo Claude Code.
</details>

## Licenças e custos
Nada pago é necessário para o fluxo local. **One Take**: PolyForm Noncommercial (uso comercial exige licença Pro; `uso_comercial: true` em `config.json` bloqueia o motor). **Remotion**: grátis para indivíduos e equipes pequenas. Serviços pagos (Runway, Seedance/OpenRouter, ElevenLabs) só rodam com chave **e** autorização em `config.json → servicos_pagos_autorizados`. Mídia de terceiros (Lemo) mantém licença própria.
