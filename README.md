# Sable — Fabric 26.4

Sable ajoute des structures de blocs mobiles, avec la physique Rapier : plateformes,
véhicules et sous-niveaux qui bougent, tombent et portent des entités.

## Le portage

Ce dépôt est un fork de Killian (PandaRouxGK). La branche de travail est `port/26.4`.
Elle porte Sable de Minecraft 26.3 vers Minecraft 26.4 sur Fabric seulement. Rien n'est
fusionné dans la branche par défaut (`26.3`).

## L'amont

- Projet d'origine : [RyanHCode/Sable](https://github.com/ryanhcode/sable). La licence
  reste dans `LICENSE.md`.
- Modèle de dépôt : `nedogimov-m/sable-fabric`, branche 26.3.
- Repris : les sous-niveaux, le moteur physique Rapier (`sable_rapier`), les commandes
  `/sable`, la configuration commune et client, et le module Companion (`companion/`).

## Versions du parc

Minecraft 26.4, Fabric Loader 0.20.1, Loom 1.19.7, Fabric API 0.169.3+26.4, Sodium
mc26.4-0.9.4-fabric, Java 25, backend Vulkan, GPU Intel Arc A750.

## Build

```sh
./gradlew assemble --no-configuration-cache
```

Les builds composites Gradle compilent les projets voisins Veil et ImGuiMC. Sortie :
`build/libs/sable-fabric-26.4-2.0.6-port.1+mc26.4.jar`.

## Le jar

- Fichier : `build/libs/sable-fabric-26.4-2.0.6-port.1+mc26.4.jar`
- Taille : 24 393 371 octets
- SHA-256 : `3ac19edd3f57f57be5f54d84d54b0e175079f691a7351bc95948e37eed283c46`

Un second jar est construit à côté : `companion/build/libs/sable-companion-fabric-26.4-1.6.0-port.1+mc26.4.jar`.
Les deux jars sont déjà construits. Ils n'ont pas été reconstruits pour ce README.

## Changements du port

- `dfbc5fde` — cible Minecraft 26.4, Fabric loader et Loom.
- `4b2661a0` — adapte les sources communes à l'API 26.4.
- `cab7f7c3` — adapte le rendu client et les écrans à 26.4.
- `12dc739`, `c9d2e66` — passent les arguments de commande aux types sérialisables 26.4.
- `067f6b3` — pointe les mixins d'exécution sur les classes et membres 26.4.
- `e5b573f` — porte les contrôles GPU natifs sur les API de pipeline et d'encodeur 26.4.
- `a04e9fd` — échantillonne la lightmap de terrain 26.4 avec des données de sommet
  compactées.
- `01ec145` — retire le pré-processeur de shading directionnel, mort en 26.4.
- `5ae6bf8` — fait apparaître la plateforme de test là où le joueur regarde.
- `00cbe5c`, `275f587` — ajoutent les notes du port et gardent les vitesses de snapshot.

## Tests en jeu

Détail dans `docs/PORT-26.4.md`.

- Le mod charge (`Sable loaded!` dans le journal), sans erreur de compilation de shader.
- Le terrain est éclairé : aucune erreur `undeclared identifier` dans le journal.
- Les sous-niveaux se dessinent, sont éclairés et ancrés dans le monde. Une plateforme
  apparue avec la physique en pause reste en place, à la bonne échelle.
- La physique tourne : une plateforme sans `/sable paused true` tombe, comme en amont.

Pré-processeurs de shader, relevés par les lignes `[shader]` :

- `SableDynamicSkyLightShadowPreProcessor` : actif, injecté dans `minecraft:core/terrain`
  et `minecraft:core/block` au démarrage.
- `SableWaterOcclusionPreProcessor` : inactif. Son jeu de pipelines nomme des identifiants
  26.3 (`translucent_terrain`, `oit_*_terrain`) que 26.4 n'a plus.
- `FancySubLevelShaderProcessor` : inactif. Les sous-niveaux passent par le renderer
  vanilla, pas par le backend fancy.
- `SableDynamicDirectionalShadingPreProcessor` : retiré. 26.4 n'a plus `Normal`, `Color`
  ni `UV2` en entrée de sommet.

L'audit `GAMEPLAY_AUDIT.md` (25 octobre 2026) couvre la 26.3 sous macOS et MoltenVK. Il
n'est pas rejoué sur 26.4.

## Ce qui reste ouvert

- Occlusion de l'eau : pointer `SableNativeWorldShaders.WATER_PIPELINES` sur les
  identifiants 26.4 (`minecraft:pipeline/water_mask`) et vérifier le résultat sur l'eau.
- Renderer fancy des sous-niveaux : les shaders `sable:dynamic_sublevel/*` ne sont jamais
  compilés, donc ce chemin n'est pas utilisé en 26.4.
- `/sable spawn platform` lancé depuis une console vise le joueur le plus proche. À
  confirmer comme comportement voulu pour une console de serveur.

## Rappel

Rien n'est fusionné dans la branche par défaut. Ce fork vit sur `port/26.4`.

La licence reste dans `LICENSE.md`, et le module Companion garde la sienne.
