# Construire et interpréter une courbe de lactate en cyclisme

Notes de cours. 23 décembre 2026. Suite de [Dans la mitochondrie](02-mitochondria.md) et développement des idées sur le lactate dans [Comment un cycliste produit l'énergie](01-energy-systems.md).

Une **courbe de lactate** est un graphique de la concentration de lactate sanguin en fonction de la charge externe — ici, la puissance en watts — dans un protocole d’exercice précis. Ce n’est pas une carte universelle de la condition « aérobie » et « anaérobie ». Un même coureur peut produire des courbes différentes lorsque la durée des paliers, les incréments, l’alimentation, la fatigue ou le site de prélèvement change — et des estimations de seuil différentes lorsque la méthode d’analyse change.

L’objectif pratique est de construire la courbe brute avec soin, de nommer explicitement tout seuil et de l’interpréter sans demander à un seul chiffre d’expliquer tout le coureur.

---

## 1. Commencer par ce que mesure le prélèvement sanguin

La **lactatémie** est la quantité de lactate par unité de volume dans un échantillon sanguin particulier, généralement exprimée en millimoles par litre (mmol/L). Ce n’est pas la quantité totale de lactate produite par le muscle.

Deux flux déterminent cette concentration :

- **L’apparition du lactate** est le lactate produit et libéré dans le sang par les tissus.
- **La disparition du lactate** est le lactate capté et retiré du sang par les tissus de tout l’organisme. L’oxydation dans le muscle et le cœur est importante ; le foie et les reins peuvent aussi utiliser le lactate pour fabriquer du glucose.

Un équilibre pédagogique utile est :

```text
variation de la lactatémie  ≈  apparition du lactate  −  disparition du lactate
```

La concentration peut donc rester stable alors que le flux de lactate est élevé. Une hausse peut signifier une apparition plus importante, une disparition plus faible, ou une apparition qui augmente plus vite que la disparition. Ce n’est pas une mesure directe du débit glycolytique, et cela ne démontre pas à soi seul un manque d’oxygène.

Le lactate est produit en continu même dans des conditions entièrement aérobies. C’est un carburant dérivé des glucides et une molécule de signalisation, pas simplement un déchet ni un interrupteur qui s’active lorsque l’oxygène manque. C’est aussi pourquoi la courbe doit être lue avec la puissance, la consommation d’oxygène lorsqu’elle est disponible, la fréquence cardiaque, l’effort perçu et les conditions du test.

---

## 2. Choisir la question avant de choisir le test

Des questions différentes exigent des mesures différentes. Un test lactate incrémental est utile, mais il ne répond pas à tout.

| Question | Mesure appropriée | Ce qu’il ne faut pas en déduire |
| --- | --- | --- |
| Comment la lactatémie répond-elle à la hausse de puissance ? | Un test incrémental par paliers avec prélèvements sanguins répétés | Que le seuil obtenu est indépendant du protocole |
| Quelle est la limite supérieure durable du lactate ? | Des efforts à charge constante répétés pour le **maximal lactate steady state (MLSS)**, avec la puissance critique comme mesure complémentaire | Que la MLSS peut être lue directement sur une courbe incrémentale |
| Quelle est la capacité aérobie maximale ? | Un test progressif approprié, avec vérification si nécessaire | Que la valeur la plus haute de n’importe quel test est automatiquement une vraie VO2max |
| Quelle est la puissance glycolytique ? | Un protocole de sprint et d’accumulation du lactate standardisé pour la **VLamax** | Que la VLamax peut être lue sur la seule courbe incrémentale |

La **MLSS** est la charge constante la plus élevée à laquelle la lactatémie reste dans un critère de stabilité prédéfini pendant une durée définie. La fenêtre de temps et la hausse autorisée varient selon les protocoles. La **puissance critique (CP)** est l’asymptote de la relation puissance–durée, estimée à partir de plusieurs efforts exhaustifs ; elle est liée à la frontière entre les domaines lourd et sévère, mais n’est pas interchangeable avec la MLSS en watts.

La **VO2max** est la consommation maximale d’oxygène. Le **VO2peak** est la consommation d’oxygène la plus élevée mesurée dans un test particulier et peut sous-estimer le maximum réel. La **VLamax** est une estimation du taux maximal d’accumulation du lactate, utilisée comme indicateur de la puissance glycolytique maximale. Ce n’est pas une mesure directe de toutes les formes de capacité anaérobie.

---

## 3. Construire la courbe avant de l’interpréter

### 3.1 Standardiser le coureur et le protocole

Une courbe est inséparable de sa méthode de production. Il faut noter et reproduire ces facteurs :

| Facteur | Ce qu’il faut contrôler ou documenter |
| --- | --- |
| État du coureur | Effort dur récent, maladie, sommeil, fatigue et heure de la journée |
| Alimentation et hydratation | Dernier repas, disponibilité en glucides, liquides, caféine et alcool |
| Matériel | Ergomètre ou capteur de puissance calibré, position sur le vélo, cadence et refroidissement |
| Protocole d’exercice | Échauffement, puissance initiale, durée des paliers, incréments, règle d’arrêt et nombre de paliers |
| Prélèvement sanguin | Site, sang capillaire artérialisé ou veineux, sang total ou plasma, analyseur et moment du prélèvement dans chaque palier |
| Analyse | Points bruts, exclusions, modèle ajusté, définition du seuil et méthode d’interpolation |

Il n’existe pas de durée de palier universelle qui rende toutes les courbes de lactate comparables. Dans une étude de 17 cyclistes masculins entraînés, Jamnick et ses collègues ont comparé des paliers de 1, 3, 4, 7 et 10 minutes et 14 calculs de seuil. La conception du protocole et l’analyse ont modifié les estimations du seuil lactate et du VO2peak. Une revue ultérieure privilégie également les protocoles par paliers plutôt que les rampes continues lorsqu’il s’agit de caractériser la relation lactate–charge, tout en soulignant l’importance d’une durée suffisante et de méthodes constantes.

Un test pratique peut utiliser des paliers de plusieurs minutes, mais c’est un choix à justifier et à répéter — pas une constante universelle à importer d’un autre laboratoire.

### 3.2 Un jeu de données cycliste illustratif

Imaginons sept paliers de 4 minutes avec des incréments de 25 W et un prélèvement sanguin dans les 30 dernières secondes de chaque palier. Les valeurs suivantes sont **inventées pour apprendre le calcul**, pas un protocole recommandé ni un intervalle de référence.

| Palier | Puissance (W) | Lactate (mmol/L) |
| --- | ---: | ---: |
| 1 | 150 | 1,1 |
| 2 | 175 | 1,3 |
| 3 | 200 | 1,7 |
| 4 | 225 | 2,4 |
| 5 | 250 | 3,6 |
| 6 | 275 | 5,2 |
| 7 | 300 | 7,8 |

Il faut aussi noter la cadence, la fréquence cardiaque, l’effort perçu et toute déviation du protocole. Ces mesures aident à expliquer la courbe ; elles ne remplacent pas les prélèvements de lactate.

![Une démarche de construction et une courbe de lactate cycliste illustrative avec points bruts et interpolation de V4](figures/lactate-cycling-construction.fr.svg)

<p class="figure-caption">À gauche, la liste de construction. À droite, les paliers mesurés restent visibles et V4 est interpolée entre deux paliers. Les chiffres sont des données pédagogiques, pas des valeurs de référence.</p>

### 3.3 Tracer les mesures avant d’ajuster quoi que ce soit

Placer la puissance sur l’axe horizontal et la concentration de lactate sur l’axe vertical. Garder chaque point mesuré visible. Une ligne entre les points peut guider l’œil, mais elle ne crée pas de nouvelles mesures.

Si un modèle polynomial, exponentiel, log-log, **Dmax** (distance maximale) ou Dmax modifié est utilisé, il faut documenter :

- le modèle exact et les règles de choix des extrémités ;
- les points bruts et les points exclus ;
- la courbe ajustée et ses résidus ou sa qualité d’ajustement ;
- la définition du seuil avant de regarder la réponse préférée.

Une courbe ajustée lisse peut masquer l’incertitude d’une hausse peu échantillonnée. Elle ne doit pas transformer une estimation visuelle en fausse précision.

### 3.4 Calculer V4 de façon transparente

**V4** est la puissance ou la vitesse correspondant à une lactatémie de 4 mmol/L. C’est un marqueur à concentration fixe, pas un point de rupture métabolique universel.

Si 4 mmol/L se trouve entre deux paliers mesurés adjacents, l’interpolation linéaire donne :

```text
P4 = P1 + (4 − L1) × (P2 − P1) / (L2 − L1)
```

Ici, `P1` et `L1` sont le palier de plus faible puissance et sa valeur de lactate ; `P2` et `L2` sont le palier suivant et sa valeur. Pour les paliers illustratifs à 250 W et 275 W :

```text
P4 = 250 + (4 − 3,6) × (275 − 250) / (5,2 − 3,6)
   = 256,25 W
```

Indiquer **V4 ≈ 256 W**, en précisant qu’il s’agit d’une interpolation entre deux paliers. L’interpolation linéaire suppose un segment droit entre ces deux mesures ; elle ne prouve pas que la vraie courbe physiologique y est linéaire.

---

## 4. Nommer les points avant de les interpréter

Les étiquettes de seuil ne sont pas standardisées dans la littérature. Dans ces notes, **LT1** désigne un repère inférieur de première hausse et **LT2** un repère supérieur basé sur le lactate, uniquement lorsque la méthode exacte est précisée. D’autres articles attribuent ces étiquettes différemment. Un **proxy** (estimateur) est une estimation utilisée à la place d’une mesure directe plus difficile à obtenir.

| Marqueur | Signification opérationnelle | Principale prudence |
| --- | --- | --- |
| Première hausse durable, souvent appelée LT1 | La première hausse systématique au-dessus de la ligne de base du coureur | Les méthodes visuelles et log-log peuvent choisir des points différents ; ce n’est pas un incrément fixe universel |
| V4 ou **OBLA** (onset of blood lactate accumulation, apparition d’une accumulation sanguine de lactate) à 4 mmol/L | La charge correspondant à une concentration fixe de lactate | Simple à comparer, mais pas un seuil physiologique universel |
| Dmax ou Dmax modifié | Un point dérivé d’une courbe ajustée et d’une corde définie | Dépend de l’ajustement, des extrémités, du protocole et de l’implémentation |
| LT2 ou proxy de MLSS | Une limite supérieure basée sur le lactate, estimée à partir d’un test incrémental | L’étiquette et la méthode varient ; ce n’est pas automatiquement la MLSS |
| MLSS | La charge constante la plus élevée répondant à un critère défini de stabilité du lactate | Exige des efforts à charge constante répétés, pas seulement une courbe incrémentale |
| CP | L’asymptote de la relation puissance–durée | Liée à la limite supérieure durable, mais pas identique à la MLSS en watts |

La première hausse, V4, Dmax, la MLSS et la CP sont donc des **mesures liées, pas des synonymes**. Un rapport qui dit seulement « le seuil était de 260 W » est incomplet s’il ne précise pas quel seuil et quel protocole ont produit ce chiffre.

---

## 5. Lire la forme, puis tester l’explication

Une courbe incrémentale typique comporte une ligne de base relativement plate, une première hausse durable et une section plus raide. La pente est un phénomène net d’apparition–disparition façonné par le protocole. Ce n’est pas un cadran direct de la capacité anaérobie.

### Un déplacement vers la droite

À charge identique, une courbe plus à droite peut être compatible avec une meilleure clairance oxydative ou une contribution glycolytique relative plus faible. Elle peut aussi résulter d’un autre protocole, d’un autre traitement sanguin, de l’alimentation, de la fatigue ou du site de prélèvement. Cela ne prouve **pas** une augmentation de la VO2max.

### Un déplacement vers la gauche

Une courbe plus à gauche peut être compatible avec une contribution glycolytique ou une VLamax plus élevée, une clairance du lactate réduite, la fatigue, l’épuisement du glycogène ou un protocole modifié. Cela ne prouve **pas** que le coureur est devenu moins performant.

### Pourcentages de VO2max

Le pourcentage de VO2max au début ou à V4 exige des mesures simultanées de consommation d’oxygène et une référence maximale valide. Ce n’est pas la même chose que le pourcentage de **PMA** (puissance aérobie maximale, généralement estimée par la meilleure puissance moyenne sur environ 5 minutes), le pourcentage de **FTP** (functional threshold power, estimation de terrain de la puissance durable), ou un pourcentage lu sur l’axe de puissance. L’exemple de nage où un athlète atteint le début vers 60 % de VO2max et un autre vers 70 % illustre l’individualité, pas un intervalle de référence cycliste.

---

## 6. Utiliser le modèle des poulies comme heuristique, pas comme loi

L’analogie des poulies d’Olbrecht pose deux questions utiles : quelle est la force de la traction aérobie vers la droite, et quelle est la force de la traction anaérobie vers la gauche ? L’exemple du sprinteur en ajoute une troisième : deux coureurs ayant une VO2max presque identique peuvent avoir des positions de courbe différentes lorsque leur VLamax diffère.

![Une métaphore de poulies pour les contributions aérobie et anaérobie à la position de la courbe de lactate](figures/lactate-pulley-balance.fr.svg)

<p class="figure-caption">Le modèle des poulies est une heuristique pour discuter des contributions opposées. Ce n’est pas une équation quantitative validée pour prédire la courbe d’un coureur.</p>

![Un sprinteur et un nageur de fond avec une VO2max similaire mais une VLamax et des positions de courbe différentes](figures/lactate-sprinter-distance.fr.svg)

<p class="figure-caption">Cet exemple de nage montre pourquoi une VO2max similaire ne garantit pas la même position de courbe. Ce n’est pas une mesure cycliste.</p>

Ces figures ont été développées à partir des exemples de nage demandés précédemment. Elles servent à expliquer le modèle, pas à prouver que les courbes cyclistes obéissent à une loi quantitative de poulies. Des schémas liés sont disponibles sur les [effets du protocole](figures/lactate-protocol.fr.svg), les [déplacements liés à la capacité aérobie](figures/lactate-vo2max-shift.fr.svg) et les [déplacements liés à la VLamax](figures/lactate-vlamax-shift.fr.svg).

---

## 7. Ce que la recherche ultérieure renforce — et ce qu’elle ne prouve pas

| Travaux ultérieurs | Ce qu’ils ajoutent | Limite de la conclusion |
| --- | --- | --- |
| Faude, Kindermann et Meyer, 2009, revue | Plus de 25 concepts de seuil lactate et un long débat sur leur validité et leur terminologie | Ne pas traiter des seuils aux noms différents comme un seul événement physiologique |
| Jamnick et al., 2018, 17 cyclistes masculins entraînés | Des paliers de 1, 3, 4, 7 et 10 minutes et 14 calculs ont modifié les estimations du LT et du VO2peak ; un Dmax modifié a été le meilleur dans ce jeu de données | La méthode gagnante dépend du protocole et de l’échantillon, pas d’un gagnant universel |
| Heuberger et al., 2018, 48 cyclistes masculins bien entraînés | Huit concepts ont montré une répétabilité bonne à excellente et des corrélations avec la performance, mais des valeurs et une valeur prédictive différentes ; le Dmax modifié a été le meilleur ici et 4 mmol/L fixes une alternative | Une corrélation avec la performance n’est pas un accord entre méthodes |
| Caen et al., 2024, revue cycliste ; Micheli et al., 2025, méta-analyse | CP et MLSS sont liés mais distincts. Dans la méta-analyse, la puissance CP était en moyenne supérieure de 12,42 W à la MLSS, avec de larges limites d’accord et une forte variabilité individuelle | Ne pas substituer CP à MLSS ni prédire l’une à partir de l’autre au niveau individuel |
| Meixner et al., 2024, 50 cyclistes | La répétabilité de la VLamax dépend du temps phosphagène supposé : 3,5 s fixes ont donné un ICC (coefficient de corrélation intra-classe, mesure de répétabilité) de 0,91, tandis que d’autres calculs étaient moins fiables | La VLamax est une estimation indirecte dépendante de la méthode ; standardiser le sprint, les prélèvements et le calcul |
| Quittmann, 2025 en ligne / 2026 impression, revue invitée | Distingue l’accumulation expérimentale du lactate de sa formation théorique et indique que le modèle de simulation de Mader manque de validation quantitative indépendante et transparente | Ne pas présenter le modèle des poulies ou de simulation comme expérimentalement établi |
| Faude et al., 2026, revue actualisée | Le lactate est un intermédiaire et un signal ; les seuils dépendent de la méthode et du contexte et peuvent changer avec la fatigue et l’exercice antérieur. Les tests par paliers et une CP complémentaire sont privilégiés | Les seuils sont des repères, pas des cibles d’entraînement fixes ; les protocoles de durabilité et plusieurs populations restent peu étudiés |

La recherche ultérieure renforce donc la **discipline de mesure**, pas une histoire simple où un déplacement à droite signifierait automatiquement une meilleure condition. Elle permet d’utiliser les capacités aérobie et anaérobie comme hypothèses à examiner, tout en exigeant le protocole, les données brutes et les explications alternatives.

### Limites des preuves à garder visibles

- Plusieurs études cyclistes ont utilisé de petits échantillons, surtout masculins et entraînés, avec des ergomètres et protocoles particuliers.
- Une corrélation élevée peut coexister avec une différence moyenne importante ou de larges limites d’accord individuelles.
- La VLamax reste une estimation indirecte dont le calcul et les hypothèses de sprint comptent.
- La revue de 2026 souligne le manque de protocoles de durabilité standardisés et la sous-représentation des femmes, des jeunes, des personnes âgées et des populations cliniques.

---

## 8. Des repères lactate aux zones de puissance

### 8.1 Deux types de mesures sur un axe de puissance

Lorsque les cyclistes placent leur physiologie sur une échelle de puissance en watts, ils mettent souvent ensemble **LT1**, **LT2**, **VO2max** et **VLamax**. Deux sont des **repères de puissance**, et deux sont des **débits** qui se relient différemment à l’axe des watts :

- **LT1** et **LT2** sont des repères d’intensité directement en watts sur la courbe incrémentale (dans le jeu de données illustratif ci-dessus, LT1 se situe vers 200 W et V4/LT2 vers 256 W).
- La **VO2max** est un débit de consommation d’oxygène (mL/min ou mL/kg/min), pas une puissance. Son équivalent sur un axe de puissance est la **pVO2max** (puissance à VO2max) : la puissance minimale qui permet d’atteindre la consommation maximale d’oxygène lors d’un test progressif (~315 W chez notre coureur illustratif). Maintenir n’importe quelle puissance constante *au-dessus* de LT2/CP jusqu’à l’épuisement finit aussi par amener la consommation d’oxygène à VO2max par dérive lente ; la VO2max n’est donc pas liée à un seul wattage, et la pVO2max désigne précisément le repère de test progressif en haut de la plage aérobie.
- La **VLamax** est un taux maximal d’accumulation du lactate sanguin (mmol/L/s), **pas** un point de puissance sur la courbe incrémentale. Elle est estimée par un sprint maximal séparé d’environ 15 secondes, très au-dessus de pVO2max. Selon l’heuristique des poulies de la section 6, son effet sur les puissances sous-maximales est indirect : une VLamax plus élevée augmente le flux glycolytique et tire LT1 et LT2 vers la gauche par rapport à pVO2max, tandis qu’une VLamax plus basse les rapproche de pVO2max.

### 8.2 PMA, pVO2max et décalage de la puissance de pic en rampe

En physiologie cycliste française — y compris dans le cadre de Frédéric Grappe présenté dans [Comment un cycliste produit l'énergie](01-energy-systems.md) — la **PMA** (*puissance maximale aérobie*, en anglais **MAP**, *maximal aerobic power*) est définie comme la **pVO2max**, la puissance correspondant à la VO2max. En laboratoire, elle est classiquement mesurée par un test incrémental par paliers ou en rampe, tandis que sur le terrain la meilleure puissance moyenne sur environ 5 minutes (4 à 6 minutes) sert d’estimation pratique sans masque respiratoire.

Aucune de ces mesures ne donne un chiffre indépendant du protocole :

- **La pente de la rampe modifie la puissance de pic sans changer la VO2max.** La **puissance de pic (PPO ou Wpeak)** est la plus haute puissance atteinte à l’épuisement lors d’un test incrémental. Dans une étude de 21 adultes (Azevedo et al., 2023), trois pentes de rampe cycliste (15, 30 et 45 W/min) ont donné une VO2max quasiment identique (`3,30`, `3,29` et `3,26 L/min`) tout en faisant passer la PPO de `272 W` à `304 W` puis `337 W` — un écart de 65 W pour le même plafond aérobie. La consommation d’oxygène prend du retard sur une montée rapide de puissance (**temps de réponse moyen**, le délai d’environ 30 à 60 secondes entre une hausse de puissance et la hausse correspondante de l’oxygène mesuré à la bouche), et une rampe plus raide laisse davantage de réserve anaérobie pour dépasser la vraie pVO2max en fin de test.
- **Seules certaines combinaisons de paliers approchent la vraie pVO2max.** La modélisation de 36 protocoles incrémentaux en cyclisme (Luttikholt et Jones, 2022) montre qu’un écart de 1 minute de palier ou de 5 W d’incrément modifie déjà significativement Wpeak ; des paliers plus lents (`15 W / 2 min`, `25 W / 3 min` ou `40 W / 4 min`) approchent pVO2max, tandis que les rampes rapides la dépassent.
- **Le proxy de terrain de 5 minutes varie aussi selon l’individu.** Chez 28 cyclistes compétiteurs suivis avec capteur de puissance (Pinot et Grappe, 2014), la durée pendant laquelle un coureur pouvait soutenir sa MAP issue du Profil de Puissance Record était en moyenne de `4,13 ± 0,7 min` (plus courte chez les professionnels à `3,86 min` que chez les élites amateurs à `4,46 min`, coefficient de variation de 17 %). Un effort maximal de 5 minutes comporte environ 10 à 15 % d’énergie anaérobie, mais reste malgré tout *inférieur* à une PPO de rampe rapide chez beaucoup de coureurs.

La conséquence pratique est immédiate : **si l’on calcule des zones en pourcentage de PMA/PPO, changer le protocole déplace toutes les zones.** Appliquer la bande I4 de Grappe (`75–85 % PMA`) aux trois rampes d’Azevedo et al. déplace le « seuil » de `204–231 W` (`15 W/min`) à `253–286 W` (`45 W/min`) sans aucun changement physiologique. Une rampe raide peut donc prescrire des séances « seuil » au-dessus de la vraie LT2 ou de la CP du coureur.

### 8.3 Comparer les échelles à 3, 5 et 7 zones

Les **domaines d’intensité** sont les régimes physiologiques séparés par LT1 et LT2 : **modéré** (sous LT1, lactatémie proche de la ligne de base), **lourd** (entre LT1 et LT2, le lactate monte au-dessus de la ligne de base mais peut se stabiliser jusqu’à la MLSS), **sévère** (au-dessus de LT2, le lactate et la consommation d’oxygène montent sans se stabiliser jusqu’à l’épuisement) et **extrême** (efforts supramaximaux s’arrêtant avant d’atteindre la VO2max).

Les échelles de zones découpent ces mêmes domaines de façons différentes. En particulier, **« Zone 4 » ne désigne pas la même intensité selon l’échelle**, car les conventions placent **LT2** au début de Z4, à l’intérieur de Z4 ou en haut de Z4 :

| Échelle | Référence | Sous LT1 (Modéré) | Entre LT1 et LT2 (Lourd) | Au-dessus de LT2 jusqu’à pVO2max / PMA (Sévère) | Supramaximal (`> pVO2max` / PMA) | Position de LT2 |
| --- | --- | --- | --- | --- | --- | --- |
| **3 zones physiologiques** (Skinner & McLellan ; Seiler) | LT1 et LT2 | **Z1** (basse) | **Z2** (moyenne) | **Z3** (haute) | **Z3** (extrême) | **Frontière Z2 → Z3** |
| **5 zones · Seiler (2010)** | Emboîtée dans les 3 zones | **Z1 + Z2** | **Z3** | **Z4 + Z5** | Hors échelle 5 zones | **Début de Z4** (`Z3 → Z4`) |
| **5 zones · Norvégienne** (Olympiatoppen) | Repères lactate / FC | **Z1 + Z2** | **Z3 + Z4** | **Z5** | Hors échelle 5 zones | **Haut de Z4** (`Z4 → Z5`) |
| **7 zones · Coggan** (Z1–Z5 souvent utilisées comme 5 zones cyclisme) | `% FTP` (~LT2) | **Z1** (`<55 %`), **Z2** (`56–75 %`) | **Z3** (`76–90 %`), bas de **Z4** | Haut de **Z4**, **Z5** (`106–120 %`) | **Z6** anaérobie, **Z7** sprint | **Dans Z4** (`91–105 %`, encadre LT2) |
| **7 zones · ESIE de Grappe** | `% PMA` (~pVO2max) | **I1** (`40–50 %`), **I2** (`50–60 %`) | **I3** (`60–75 %`), bas de **I4** | Haut de **I4**, **I5** (`85–100 %`) | **I6** (`~110–180 %`, 30–60 s), **I7** (1–10 s) | **Dans I4** (`75–85 %`, encadre LT2) |

![Courbe de lactate cycliste illustrative alignée au-dessus de cinq échelles de zones d’entraînement sur le même axe de puissance](figures/lactate-power-zones.fr.svg)

<p class="figure-caption">Le même coureur illustratif (LT1 ≈ 200 W, V4/LT2 ≈ 256 W, pVO2max ≈ 315 W, PMA 5 min ≈ 325 W) projeté sur cinq conventions de zones courantes. La VLamax est mesurée dans un sprint supramaximal séparé d’environ 15 s (reliant I7 à I6), pas sur la courbe incrémentale.</p>

Trois règles pratiques découlent de cette comparaison :

1. **Nommer l’échelle chaque fois que l’on cite une zone.** « Zone 4 » signifie *au-dessus* de LT2 chez Seiler, *autour* de LT2 dans Coggan Z4 et Grappe I4, et *jusqu’à* LT2 dans l’échelle norvégienne.
2. **Garder en tête ce que masque le `% PMA`.** Comme l’échelle ESIE ancre chaque bande sur la PMA, deux coureurs ayant la même PMA peuvent avoir des pourcentages différents à LT1 et LT2 si leur VLamax diffère. Les bandes fixes en `% FTP` (Coggan) supposent de même une LT1 proche de 75 % de FTP, alors que ce ratio varie d’un coureur à l’autre.
3. **Ancrer les zones basses sur les seuils lorsqu’ils sont mesurés.** Utiliser LT1 et LT2 (ou la CP) pour délimiter les domaines modéré et lourd évite d’additionner l’erreur de pente de rampe et les différences individuelles de VLamax.

---

## 9. Un rapport cycliste pratique

Utiliser un rapport comme celui-ci avant d’interpréter tout changement :

```text
Coureur et date :
Exercice récent, alimentation, hydratation, maladie et fatigue :
Ergomètre ou capteur de puissance, position sur le vélo et cadence :
Échauffement, puissance initiale, durée des paliers, incréments et arrêt :
Site sanguin, type de sang, analyseur et moment du prélèvement :
Points puissance-lactate bruts et exclusions :
Méthode de seuil et modèle d’ajustement :
Méthode de mesure ou d’interpolation de V4 :
Méthode VO2peak ou VO2max, si mesurée :
Méthode CP ou MLSS, si mesurée :
Ce qui a changé depuis le précédent test comparable :
```

Puis interpréter dans cet ordre :

1. **Comparer ce qui est comparable.** Utiliser le même état du coureur, le même protocole, le même traitement sanguin et la même méthode d’analyse.
2. **Montrer la courbe brute.** Ne pas cacher les mesures derrière une ligne ajustée.
3. **Donner les valeurs absolues.** Indiquer la puissance à chaque repère nommé et le lactate à plusieurs puissances communes, pas seulement un pourcentage.
4. **Croiser les mesures.** Comparer avec CP, MLSS, performance sur le terrain, consommation d’oxygène, fréquence cardiaque et effort perçu lorsqu’ils sont disponibles.
5. **Utiliser des repères, pas des prescriptions rigides.** Les seuils aident à définir les domaines d’intensité ; l’adaptation dépend aussi de la distribution de l’entraînement et de la récupération.
6. **Confirmer les changements surprenants.** Répéter le test ou vérifier les explications liées au protocole, à la fatigue, à l’alimentation et au prélèvement avant de déclarer une adaptation.

### Erreurs fréquentes

| Erreur | Pourquoi elle induit en erreur | Meilleure pratique |
| --- | --- | --- |
| Comparer des courbes avec des durées de paliers différentes | Le protocole déplace lui-même le seuil estimé | Répéter le même protocole ou documenter explicitement la différence |
| Appeler 4 mmol/L un seuil universel | Les concentrations fixes varient entre coureurs et tests | L’appeler V4 et préciser la méthode |
| Lire la MLSS sur un seul test incrémental | La MLSS est un concept de stabilité à charge constante | Utiliser des efforts à charge constante répétés ou parler de proxy de MLSS |
| Déduire la VO2max de V4 seul | V4 reflète aussi la contribution glycolytique, la clairance et le protocole | Mesurer la consommation d’oxygène et utiliser des marqueurs complémentaires |
| Traiter la VLamax comme une mesure directe de la capacité anaérobie | Les hypothèses de sprint et de calcul affectent l’estimation | Standardiser et documenter la méthode VLamax |
| Ignorer le type de sang et le site de prélèvement | Sang total, plasma et sites de prélèvement ne sont pas interchangeables | Garder prélèvement et analyse constants |
| Ignorer la fatigue et l’exercice antérieur | Les seuils peuvent bouger avec l’état physiologique | Noter l’état et répéter dans des conditions comparables |

---

## 10. Résumé

- Une courbe de lactate est un **équilibre net dépendant du protocole** entre apparition et disparition du lactate.
- La construire avec des paliers standardisés, des prélèvements sanguins constants, des points bruts visibles et une méthode d’analyse nommée.
- V4 est un marqueur utile à concentration fixe, mais pas un seuil universel ni une mesure de VO2max.
- LT1, LT2, Dmax, MLSS et CP sont des constructions liées mais non interchangeables.
- Sur un axe de puissance, LT1, LT2 et pVO2max sont des repères en watts, tandis que VO2max et VLamax sont des débits ; la VLamax est testée lors d’un sprint supramaximal séparé et agit indirectement sur la position des seuils sous-maximaux.
- La PMA est définie comme la pVO2max, mais la puissance de pic d’un test en rampe varie fortement avec la pente et diffère du proxy de terrain de 5 minutes — ce qui déplace chaque zone en `% PMA` selon le protocole.
- Les étiquettes de zones (surtout « Zone 4 ») dépendent de la convention : LT2 marque la frontière `Z2 → Z3` en 3 zones, le début de Z4 chez Seiler, le haut de Z4 dans l’échelle norvégienne, et se situe à l’intérieur de Z4/I4 chez Coggan et Grappe ESIE.
- Les capacités aérobie et anaérobie peuvent expliquer des déplacements de courbe comme hypothèses, mais la recherche ultérieure ne valide pas une équation simple de poulies ni une interprétation à cause unique.
- Utiliser la courbe comme **repère pour de nouvelles mesures et discussions**, pas comme prescription d’entraînement autonome.

### Questions pour de prochaines notes

- De combien les seuils lactate bougent-ils pendant une sortie prolongée, et ce mouvement peut-il mesurer la durabilité de façon standardisée ?
- Quel calcul de VLamax est à la fois fiable et suffisamment spécifique physiologiquement pour la pratique cycliste ?
- Comment combiner les repères lactate avec CP, la modélisation puissance–durée et la performance réelle sans les traiter comme interchangeables ?

---

## Sources

Les passages de nage fournis pour ces notes viennent d’Olbrecht J, *The Science of Winning: Planning, Periodizing and Optimizing Swim Training*, p. 153–159. Ils servent de cadre pour les exemples de protocole, de poulies et de sprinteur, pas de validation indépendante chez les cyclistes.

- Faude O, Kindermann W, Meyer T. Lactate threshold concepts: how valid are they? *Sports Medicine*. 2009;39:469–490. [doi:10.2165/00007256-200939060-00003](https://doi.org/10.2165/00007256-200939060-00003). Nombre et validité des concepts de seuil.
- Goodwin ML, Harris JE, Hernández A, Gladden LB. Blood lactate measurements and analysis during exercise: a guide for clinicians. *Journal of Diabetes Science and Technology*. 2007;1:558–569. [PMC2769631](https://pmc.ncbi.nlm.nih.gov/articles/PMC2769631/). Apparition et disparition, prélèvement, sang total ou plasma, seuils fixes, Dmax et MLSS.
- Jamnick NA, Botella J, Pyne DB, Bishop DJ. Manipulating graded exercise test variables affects the validity of the lactate threshold and VO2peak. *PLoS ONE*. 2018;13:e0199794. [PMC6066218](https://pmc.ncbi.nlm.nih.gov/articles/PMC6066218/). Dix-sept cyclistes masculins entraînés, effets de la durée des paliers et de l’analyse, et limites d’une interprétation à test unique.
- Heuberger JAAC, Gal P, Stuurman FE, de Muinck Keizer WAS, Mejia Miranda Y, Cohen AF. Repeatability and predictive value of lactate threshold concepts in endurance sports. *PLoS ONE*. 2018;13:e0206846. [PMC6235347](https://pmc.ncbi.nlm.nih.gov/articles/PMC6235347/). Quarante-huit cyclistes masculins bien entraînés, répétabilité, prédiction de performance et différences entre concepts.
- Caen K, Poole DC, Vanhatalo A, Jones AM. Critical power and maximal lactate steady state in cycling: “Watts” the difference? *Sports Medicine*. 2024;54:2497–2513. [doi:10.1007/s40279-024-02075-4](https://doi.org/10.1007/s40279-024-02075-4). Comparaison CP–MLSS spécifique au cyclisme.
- Micheli L, Lucertini F, Grossi T, Pogliaghi S, Keir DA, Ferri Marini C. Analysis of the factors influencing the proximity and agreement between critical power and maximal lactate steady state: a systematic review and meta-analyses. *PeerJ*. 2025;13:e19060. [PMC11927562](https://pmc.ncbi.nlm.nih.gov/articles/PMC11927562/). Différence moyenne, limites d’accord et variabilité individuelle.
- Meixner B, Nusser V, Koehler K, Sablain M, Boone J, Sperlich B. Reliability of power output, maximal rate of capillary blood lactate accumulation, and phosphagen contribution time following 15-s sprint cycling in amateur cyclists. *Physiological Reports*. 2024;12:e16086. [PMC11116165](https://pmc.ncbi.nlm.nih.gov/articles/PMC11116165/). Cinquante cyclistes et effet de l’hypothèse de temps phosphagène sur la répétabilité de la VLamax.
- Quittmann OJ. Maximal lactate accumulation rate (ċLamax): current evidence and future directions for exercise testing and training. *European Journal of Applied Physiology*. Publié en ligne le 31 octobre 2025 ; 2026;126:1–36. [doi:10.1007/s00421-025-06022-7](https://doi.org/10.1007/s00421-025-06022-7). Taux expérimentaux et théoriques, validation du modèle et standardisation.
- Faude O, Ledergerber R, Meyer T, Roecker K, Königstein K. Lactate thresholds in sports medicine—an updated physiological perspective on endurance exercise. *German Journal of Sports Medicine*. Publié en ligne le 25 novembre 2026 ;77:11–16. [doi:10.5960/dzsm.2026.683](https://www.germanjournalsportsmedicine.com/current-issue/online-publications/lactate-thresholds-in-sports-medicine-an-updated-physiological-perspective-on-endurance-exercise). Interprétation contemporaine, prudence méthodologique, seuils dynamiques et repères d’entraînement.
- Bentley DJ, Newell J, Bishop D. Incremental exercise test design and analysis: implications for performance diagnostics in endurance athletes. *Sports Medicine*. 2007;37:575–586. [doi:10.2165/00007256-200737070-00002](https://doi.org/10.2165/00007256-200737070-00002). Effet de la durée des paliers et de la conception du test incrémental sur la puissance de pic et la prescription d’entraînement.
- Seiler S. What is best practice for training intensity and duration distribution in endurance athletes? *International Journal of Sports Physiology and Performance*. 2010;5:276–291. [doi:10.1123/ijspp.5.3.276](https://doi.org/10.1123/ijspp.5.3.276). Le cadre physiologique à 3 zones et l’échelle à 5 zones emboîtée.
- Pinot J, Grappe F. Determination of Maximal Aerobic Power from the Record Power Profile to improve cycling training. *Journal of Science and Cycling*. 2014;3(1):26–32. [Article JSC](https://jsc-journal.com/index.php/JSC/article/view/59). MAP de terrain et temps limite (`TMAP`) chez 28 cyclistes compétiteurs.
- Luttikholt H, Jones AM. Effect of protocol on peak power output in continuous incremental cycle exercise tests. *European Journal of Applied Physiology*. 2022;122:757–768. [doi:10.1007/s00421-021-04880-5](https://doi.org/10.1007/s00421-021-04880-5). Sensibilité au protocole de `Wpeak` sur 36 tests incrémentaux et paliers approchant `pVO2max`.
- Azevedo RA, Fleitas-Paniagua PR, Trpcic M, Iannetta D, Millet GY, Murias JM. Different ramp-incremental slopes elicit similar V̇O2max and fatigability profiles in females and males despite differences in peak power output. *Journal of Applied Physiology*. 2023;135:109–120. [doi:10.1152/japplphysiol.00090.2023](https://doi.org/10.1152/japplphysiol.00090.2023). Même VO2max sur des rampes de 15, 30 et 45 W/min malgré un écart de 65 W sur la puissance de pic.
