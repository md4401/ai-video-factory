# Skills

As skills de terceiros foram auditadas e instaladas em `C:\Users\mdini\.claude\skills\` (onde o Claude Code as carrega):

| Origem | Instaladas (prefixo) | Não instaladas e por quê |
|---|---|---|
| mromidev/claude-blender-skills | `blender-film` | `blender-forest` (inclui script que apaga o monitor), `blender-car-film` (fora do escopo) |
| per-simmons/blender-production | `blender-production` | — |
| fatalerrorist/claude-blender | `ccb-*`: animation, cameras, lighting, materials, modeling, rendering, export, text-to-blender, pro-workflow, animation-quality-gate | 14 skills de reconstrução a partir de imagens/wireframe (fora do escopo) |
| kevinbadi/blender-skills | `kb-*`: toolkit, crane-shot, dolly-rotate, slow-zoom, turntable, perfect-loop, polyhaven x5 | image-to-3d, multi-image-to-3d (API Meshy paga + caminhos do autor), threejs-export, product-polish, dynamic-full-loop. Repo sem licença declarada |
| scenario-labs/skills | `scenario-blender-*`: animation, blockout, expert, export, lighting-rendering, previs-storyboard, texturing-shading | demais (exigem conta/API Scenario ou outros softwares) |
| zq940222/blender-mcp-skill | — | escrita para o servidor MCP **oficial** do Blender (ferramentas diferentes do blender-mcp instalado) |
| anthropics/claude-code | — | o repositório não contém skill-creator; o skill-creator oficial já existe na sua conta (`anthropic-skills:skill-creator`) |

Pastas `blender_film/`, `blender_production/`... aqui são apenas marcadores da estrutura pedida; `quality_control/` contém código real (`qc.py`).
Skills `ccb-*` e `kb-*` foram renomeadas para evitar conflito com nomes existentes. `blender-film` traz uma ponte na porta 9876 (mesma do MCP): não rode as duas juntas.

## Expansão de vídeo (12 skills)
| Origem (licença) | Instaladas | Não instaladas e por quê |
|---|---|---|
| TimoteoAltobrando/ai-video-skill (MIT) | `ai-video` (Remotion + Seedance/ElevenLabs + whisper/ffmpeg). Partes macOS (Keychain, Swift): use variáveis de ambiente no Windows | — |
| remotion-dev/skills (Remotion License) | `remotion-best-practices/captions/create/docs/render/multimedia/license/studio` | saas, maps, interactivity, markup, upgrade (fora do escopo) |
| sunithvs/video-agent-skill (Apache-2.0) | `vid-reel-editor`, `vid-youtube-editor` | — |
| Melvynx/video-agent-skills (MIT) | `vid-short-translate` (ElevenLabs Dubbing, pago) | `publish` (instala via `curl \| sh`), `insta-audit`/`outliers`/`steal` (raspagem de redes), `editing` (roteador que conflita com o nosso), `clips` (depende de `short-editing`; duplica reel-editor), vox/broll/studio-*/codex-images (exigem Codex/dados do criador) |
| vibegameengine/video-motion-craft (MIT) | — | duplica ai-video (mesmo escopo Remotion+FFmpeg+Whisper; disputaria o disparo) |
| ElSalvatore-sys/video-editor-plugin (sem licença) | — | sem licença declarada; coberto por FFmpeg/ai-video |
| rruk89/claude-code-video-toolkit (sem licença) | — | contém só um README (índice de links), nenhuma skill |
