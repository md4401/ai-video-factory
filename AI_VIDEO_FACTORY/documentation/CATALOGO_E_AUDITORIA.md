# Catálogo e auditoria (2026-11-16)

Tudo foi clonado raso (`git clone --depth 1`) em pasta temporária, classificado, escaneado por padrões de risco
(`curl | sh`, `eval`, `base64 -d`, `postinstall`, rede, `child_process`) e só então copiado. Nada foi executado antes de ser lido.

## Os 3 catálogos (listas "awesome" — não instaláveis)
| Repositório | Conteúdo | Uso |
|---|---|---|
| zhuyansen/awesome-claude-video-skills (2,2k★, licença não declarada) | ~520 links, seções por categoria, teste "mesmo filme de 15 s" com 16 skills | fonte de pesquisa. Achado relevante: **o Claude Code sem skill também gerou o filme de teste** — skills ajudam em estilo/consistência, não são obrigatórias |
| AaronAust1n/awesome-video-skills (14★) | ~480 links (render engines, MCP, FFmpeg, Blender, legendas…) | fonte de pesquisa |
| clonn/awesome-agent-video-skills (13★, MIT) | 184 repositórios com cartão de licença/segurança | fonte; daqui saíram `screenwriting-skills` e `video-shotcraft` |

## Os 10 projetos pedidos
| Projeto | Tipo real | Licença | Decisão |
|---|---|---|---|
| kajisho5/ffmpeg-skill | **Agent Skill + servidor MCP** (Python stdlib, 42 ferramentas FFmpeg) | MIT | ✅ instalada + MCP registrado |
| konradre/video-production-skills | 15 Agent Skills (pré‑produção, roteiro de corte/EDL, QC, custo) + scripts que chamam APIs pagas | MIT | ✅ 13 skills (sem `client-rounds`, `designed-elements`); scripts pagos ficam inertes sem chave |
| kmilo93sd/agent-video-editor | 1 Agent Skill (`editing-videos`, critério de edição) | MIT | ✅ |
| edenfunf/reelmimic | **Aplicação web** (localhost:4318, usa Claude/Codex) + 36 skills de estilos HyperFrames | MIT | ✅ 20 skills (HyperFrames + estilos 2D). ❌ app não instalado (duplica este pipeline; tem postagem automática em redes — recurso fora do escopo) |
| TimoteoAltobrando/ai-video-skill | Agent Skill | MIT | ✅ (etapa anterior) |
| remotion-dev/skills | Agent Skills oficiais + biblioteca Remotion | Remotion License | ✅ (etapa anterior) |
| rruk89/claude-code-video-toolkit | **somente README** (índice de links) | sem licença | ❌ nada a instalar |
| ElSalvatore-sys/video-editor-plugin | plugin Claude | sem licença | ❌ (etapa anterior) |
| Spikad/Video-editing | skills + ferramentas Python para **GPU/nuvem** (LTX‑2 22B, RunPod, ACE‑Step) | MIT | ❌ exige GPU NVIDIA/serviço pago; o que sobra duplica ffmpeg‑skill/Remotion |
| 0xsline/OpenChatCut | **Aplicação independente** (editor multitrilha conversacional, 122 MB, servidor MCP próprio) | **AGPL‑3.0** | ❌ não instalado: app pesado, copyleft forte; fica como opção manual |

Extras avaliados: `jtydhr88/screenwriting-skills` (MIT) ✅ 8 de 26 skills (as de estrutura/cena/diálogo; as demais são sobre ópera chinesa, séries etc.);
`Vincentwei1021/video-shotcraft` (Apache‑2.0, 20k★) ❌ 200 MB e duplica Remotion/HyperFrames, contém script de postagem em redes;
`calesthio/OpenMontage` (AGPL‑3.0) ❌ sistema independente.

## Ferramentas instaladas/configuradas (além das etapas anteriores)
- **HyperFrames 0.9.58** (Apache‑2.0, `hyperframes/`): HTML → MP4, local. Telemetria **desativada** (`hyperframes telemetry disable`). Teste: starter de 10 s renderizado em 20 s.
- **ffmpeg-skill 3.10.1** em `~/.claude/skills/ffmpeg-skill` + MCP `ffmpeg-skill` (launcher `mcp/ffmpeg_skill_server.py`, que põe o FFmpeg no PATH).
- Mapa de categorias → skills/ferramentas: `config/catalogo.json` (usado pelo roteador: `--so-rota`).
- Backups: `~/.claude/backup_pre_factory_catalog/` (`.claude.json`, `settings.json`).

## Pagos / chaves
Nenhum serviço foi contratado. Pagos: Runway, Seedance (OpenRouter), ElevenLabs (e as APIs fal/kie/Higgsfield citadas pelas skills `video-production-skills`).
Grátis/local: Blender, Remotion*, HyperFrames, FFmpeg, ffmpeg-skill, faster-whisper, edge-tts (online, sem chave).
\* licença Remotion: grátis para indivíduos/pequenas equipes.
