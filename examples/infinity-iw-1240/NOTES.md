# Infinity iW-1240 RDM — notes de construction du GDTF (v2)

- **v1** : 2026-12-20, révision GDTF `2026-12-20T09:42:20` UTC.
- **v2** : 2026-12-20, révision GDTF `2026-12-20T11:05:10` UTC, corrigée après la lecture par le GDTF Builder (voir « Compatibilité GDTF Builder » au §1).
- **Résultat** : `Infinity@iW-1240 RDM@Manual V2.gdtf` (94 entrées, 964 Ko).
- **Sources** :
  - le manuel `41527_MANUAL_F_V2` (FR, Highlite) et la photo produit ;
  - la norme GDTF 1.2 (`references/gdtf-spec.md` du skill) ;
  - les sources web citées au §2, chacune avec ce qu'on en a tiré.
- **Pas utilisés** : le code d'un logiciel lecteur. Deux GDTF exportés par le Builder (Robe Robin iPainte, FOS Cyclone PRO D2, bibliothèque locale) ont servi uniquement à voir comment le Builder écrit les `WiringObject`, jamais comme source de données.

Règle suivie : chaque info du manuel va dans le nœud XML prévu par la norme, avec le type de la norme. Ce qui n'a pas de nœud, ou qu'aucune source ne donne, reste vide et figure au §4.

## 1. Du manuel au XML : nœud, type, valeur

Types de la norme (Table 1) :

- **`Name`** : l'Annexe C interdit `. , ! $ & ? [ \ ] ^ { | } ~`.
- **`Float`** : séparateur « . ».
- **`DMXValue`** : `n/1` en 8 bits.
- **`Matrix`** : 4×4, lignes `{a,b,c,tx}…`, en mètres.
- **`ColorCIE`** : `x,y,Y`.
- **`Node`** : lien `Nom.Nom…`.

### Identité (`FixtureType`)

| Info | Attribut | Type | Valeur |
|---|---|---|---|
| Nom de l'appareil | `Name` / `ShortName` / `LongName` | Name / String | `iW-1240 RDM` / `iW-1240` / `Infinity iW-1240 RDM` |
| Marque sur l'appareil | `Manufacturer` | String | `Infinity` (voir §5) |
| IP20, ta 40 °C, tB 80 °C, distances 0,5 m / 1,5 m, fusible T6,3AL | `Description` | String | texte anglais |
| Vignette | `Thumbnail` + `thumbnail.png` (1024 px) + `thumbnail.svg` | Resource | rendus Blender |
| Point d'insertion de `thumbnail.svg` | `ThumbnailOffsetX/Y` | Int | `188` / `480`, centre de la plaque de base en vue de face debout (unités du viewBox, mm) |
| Rien ne se fixe sur l'appareil | `CanHaveChildren` | Enum | `No` |

### Propriétés (`PhysicalDescriptions/Properties`, manuel p. 50)

| Info | Nœud | Valeur |
|---|---|---|
| Poids 16,2 kg | `Weight@Value` | `16.2` |
| ta max. 40 °C | `OperatingTemperature@High` | `40` (`Low` non donné) |
| Pieds (plan p. 53) | `LegHeight@Value` | `0.015` (mesuré) |
| 460 W | — | sur le `WiringObject` « Power In » (`Consumer`, voir plus bas) |

`Properties/PowerConsumption` n'a pas de table d'attributs dans notre copie de la norme. Il n'est donc pas écrit.

### Émetteurs (`PhysicalDescriptions/Emitters`)

Le manuel dit « 12 LED RGBW 4-en-1 Osram Ostar de 40 W ». On écrit 4 `Emitter` : `Red`, `Green`, `Blue` et `White`.

