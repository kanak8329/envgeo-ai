# Project Status

## Completed stages
- STAGE 0: Project discovery (2026-12-13)

## Current stage
- STAGE 1: Research and architecture

## Pending tasks
- Literature part 2 (hydrology/environmental agents)
- Architecture doc, repo structure, model comparison table
- Find origin of groundwater_level in data/validated
- Source raw well observations (WRA)
- Confirm offline policy and lab GPU access with supervisor

## Known issues
- groundwater_level: ~500 m grid, 100% complete, datum/units/source unknown
- Subsidence appears to be annual values repeated monthly
- Pumping units unclear; WaterGAP is coarse (~0.5 deg)
- Ollama context default 4096, raise in Stage 3
- AGENTS.md added late; agent may have created files unprompted

## Architectural decisions
- See docs/DECISIONS.md (ADR-001 to ADR-003)

## Next milestone
- Stage 1 architecture document approved
