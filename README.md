# Sable — Fabric 26.4.1

Sable ajoute des structures de blocs mobiles, avec la physique Rapier : plateformes,
véhicules et sous-niveaux qui bougent, tombent et portent des entités.

## Le portage

Ce dépôt est un fork de Killian (PandaRouxGK). La branche de travail est `port/26.4`.
Elle porte Sable de Minecraft 26.3 vers Minecraft 26.4.1 sur Fabric seulement. Rien n'est
fusionné dans la branche par défaut (`26.3`).

## L'amont

- Projet d'origine : [RyanHCode/Sable](https://github.com/ryanhcode/sable). La licence
  reste dans `LICENSE.md`.
- Modèle de dépôt : `nedogimov-m/sable-fabric`, branche 26.3.
- Repris : les sous-niveaux, le moteur physique Rapier (`sable_rapier`), les commandes
  `/sable`, la configuration commune et client, et le module Companion (`companion/`).

## Versions du parc

Minecraft 26.4.1, Fabric Loader 0.20.1, Loom 1.19.7, Fabric API 0.170.0+26.4.1, Sodium
mc26.4-0.9.4-fabric, Java 25, backend Vulkan, GPU Intel Arc A750. Version du mod :
2.0.6-port.1+mc26.4.1.

## Build

```sh
./gradlew assemble --no-configuration-cache
```

Les builds composites Gradle compilent les projets voisins Veil et ImGuiMC. Sortie :
`build/libs/sable-fabric-26.4.1-2.0.6-port.1+mc26.4.1.jar`.

## Le jar

- Fichier : `build/libs/sable-fabric-26.4.1-2.0.6-port.1+mc26.4.1.jar`
- Copie de test : `jars-26.4/sable-fabric-26.4.1-2.0.6-port.1+mc26.4.1.jar`
- Taille : 24 403 882 octets
- SHA-256 : `f1fc6e4b2400fe4ac600a43fd5ba05e98470b565b43c142549d7e23521d57baf`

Un second jar est construit à côté :
`companion/build/libs/sable-companion-fabric-26.4.1-1.6.0-port.1+mc26.4.1.jar`.
Les deux jars sont déjà construits. Ils n'ont pas été reconstruits pour ce README.

## Changements du port

- `6beb879` — cible Minecraft 26.4, loader 0.20.1 et Loom 1.19.7.
- `5a332e4` — suit les changements d'API 26.4 (niveau, sons de blocs, entités).
- `b425bac` — déplace les chemins de rendu sur les API pipeline et vertex 26.4.
- `12dc739`, `c9d2e66` — passent les arguments de commande aux types sérialisables 26.4.
- `067f6b3` — pointe les mixins d'exécution sur les classes et membres 26.4.
- `e5b573f` — porte les contrôles GPU natifs sur les API de pipeline et d'encodeur 26.4.
- `a04e9fd` — échantillonne la lightmap de terrain 26.4 avec des données de sommet
  compactées.
- `01ec145` — retire le pré-processeur de shading directionnel, mort en 26.4.
- `5ae6bf8` — fait apparaître la plateforme de test là où le joueur regarde.
- `00cbe5c`, `275f587` — ajoutent les notes du port et gardent les vitesses de snapshot.
- `0b95480f` — cible Minecraft 26.4.1, loader 0.20.1 et Fabric API 0.170.0+26.4.1
  (version 2.0.6-port.1+mc26.4.1).
- `fdcd81a` — corrige le rendu des fluides sur les parcelles de sous-niveau en 26.4.1.

## Tests fonctionnels 26.4.1

- Physique sur 10 s : la plateforme tombe puis se pose au repos. Une pile de
  3 plates-formes reste stable.
- Eau sur une plateforme 15x15 : les niveaux passent de 7 à 0 puis reviennent à 7. La
  plateforme reste stable après rechargement. Le crash de rendu est corrigé.
- Rendu fancy : OK, mais l'amont ne propose aucun renderer FANCY sélectionnable. Seuls
  `VANILLA` et `SODIUM_REACHAROUND` sont proposés.
- Casse et repose d'un bloc, et collision : OK.
- Aucune exception Sable dans le journal.

Incertain : avec `control.sequence` et `attack` maintenu, le bloc ne s'est pas cassé. La
cause n'est pas élucidée.

Détail dans `docs/PORT-26.4.md`. Relevé des pré-processeurs de shader, session 26.4,
avant la passe 26.4.1 :

- `SableDynamicSkyLightShadowPreProcessor` : actif, injecté dans `minecraft:core/terrain`
  et `minecraft:core/block` au démarrage.
- `SableWaterOcclusionPreProcessor` : inactif. Son jeu de pipelines nomme des identifiants
  26.3 (`translucent_terrain`, `oit_*_terrain`) que 26.4 n'a plus.
- `FancySubLevelShaderProcessor` : inactif. Les sous-niveaux passent par le renderer
  vanilla, pas par le backend fancy.
- `SableDynamicDirectionalShadingPreProcessor` : retiré. 26.4 n'a plus `Normal`, `Color`
  ni `UV2` en entrée de sommet.

L'audit `GAMEPLAY_AUDIT.md` (25 octobre 2026) couvre la 26.3 sous macOS et MoltenVK. Il
n'est pas rejoué sur 26.4 ni sur 26.4.1.

## Ce qui reste ouvert

- Le bloc visé avec `control.sequence` et `attack` maintenu ne s'est pas cassé ; la cause
  n'est pas élucidée.
- Occlusion de l'eau : pointer `SableNativeWorldShaders.WATER_PIPELINES` sur les
  identifiants 26.4 (`minecraft:pipeline/water_mask`) et vérifier le résultat sur l'eau.
- Renderer fancy : le rendu fancy fonctionne, mais l'amont ne propose que `VANILLA` et
  `SODIUM_REACHAROUND`, et `FancySubLevelShaderProcessor` reste inactif.
- `/sable spawn platform` lancé depuis une console vise le joueur le plus proche. À
  confirmer comme comportement voulu pour une console de serveur.

## Rappel

Rien n'est fusionné dans la branche par défaut. Ce fork vit sur `port/26.4`.

La licence reste dans `LICENSE.md`, et le module Companion garde la sienne.