| Attribut | Type | Valeur | Origine |
|---|---|---|---|
| `Color` | ColorCIE | R `0.7108,0.2892,18.95` · G `0.1176,0.7525,32.58` · B `0.1564,0.0178,4.54` · W `0.3100,0.3200,43.93` | fiche OSRAM (§2), calcul §3 |
| `DominantWaveLength` | Float (nm) | 625 / 527 / 453 (pas pour le blanc) | fiche OSRAM |
| `DiodePart` | String | `OSRAM OSTAR RGBW 4-in-1` | libellé du manuel ; la référence exacte n'est publiée nulle part |

- **`Color`, composante Y** : en % du flux total du `Beam`, comme le demande la norme. RGBW à fond = 100.
- **Liens** : chaque fonction `ColorAdd_R/G/B/W` pointe vers son émetteur (`ChannelFunction@Emitter`). C'est vrai pour le RGBW global comme pour le RGBW par LED.

### Courbes de gradation (`PhysicalDescriptions/DMXProfiles`)

Le manuel (p. 50, canal Fonctions) nomme 4 courbes : linéaire, carrée, carrée inversée, courbe S.

| `DMXProfile` | `Point` (DMXPercentage, CFC0..3) | Sortie (x = DMX de 0 à 1) |
|---|---|---|
| `Linear` | (0, 0, 100, 0, 0) | 100 x |
| `Square` | (0, 0, 0, 100, 0) | 100 x² |
| `Inverse square` | (0, 0, 200, −100, 0) | 100 (1 − (1 − x)²) |
| `S-curve` | (0, 0, 0, 200, 0) et (50, 50, 200, −200, 0) | exemple de l'aide GDTF Builder |

- **Échelle** : la norme ne la précise pas. On suit l'aide du GDTF Builder (§2) : x de 0 à 1, `DMXPercentage` en %, sortie en %.
- **Aucun lien vers ces profils** : la courbe se choisit au canal Fonctions (réglage mémorisé). Or un `DMXProfile` se lie de façon fixe à une `ChannelFunction`, et le `ModeMaster` n'exprime pas un réglage mémorisé.

### Roue virtuelle des macros couleur (`Wheels`)

L'appareil n'a pas de roue physique. Une roue `Colour Macros` de 11 `Slot` sert aux macros : 2700 K, 3200 K, 4200 K, 5600 K, 8000 K, Blue, Cyan, Green, Yellow, Red, Violet.

- **`Slot@Color`** : ColorCIE, calculé au §3.
- **Liens** : la fonction « Colour macros » des canaux 13 et 19 (21ch) pointe vers la roue (`@Wheel`). Chaque `ChannelSet` fixe porte `WheelSlotIndex` (à partir de 1). « Blue 2 » (239) renvoie au slot Blue.
- **Fondus** (« Blue to cyan »…) : sans `WheelSlotIndex`, car un fondu n'est pas un slot. La norme dit « shall » : c'est le seul écart assumé.

### Modèles (`Models`, 14 modèles, 3 niveaux de détail, 3 vues SVG)

| Modèle | Instances | Sommets low / défaut / high | L × l × H (m) |
|---|---|---|---|
| Base | 1 | 64 / 284 / 4 120 | 0.345 × 0.276431 × 0.115 |
| Yoke | 1 | 22 / 96 / 2 186 | 0.375 × 0.112 × 0.281 |
| Head | 1 | 102 / 270 / 4 870 | 0.295 × 0.275 × 0.166 |
| Pixel | 12 | 5 / 18 / 54 | 0.050229 × 0.058 × 0.004 |
| Omega bracket | 2 | 8 / 48 / 362 | 0.045 × 0.19 × 0.022 |
| 9 pièces du panneau arrière (XLR3/5 mâle et femelle, etherCON, powerCON TRUE1 entrée et sortie, porte-fusible, interrupteur) | 1 chacune | 8 / 20 / 128 à 533 | voir `gdtf.py check` |
| **Appareil complet** | | **336 / 1 142 / 15 791** | |

