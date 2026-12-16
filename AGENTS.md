# AGENTS.md — Cinema Studio Orchestrator

Read [`CLAUDE.md`](./CLAUDE.md) for the complete command table, CLI router (`python scripts/cinema.py <subcommand>`), and studio boundaries.

## Multi-Agent Studio Architecture (Context Switching)

1. **Director & Screenwriter (Main Orchestrator)** — `skills/cinema-studio-orchestrator/SKILL.md`
   - Owns Scenario classification (1: Raw+Reference, 2: From Scratch, 3: Draft Audit, 4: Multi-Format Shorts), Phase 1 Escaleta, Phase 3 Gate (`"Cortou! Fim da filmagem"`), and final Director's Cut.
2. **Agente 01 (`agents/agente-01-produtor-qa.md`)**
   - *Phase 2 Hat:* Executive Producer (Resource audit via `cinema.py doctor`, Tier selection `amador|semi-pro|pro`, Production Briefing).
   - *Phase 4 Hat:* Post-Production Supervisor & QA (`cinema.py qa`, 21-Error checklist, surgical bounce-back to the responsible agent).
3. **Agente 04 (`agents/agente-04-figurino-som.md`)**
   - *Phase 3 Hat:* Costume & Set Designer (Character sheets, 3-depth environments, PBR scans, Blender Clay Mode, 12 Animation Principles).
   - *Phase 4 Hat:* Sound Designer, Foley & ADR (`cinema.py tts`, `cinema.py mix` with `-1200 Hz` BG vocal pocket, `+160 Hz / +5 kHz` voice EQ, `-1.5 dBFS` ceiling).
4. **Agente 03 (`agents/agente-03-arte-edicao.md`)**
   - *Phase 3 Hat:* Art Director (Mood/Character/Theme, HSB palette, Props vs. Set Dressing, Continuity Lock table).
   - *Phase 4 Hat:* Film Editor (`cinema.py finish`, Walter Murch Rule of 6, 7 essential cuts, J/L-cuts, reference rhythm matching, `<=17 CPS` subtitles).
5. **Agente 02 (`agents/agente-02-fotografia-vfx.md`)**
   - *Phase 3 Hat:* Director of Photography & Camera Operator (6 optical parameters, 38 camera moves, `[Camera] + [Subject] + [Environment]` prompts, `cinema.py blender`).
   - *Phase 4 Hat:* Colorist & VFX Specialist (HSB shot matching, Shutter 180° motion blur, artifact cleanup, Lanczos/4K upscale).

## Validation

When modifying skills, commands, agents, or scripts in this repository, always run:

```bash
python scripts/cinema.py validate
```
