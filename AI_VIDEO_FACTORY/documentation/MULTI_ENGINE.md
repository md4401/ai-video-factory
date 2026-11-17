# Arquitetura Multi-Engine

```
briefing ─► Diretor de Produção ─► Roteirista ─► VIDEO ENGINE DIRECTOR ─┬► hyperframes ┐
                                                (agents/engine_director) ├► remotion    │  vídeo mudo
                                                                         ├► collage     ├─ por cena ─► Sonoplasta (narração, legenda)
                                                                         ├► onetake     │             ─► Editor (FFmpeg: áudio+legenda+fade)
                                                                         ├► lemo        │             ─► QC por cena (+fallback de motor)
                                                                         └► blender ────┘
trilha/efeitos ─► master ─► revisão final ─► exportação 16:9 / 9:16 / 1:1 (FFmpeg, fundo desfocado)
```
Cada motor só produz **imagem** (MP4 mudo com a duração da cena). Áudio, legendas, montagem, QC e exportação são comuns: por isso
os motores se combinam livremente num mesmo vídeo.

## Como usar
```
.venv\Scripts\python.exe ai_video_factory.py --pedido "briefing" [--cenas cenas.json] [--duracao 30] [--formato horizontal|vertical|shorts]
                                         [--qualidade baixa|media|alta] [--exportar vertical,quadrado] [--so-rota]
```
`--so-rota` mostra a decisão sem renderizar. `--cenas`: JSON escrito pelo Claude Code (ver `templates/piloto_multi_cenas.json`):
por cena `narracao`, `engine` (opcional — força o motor), `visual` (titulo, subtitulo, pontos, dados, palavras, marca, cores, tema).

## Motores (individualmente testados; `tests/test_engines.py`)
| Motor | Origem / licença | Papel | Integração real |
|---|---|---|---|
| HyperFrames | heygen-com/hyperframes, **Apache-2.0** | texto cinético, explicativos, reels (HTML+GSAP) | CLI local; adaptador gera a composição (título, barra, subtítulo, pontos animados) |
| Remotion | remotion-dev/remotion, Remotion License (grátis p/ indivíduos e equipes ≤3; empresas maiores pagam) | gráficos de dados (`Chart`) e títulos (`Motion`) | React local; composições em `remotion/src` |
| Collage B-Roll | **Hasib105/vox-studio, MIT** (100% local, voz Edge grátis, servidor MCP próprio) | colagem de papel, mapas, contadores, notícia/explicativo | `engines/vox-studio`; adaptador gera a história JSON |
| One Take | feitangyuan/onetake, **PolyForm Noncommercial 1.0.0** | filmes de produto, lançamento, câmera contínua | skill + `lib/motion.js`; adaptador usa template cinético. **Uso comercial exige a licença onetake Pro (US$79)** → `config.uso_comercial=true` bloqueia o motor |
| Lemo-Opuscar | lemomo-ai/lemo-opuscar (código conforme LICENSE; docs CC BY-NC; mídia de terceiros com licença própria) | 99 estilos cinematográficos, direção de arte | biblioteca em `~/lemo-opuscar` + skill; adaptador renderiza qualquer filme (`render_dir`) ou usa template noir |
| Blender | GPL | só 3D real | adaptador do motor 3D existente |

Observação honesta: One Take e Lemo-Opuscar produzem filmes de verdade quando o **Claude escreve a composição** usando as skills
(`onetake`, `lemo-opuscar`). Os adaptadores Python usam *templates* paramétricos simples para poder rodar sem LLM; a qualidade criativa
máxima vem de pedir ao Claude Code para criar o filme com a skill e depois renderizar com os adaptadores/ferramentas.

## Collage B-Roll — o que foi investigado
- `Hasib105/vox-studio` (MIT): **escolhido** — local, JSON→MP4, 45+ componentes, 9 estilos, MCP próprio.
- `Alisa0808/vox-director` (MIT, 2,9k★): ❌ depende da API paga Atlas Cloud para gerar as imagens.
- `github774/claude-video-studio` (MIT): roteador "porta de entrada" + MCP FFmpeg de 15 ferramentas; **não instalado** (duplica o Director e o ffmpeg-skill). Cita `collage-broll-explainers` como especialista externo.

## Licenças e custos
Nenhum serviço pago é necessário para este fluxo. Verifique: One Take (comercial), Remotion (empresas), mídia de terceiros do Lemo (CREDITS).
