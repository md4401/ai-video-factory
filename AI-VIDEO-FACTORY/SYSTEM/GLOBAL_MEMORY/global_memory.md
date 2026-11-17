# Memória global da fábrica (somente informações gerais — NUNCA conteúdo de vídeos)

## Arquitetura
- `SYSTEM/` (ferramentas, scripts, templates) · `PROJECTS/VIDEO_NNN/` (um vídeo = um projeto = uma memória) · `SHARED_RESOURCES/` (genéricos aprovados) · `MANAGEMENT/` (metadados).
- Motores instalados em `AI_VIDEO_FACTORY/` (legado preservado): HyperFrames, Remotion, Collage (vox-studio), One Take (não comercial), Lemo-Opuscar, Blender (opcional), FFmpeg, Whisper local, edge-tts.
- Skills em `~/.claude/skills`; MCPs: blender, ffmpeg-skill.

## Regras gerais
- Padrões: 1080p 30 fps H.264+AAC; horizontal/vertical/quadrado; qualidade baixa/média/alta.
- Serviços pagos só com chave + autorização explícita; One Take: uso comercial exige licença Pro.
- Isolamento: ver `SYSTEM/SECURITY/SECURITY.md`.