Règles de la norme, vérifiées par `gdtf_kit/check_models.py` :

- **Budget** : au plus 1 200 sommets au niveau par défaut, en comptant toutes les instances (ici 1 142). Le niveau low vaut environ 30 % du défaut (ici 29 %).
- **Fichiers glTF** : un GLB par niveau (`models/gltf_low`, `gltf`, `gltf_high`), même nom, même boîte englobante. 1 scène, 1 nœud, pas d'extension, attributs GL_FLOAT.
- **Dimensions** : `Length/Width/Height` sont lus dans les GLB par le générateur, car la norme met chaque maillage à l'échelle de ces cotes.
- **Vues SVG** (`models/svg`, `svg_front`, `svg_side`) : échelle 1:1 en mm, remplissage `#C8C8C8`, viewBox en haut à gauche de la boîte. `SVGOffsetX/Y`, `SVGFrontOffsetX/Y` et `SVGSideOffsetX/Y` placent l'origine du modèle.
- **Pièces du panneau arrière** : modèles génériques sans le nom de l'appareil (`XLR3_male.glb`…), réutilisables pour d'autres GDTF. Aux niveaux défaut et low, ce sont des pavés (20 / 8 sommets) pour tenir le budget.

### Arbre de géométrie (`Geometries`)

```
Geometry "Base" (Model Base)
├── Axis "Yoke" z −0.100 → Axis "Head" z −0.2425 → 12 × GeometryReference "Pixel n" → Beam "Pixel"
├── WiringObject × 8 sur la plaque arrière (Model = pièce Neutrik, inclinée de 172° autour de X)
├── Geometry "Power switch" (Model Rocker switch)
├── Inventory "Mounting bracket 1/2" (Model Omega bracket, Count 1) + "Power cord PowerCON TRUE1 140 cm"
└── Magnet "Clamp point 1/2" (centre de chaque oméga, z 0.037)
Beam "Pixel" (racine, instancié 12 fois, Listing 1 de la norme)
```

**Connectique** : le manuel donne la légende du panneau p. 12 et les specs p. 50 ; les positions sont mesurées sur le plan p. 53.

| Name | Model | ConnectorType | ComponentType / SignalType | PinCount | SignalLayer |
|---|---|---|---|---|---|
| Power In | powerCON TRUE1 inlet | `PowerconTRUE1` | Consumer, Power : 460 W, 100-240 V, 50-60 Hz, `CosPhi` 1 | 3 | 1 |
| Power Out | powerCON TRUE1 outlet | `PowerconTRUE1` | Output, Power | 3 | 1 |
| Fuse | Fuse holder | `""` (non applicable) | Fuse, Power, `FuseCurrent` 6.3, `FuseRating` C | 2 | 1 |
| DMX In / Out 3-pin | XLR3 male / female | `XLR3` | NetworkInput / NetworkOutput, DMX512 | 3 | 2 |
| DMX In / Out 5-pin | XLR5 male / female | `XLR5` | NetworkInput / NetworkOutput, DMX512 | 5 | 2 |
| Ethernet | etherCON RJ45 | `RJ45` | NetworkInOut, Protocol | 8 | 3 |

Tous portent aussi `Orientation="Left"` et `WireGroup=""` (voir ci-dessous).

- **`PinPatch`** : Power In → Power Out, DMX In → DMX Out (3 et 5 broches), broche n vers broche n.
- **Interrupteur** : aucun `ComponentType` ne lui correspond, d'où une simple `Geometry` avec son modèle.

**Compatibilité GDTF Builder.** À l'ouverture de la première v2, le Builder a signalé 25 « Mandatory XML attribute missing » sur les `WiringObject`. La table 50 de la norme ne marque pourtant aucun de ces attributs comme obligatoire et ne leur donne pas de valeur par défaut. Le Builder les exige :

