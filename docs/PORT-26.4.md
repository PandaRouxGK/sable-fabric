# Sable on Minecraft 26.4 — port notes

Branch `port/26.4`, remote `https://github.com/PandaRouxGK/sable-fabric`.
No merge into the default branch.

## What was ported

- Build and Gradle setup for Minecraft 26.4, Fabric loader and Veil.
- Command arguments and suggestions moved to the 26.4 serializable types.
- Runtime mixins pointed at the 26.4 classes and members.
- Native GPU checks moved to the 26.4 pipeline and encoder APIs.
- Terrain lightmap: the 26.4 terrain vertices are packed, so the sky light shadow
  pre-processor now reads `vertexData.color` and samples the lightmap with
  normalized UVs. The block shader keeps `Color` and `ivec2` UVs.
- `/sable spawn platform` now uses the player position and the look rotation.
  Before, a console source spawned every platform at the world spawn.

## What works in game

- Mod loads (`Sable loaded!` in the log), no shader compile error.
- Terrain is lit: no `undeclared identifier` error in the log.
- Sub-levels render, are lit and are anchored in the world. A platform spawned
  with physics paused stays where it is, at the right scale for its size.
- Physics runs: a platform without `/sable paused true` falls, as upstream does.

## Shader pre-processors

| Pre-processor | State | Evidence |
| --- | --- | --- |
| `SableDynamicSkyLightShadowPreProcessor` | Active | `[shader] sky_light_shadow injected into minecraft:core/terrain` and `minecraft:core/block` at startup |
| `SableWaterOcclusionPreProcessor` | Inactive | No `[shader] water_occlusion` line, also with water on screen. Its pipeline set names 26.3 ids (`translucent_terrain`, `oit_*_terrain`) that 26.4 no longer has |
| `FancySubLevelShaderProcessor` | Inactive | No `[shader] fancy_sublevel` line with a sub-level on screen. The sub-levels use the vanilla chunked renderer, not the fancy backend |
| `SableDynamicDirectionalShadingPreProcessor` | Removed | 26.4 has no `Normal`, `Color` or `UV2` vertex input, so every call returned early. Directional shading runs on the CPU for sub-levels |

Each active pre-processor writes one `[shader]` line per shader source, through
`SableShaderInjectionLog`.

## What is left

- Water occlusion: point `SableNativeWorldShaders.WATER_PIPELINES` at the 26.4
  ids (`minecraft:pipeline/water_mask`) and check the result on water.
- Fancy sub-level renderer: the `sable:dynamic_sublevel/*` shaders are never
  compiled, so the fancy path is not used on 26.4 yet.
- The test platform command spawns at the nearest player when the console runs
  it. Check if that is the wanted behaviour for a server console.

## Commits on `port/26.4`

- `6beb879` … `a04e9fd` — port of the build, commands, mixins, native GPU checks
  and the terrain lightmap.
- `5ae6bf8` — spawn the test platform where the player looks.
- `SableDynamicDirectionalShadingPreProcessor` removal and the `[shader]` log
  lines follow in this branch.

## How to test

```
cd /home/pandaroux/Documents/Games/Minecraft/26.4Fabric/mods/sable
bash scripts/restart_test_client.sh
cd /home/pandaroux/Documents/Games/Minecraft/26.4Fabric
DISPLAY=:0 /tmp/launch-sable.sh sable-test > /tmp/sable-client.log 2>&1
```

Then in game: `/sable paused true`, `/sable spawn platform 8`, `/sable info @e`.
