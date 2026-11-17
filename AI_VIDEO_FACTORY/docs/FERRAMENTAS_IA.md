# Ferramentas de vídeo/áudio e o roteador

`python ai_video_factory.py --pedido "..." [--entrada video.mp4] [--so-rota]` → o roteador (`production/scripts/ferramentas/router.py`)
escolhe a rota pelo que está **disponível agora** (Claude classifica se houver chave; senão, palavras‑chave).

| Rota | Quando | Ferramentas | Custo |
|---|---|---|---|
| `3d` | cenas 3D, personagens, cidades (padrão) | Blender + FFmpeg + edge-tts | grátis |
| `motion` | títulos animados, intros, logos, infográficos | Remotion + FFmpeg + edge-tts | grátis* |
| `ia` | live-action/realista, trailers, comerciais | Runway (SDK) ou Seedance (OpenRouter) | **pago** |
| `edicao` | há `--entrada` (vídeo existente) | FFmpeg (silêncios, vertical), Whisper (legendas), dublagem | grátis; dublagem usa Claude API + voz |

Sem chave/autorização, a rota `ia` cai automaticamente para `3d` com aviso no log.
\* Remotion: grátis para indivíduos/equipes pequenas; empresas maiores exigem licença paga (https://www.remotion.dev/docs/license).

## Integrações: o que é real e o que não é
| Ferramenta | Integração verificada | Estado aqui |
|---|---|---|
| FFmpeg 9.0.2 | local | ✅ testado |
| Whisper | `faster-whisper` 1.2.1 (local, CPU, MIT; modelo `tiny` em `models/`) | ✅ testado (legendas) |
| Remotion 4.0.544 | npm local (`remotion/`) | ✅ testado (render MP4) |
| ElevenLabs | SDK `elevenlabs` (pago) + conector MCP oficial no catálogo do Claude (`api.elevenlabs.io/v1/mcp-claude-marketplace`, requer conta) + `elevenlabs-mcp` (PyPI, oficial) | ⚠️ código pronto, **não testado** (sem chave). Fallback grátis: edge-tts |
| Runway | SDK `runwayml` 5.28 (pago). O SDK expõe também modelos **Kling** (`kling3.0_*`, `kling_4`), **Seedance** (`seedance2*`), Veo, Wan, Hailuo | ⚠️ código pronto (`ia_video.runway`), **não testado** |
| Seedance | OpenRouter `POST /api/v1/videos` (pago), ou via SDK Runway | ⚠️ código pronto, **não testado** |
| Kling AI | API oficial própria (chave em kling.ai/dev; pré‑pago) — **sem SDK Python oficial no PyPI**. Acessível via Runway SDK | ❌ integração direta NÃO implementada (não invento endpoints) |
| LTX-2 | pesos abertos no Hugging Face (`Lightricks/LTX-2.x`, modelos de ~22B) | ❌ inviável aqui (GPU integrada Intel, sem CUDA). Possível em GPU NVIDIA potente |
| MCP "Runway" do catálogo | é outra empresa (runway.team, releases de apps) — **não é o Runway ML** | ❌ ignorado de propósito |

## Serviços pagos
Nada pago roda sem **chave** (`.env`) **e** autorização explícita em `config/config.json` → `"servicos_pagos_autorizados": ["runway", "openrouter", "elevenlabs"]`.
Variáveis: `RUNWAYML_API_SECRET`, `OPENROUTER_API_KEY`, `ELEVENLABS_API_KEY`, `ANTHROPIC_API_KEY` (ver `.env.example`).
Preços mudam: confira nas páginas oficiais antes de autorizar.

## Skills adicionadas (`~/.claude/skills`)
Ver `skills/README.md`. Backup das configs: `~/.claude/backup_pre_video_expansion/`.