- **toujours** : `ConnectorType`, `PinCount`, `Orientation`, `WireGroup` ;
- **pour un fusible** : `FuseRating` ;
- **pour un consommateur** : `CosPhi`.

Corrections, alignées sur ce qu'écrit le Builder lui-même (fichiers Robe et FOS) :

- **`Orientation="Left"`, `WireGroup=""`** : valeurs par défaut du Builder ; aucune source ne donne mieux.
- **Prise `Power In` = `Consumer`** : la charge électrique est portée par la prise, comme chez Robe et FOS. L'objet interne « Power Supply » de la première v2, inventé, est supprimé.
- **Ports DMX** : `NetworkInput` / `NetworkOutput`, comme chez Robe et FOS (la norme admet aussi `Input` / `Output`).
- **Fusible** :
  - `ConnectorType=""`, puisque la norme dit « non applicable » ;
  - `PinCount=2`, ses deux bornes ;
  - `FuseRating="C"` : l'énumération ne connaît que des courbes de disjoncteur (B/C/D/K/Z). C est la plus proche d'un fusible temporisé T, qui tient 4 × In de 0,15 à 3 s et ne coupe vite qu'à partir d'environ 10 × In.
- **`CosPhi="1"`** : publié nulle part (manuel, recherche web). 1 est la valeur neutre ; un bloc d'alimentation à PFC est plutôt entre 0,95 et 0,98 (Robe 0,98, FOS 0,97).

`gdtf_kit/validate/wiring.py` vérifie maintenant ces attributs. Sur l'ancien fichier, il retrouve exactement les erreurs du Builder.

**Source (`Beam "Pixel"`)** :

| Attribut | Valeur | Origine |
|---|---|---|
| `LampType` / `BeamType` | `LED` / `Wash` | manuel |
| `PowerConsumption` | 40 W | manuel (« LED de 40 W ») |
| `BeamAngle` | 4,5° | manuel (zoom 4,5-36°, au DMX 0) |
| `FieldAngle` | 8,2° | **dérivé** (faisceau gaussien, §3) |
| `LuminousFlux` | 291 lm par LED | **dérivé** de 55 555 lx à 3 m (§3) |
| `ColorTemperature` | 6 700 K | **dérivé** : TCP de la LED blanche (fiche OSRAM, Cx 0,31 / Cy 0,32) |
| `BeamRadius` | 0,026 m | rayon équivalent de la lentille hexagonale (plan + photo) |
| `ColorRenderingIndex` | — | introuvable, laissé au défaut |

### Modes DMX (`DMXModes`)

Les 4 modes du manuel (pp. 27-46) sont inchangés depuis la v1 : 21ch, 28ch, 63ch, « 15ch + 48ch Art-Net » (multi-instance via les `Break` des `GeometryReference`).

La v2 ajoute :

- **Liens `Emitter`** sur les fonctions de couleur, **`Wheel`** + `WheelSlotIndex` sur les macros couleur (voir plus haut).
- **`ModeMaster`**, tiré des conditions écrites dans le manuel :

  | Canal (21ch) | Condition du manuel | `ModeMaster` / `ModeFrom` / `ModeTo` |
  |---|---|---|
  | 16 vitesse programme, 17 fondu programme | « canal 15 entre 15 et 255 » | `Head_Effects2`, `15/1`, `255/1` |
  | 19 couleur d'arrière-plan | « canal 18 entre 1 et 255, le canal 14 entre 12 et 255 ou le canal 15 entre 15 et 255 et le canal 7 entre 5 et 9 » | `Head_Effects1Adjust1`, `1/1`, `255/1` : la norme n'admet qu'un maître, les autres conditions sont perdues |

- **`FTMacros`** : 24 macros par mode, une par réglage du canal Fonctions (blackout P/T, courbes, PWM, ventilateurs, resets…). Chaque macro envoie la valeur pendant 6 s (le manuel dit « la fonction démarre après 5 secondes »), puis 0 pendant 1 s. `FTMacro@ChannelFunction` et `MacroDMXValue@DMXChannel` pointent vers `Base_Control1`.
- **Noms des réglages** rendus explicites, parce qu'ils servent aussi de noms de macro : `Linear curve`, `CMY mixing`, `PWM 1200 Hz`…

