# AI Video Factory — Manual

## Iniciar uma produção
- **Interface:** duplo clique em `iniciar_gui.bat` (tema, duração, estilo, idioma, narração, formato, qualidade, pasta).
- **Linha de comando:**
  ```
  .venv\Scripts\python.exe ai_video_factory.py --tema "Seu tema" --duracao 30 --formato horizontal --qualidade media
  ```
- **Retomar** produção interrompida: rode o mesmo comando (mesmos parâmetros = mesmo job) ou `--retomar <job>`.
  Cada etapa grava em `production/projects/<job>/` e `state.json`; o que já existe é pulado.
- Resultado: `output/<horizontal|vertical|shorts>/<job>.mp4` (+ cópia em `output/completed/`).

## Chave da API do Claude (opcional)
Copie `.env.example` para `.env` e preencha `ANTHROPIC_API_KEY=`. Sem chave, os agentes usam roteiros/visuais offline
(há template completo para "Marte"; outros temas ficam genéricos). Com chave, Diretor, Roteirista, Diretor de Arte e Animador
são chamados via Claude. O `.env` nunca é logado.

## Agentes (`agents/`), coordenados por `ai_video_factory.py`
1 Diretor de Produção (plano) → 2 Roteirista → 3 Diretor de Arte 3D → 4 Animador → 5 Sonoplasta (narração edge-tts, legendas SRT,
trilha e whoosh **sintetizados localmente = sem direitos autorais**) → 6 Editor/Revisor (Blender + FFmpeg + QC).
Cada agente tem `prompt.md` (instruções) e `agent.py`.

## Qualidade (`skills/quality_control/qc.py`)
Antes do render: cena vazia, material ausente, objeto fora do enquadramento, luz/câmera inválidas (corrige sozinho).
No Blender: verifica se os objetos entram no quadro (autocorrige a câmera). Depois: render decodifica, não está vazio/escuro/estourado
(reexposição automática e novo render), narração audível, legendas sincronizadas, MP4 final H.264+AAC, resolução e duração corretas.

## Formatos / qualidades (`config/config.json`)
horizontal 1920x1080 · vertical 1080x1920 · shorts 1080x1920 (máx 60 s) · 30 fps · H.264 + AAC.
`baixa` (render a 50% e ampliado — rápido), `media`, `alta`. Nesta máquina (GPU integrada) `baixa` ≈ 1–2 min por cena de 6 s.

## Claude controlando o Blender ao vivo (MCP)
Servidor `blender` (blender-mcp) já registrado no Claude. No Blender: tecla `N` → aba BlenderMCP → *Connect to Claude*;
abra uma nova sessão do Claude Code. Teste da camada de socket: `.venv\Scripts\python.exe tests\test_mcp_live.py`.

## Skills instaladas (em `~/.claude/skills`)
Ver `skills/README.md`.
