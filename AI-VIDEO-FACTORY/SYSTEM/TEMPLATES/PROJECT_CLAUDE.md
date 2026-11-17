# {{ID}} — projeto de vídeo ISOLADO

Esta pasta é o seu ÚNICO espaço de trabalho. Regras (reforçadas por um hook que bloqueia acessos indevidos):
- Leia e grave somente aqui. Nunca procure, liste ou abra outras pastas de `PROJECTS/`, `ARCHIVE/` ou `MANAGEMENT/`.
- Ferramentas/motores/templates: somente leitura em `SYSTEM/`. Recursos compartilhados só entram por `manager.py autorizar` (cópia).
- Estado e memória DESTE vídeo: `MEMORY/project_memory.md`, `CONTEXT/project_context.md`, `SESSION_STATE/current_state.json`.
- Não registre conteúdo criativo em memória global nem em `SYSTEM/`.
- Ao encerrar: atualize memória (feito/decisões/aprovado/pendente) e `current_state.json` (etapa e proxima_acao).
- Renders: use `SYSTEM/SCRIPTS/run_in_project.py` (saídas ficam em RENDERS/EXPORTS deste projeto).