### Protocoles et révisions

| Info | Nœud | Valeur |
|---|---|---|
| Art-Net | `Protocols/Art-Net` | vide (correspondance 1:1 par défaut) |
| RDM | `Protocols/FTRDM` (`ManufacturerID` et `DeviceModelID`, obligatoires) | **omis** : le `DeviceModelID` est introuvable (§2) |
| Historique | `Revisions/Revision` × 2 | v1 (création) puis v2 (cette version) |

## 2. Sources web citées

| Source | Ce qu'on en a tiré |
|---|---|
| ESTA, liste des identifiants fabricant RDM — https://tsp.esta.org/tsp/working_groups/CP/mfctrIDs.php | `0x29B4` = « Showtec (Highlite International B.V.) ». Prêt pour `FTRDM@ManufacturerID` si le `DeviceModelID` est un jour connu. |
| Open Lighting, base RDM — http://rdm.openlighting.org/manufacturer/display?manufacturer=10676 | Le fabricant y figure, mais aucun modèle n'est listé : pas de `DeviceModelID`. |
| OSRAM OSTAR Stage LE RTDUW S2W, fiche technique v1.5 (2020, produit arrêté) — https://look.ams-osram.com/m/718832ae5a82a350/original/LE-RTDUW-S2W.pdf | Pics et largeurs spectrales, λdom R 625 / G 527 / B 453 nm, blanc Cx 0,31 / Cy 0,32, flux à 700 mA. C'est la famille RGBW 4-en-1 nommée par le manuel ; la référence exacte n'est pas confirmée. |
| GDTF Builder, aide « DMX Profile Properties » — https://gdtf-share.com/help/users/gdtf_builder/physical_descriptions/index.html | Échelle des `Point` et exemple de courbe S. La page elle-même mêle 50 et 0,5 pour le même point : son exemple n'est cohérent qu'avec x de 0 à 1 et une sortie en %. |

Méthodes colorimétriques sans URL :

- fonctions colorimétriques CIE 1931 approchées par Wyman, Sloan & Shirley, JCGT 2013 ;
- lieu de Planck par Kim et al. 2002 ;
- TCP par McCamy 1992.

Toutes sont codées dans `scripts/gdtf_kit/colorimetry.py`.

## 3. Valeurs dérivées (calculs reproductibles)

- **Couleur des émetteurs** :
  - spectre gaussien (pic et largeur de la fiche) intégré sur les fonctions CIE ;
  - flux au milieu des classes de la fiche à 700 mA ;
  - le bleu, donné en mW, est converti en lumens.
- **Macros couleur** : une chromaticité cible, puis la sortie maximale atteignable avec R, G, B et W ≤ 100 % (petit programme linéaire). La cible dépend du type de macro :
  - **blancs** : point du lieu de Planck ;
  - **primaires** : l'émetteur seul ;
  - **secondaires** : la teinte du nom, prise comme longueur d'onde dominante vue de D65, sur le bord du gamut entre deux primaires. Cyan = 490 nm sur G-B ; jaune = 578 nm sur R-G ; violet = complémentaire de 560 nm sur R-B. Le simple « G + B à fond » donnait un bleu profond (x 0,15 ; y 0,12), parce que la puce bleue émet 2,7 fois la puissance rayonnée de la verte.
- **Flux par LED** :
  - 55 555 lx à 3 m donnent I₀ = 500 000 cd ;
  - avec un faisceau gaussien de 4,5° à 50 %, le flux vaut I₀ · 2π σ², soit 3 495 lm au total, donc 291 lm par LED.
  - C'est le flux en sortie d'optique. Il est cohérent avec la fiche : environ 414 lm par puce RGBW avant optique.
