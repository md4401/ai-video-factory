# Fábrica Automática de Vídeos — Manual

## Primeira produção
```
cd "C:\Users\mdini\Downloads\Video maker AI\FABRICA_AUTOMATICA"
setx ANTHROPIC_API_KEY "sua-chave"      # uma vez; abra um novo terminal depois
python iniciar_producao.py --tema "Como funciona a fotossíntese" --duracao 30
```
Saída: `videos_prontos/<data>_horizontal.mp4`. Sem a chave, o sistema usa um storyboard genérico offline.

## Opções (config/config.json ou linha de comando)
| Opção | Config | CLI |
|---|---|---|
| Tema / duração | `tema`, `duracao_segundos` | `--tema`, `--duracao` |
| Horizontal 1920x1080 / vertical 1080x1920 | `formato` | `--vertical` |
| Qualidade (rascunho/normal/alta) | `qualidade_render` | `--qualidade` |
| FPS, voz, idioma, estilo, legendas | `fps`, `voz`, `idioma`, `estilo_visual`, `legendas` | — |

`--checar` faz o diagnóstico do ambiente. Logs em `logs/fabrica.log` (chaves são mascaradas).
Música de fundo: coloque um .mp3/.wav em `audios/` (mixada a 12%).

## Pipeline
tema → `planejador.py` (Claude → roteiro + cenas JSON) → `narracao.py` (edge-tts + SRT) →
`blender_cena.py` (cena/luz/câmera/animação/render H.264, uma por cena) → `montagem.py`
(áudio + legenda + fade + concat) → `videos_prontos/`. Cada etapa repete até `max_tentativas`.

## Dependências
Windows 11 · Python 3.13 (`anthropic`, `edge-tts`) · Blender 4.5.10 LTS · FFmpeg 9.0.2 (winget) ·
narração por Microsoft Edge TTS (online, sem chave) · Claude API (`ANTHROPIC_API_KEY`).

## Limites conhecidos
- GPU Intel Iris Xe: render ~90 s por cena de 3-5 s em rascunho. Use `--qualidade rascunho` para iterar.
- Legendas distribuídas uniformemente por cena (não palavra a palavra).
- Objetos disponíveis: cubo, esfera, cilindro, cone, toro, boneco, texto.
- Integração MCP Claude↔Blender (blender-mcp) NÃO instalada — ver relatório.