- **Field angle** : à 10 % sur la même gaussienne, 4,5° × √(ln 10 / ln 2) = 8,2°.

## 4. Introuvable → laissé vide

- **RDM** : `FTRDM@DeviceModelID`, donc tout le nœud `FTRDM`.
- **IRC** : `Beam@ColorRenderingIndex` et `CRIs` (pas de mesure TM-30).
- **Couleur mesurée** : `ColorSpace`, `Gamuts`, et les `Measurement` (spectres) des émetteurs.
- **Référence exacte de la LED** (`DiodePart`).
- **`OperatingTemperature@Low`**.
- **`CosPhi`** : publié nulle part, mis à 1 parce que le Builder l'exige.
- **Calibre « T » du fusible** : `FuseRating` n'admet que B/C/D/K/Z ; mis à C (le plus proche), le « T » reste dans `Description`.
- **Vitesses réelles** des pan, tilt et zoom : `RealFade`, `RealAcceleration`.
- **Filtres** (`Filters`) : l'appareil fait de la synthèse additive ; le mode CMY du manuel n'est qu'un choix de réglage.

## 5. Hypothèses à vérifier sur un appareil réel

1. **Valeurs imposées par le Builder** : `CosPhi` 1, `FuseRating` C, `Orientation` Left, `WireGroup` vide.
2. **Liaisons internes** : broche à broche entrée → sortie (pratique courante, le manuel ne dessine pas le câblage). Les entrées XLR3 et XLR5 en parallèle sont seulement exprimées par `SignalLayer` 2.
3. **Couleurs des macros et des émetteurs** : elles dépendent de la fiche OSTAR supposée et des niveaux réels du firmware.
4. **Flux et field angle** : calculés pour un faisceau gaussien supposé.
5. **Courbes** « carrée inversée » et « S » : sens usuel, le manuel ne donne que les noms.
6. **Durée de maintien des macros** : 6 s.
7. **Strobe 3** : le manuel imprime « rapide on et lent off », comme le strobe 2. Coquille probable ; gardé tel qu'imprimé.
8. **CTC** : 1 900 → 2 700 K, plage étroite mais imprimée.
9. **28ch, canal 7** : le manuel écrit « UV 16 bits ». Traité comme le fin du dimmer.
10. **Strobe « lent » = 0 Hz** : le manuel dit seulement 0-20 Hz.
11. **Carte des pixels** : l'avant et l'arrière sont fixés par la photo ; le repère pan 0 / pan 180 reste à confirmer.
12. **RGBW global + RGBW par LED en 63ch** : HTP, multiplication ? Le manuel ne le dit pas, donc pas de `Relation`.
13. **Fabricant** : `Infinity` est la marque sur l'appareil ; le distributeur, qui détient aussi l'identifiant ESTA, est Showtec / Highlite.
14. **Cotes** : mesurées sur des agrandissements à 400 dpi du plan p. 53, pas exactement à l'échelle, ±5 mm.

## 6. Ce dossier dans le skill

Exemple complet du skill `gdtf-from-manual` : `fixture/` est la source déclarative du GDTF,
portée depuis la construction d'origine (le manuel et la photo ne sont pas fournis ici).
`parts.py` y remplace entièrement les pièces de la famille `moving_head` par des pièces sur
mesure (faces de base en dépouille, ouïes, nid d'abeille, pixels hexagonaux).

Régénérer le GDTF dans un dossier de travail :

```bash
cp -r examples/infinity-iw-1240 /tmp/iw-1240
python3 -I scripts/gdtf.py all /tmp/iw-1240 --date 2026-12-20T11:05:10
```

Résultat attendu : `check` sans erreur (low 336 / défaut 1 142 / high 15 791 sommets),
même description.xml que la construction d'origine, au `ModifiedBy` des révisions près.
