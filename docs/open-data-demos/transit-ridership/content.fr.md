#### Contexte et objectif

Toute organisation qui doit avoir sa capacité en place avant l'arrivée de la demande fait face à
la même question de planification. Un détaillant garnit ses tablettes, un centre d'appels
planifie ses équipes, une société de transport établit l'horaire de ses autobus et de ses trains.
Tous ont besoin de savoir quelle demande prévoir le mois prochain, le mois suivant, et à quel
point ce chiffre est fiable.

Cette démo répond à cette question pour Calgary Transit, à partir des chiffres mensuels
d'achalandage publiés par la Ville elle-même. C'est un cas difficile : la pandémie a rompu la
série en 2020, et une prévision honnête doit donc décider quelle partie du passé décrit encore
l'avenir.

*Ceci est un projet de démonstration. Il a été réalisé à partir de données ouvertes publiques
pour illustrer la méthode; ce n'est pas un travail effectué pour la Ville de Calgary ni pour
Calgary Transit. Chaque chiffre ci-dessous provient des données publiées par la Ville et peut être
reproduit avec le script indiqué sous Limites et reproductibilité.*

#### Données

| | |
|---|---|
| **Jeu de données** | Calgary Transit Ridership (2007 - 2025), Portail de données ouvertes de la Ville de Calgary, jeu de données `iema-jbc4` |
| **Couverture** | Mensuelle, de janvier 2007 à juin 2025 : 222 mois. Les lignes de juillet à septembre 2025 existent, mais sont encore vides. |
| **Mesures utilisées** | Achalandage total; montées dans le CTrain et dans les autobus (depuis 2010); achalandage par titre de transport |
| **Instantané** | Téléchargé le 2026-12-25 et conservé avec l'analyse, pour que les chiffres restent fixes |

L'achalandage compte les déplacements payés par titre de transport, alors que les montées comptent
chaque fois qu'une personne monte dans un véhicule : un déplacement avec une correspondance compte
donc pour un déplacement et deux montées. Les deux mesures servent à des questions différentes
ci-dessous et ne sont jamais mélangées.

#### Méthode

1. **Choc et reprise.** Chaque mois depuis janvier 2020 est comparé au même mois civil de 2019,
   la dernière année normale, pour que la comparaison ne soit pas faussée par les saisons.
2. **Profil saisonnier.** Pour chaque mois civil, l'achalandage est divisé par la moyenne
   mensuelle de son année. La moyenne de ce ratio sur 2010 à 2019 donne la forme de l'année
   avant la pandémie; sa moyenne sur 2023 et 2024 donne la forme de l'année après la reprise.
3. **Trois méthodes de prévision**, chacune n'utilisant que les données connues au moment de
   la prévision :
   - *Naïve saisonnière* : le mois de l'an prochain égale le même mois de cette année.
   - *Niveau × saison* : la moyenne des 12 derniers mois, modulée par un profil saisonnier.
   - *Tendance × saison* : une droite ajustée à la série désaisonnalisée depuis septembre 2022
     (une fois les écoles et les bureaux revenus à la normale), modulée par un profil saisonnier.
4. **Test sur une année mise de côté.** Chaque méthode a prévu la période de juillet 2024 à juin
   2025 à partir des données jusqu'à juin 2024, et a été évaluée selon son erreur absolue moyenne
   en pourcentage (MAPE) par rapport à ce qui s'est réellement passé. Le profil saisonnier a
   aussi été testé de trois façons : avant la pandémie, 2023 seulement, et un mélange des deux.
5. **Prévision.** La méthode gagnante, réajustée sur toutes les données jusqu'à juin 2025,
   projette la période de juillet 2025 à décembre 2026. La fourchette qui l'entoure est l'écart
   réel des erreurs mensuelles de l'année mise de côté : elle reflète donc les erreurs que cette
   méthode a réellement commises, et non une distribution supposée.

#### Résultats

**Le choc et la longue remontée.** L'achalandage a culminé à 110,2 millions de déplacements en
2014 et s'établissait à 106,5 millions en 2019. En avril 2020, il est tombé à 1,28 million de
déplacements, soit 14 % d'avril 2019. La reprise a pris des années, pas des mois : 2021 a été
plus faible que 2020 (31,3 millions contre 50,9 millions), l'achalandage a atteint pour la
première fois 90 % du mois correspondant de 2019 en août 2023, et l'a égalé pour la première fois
en août 2024. L'année 2024 s'est terminée à 101,1 millions de déplacements, **95 % de 2019**.

**La reprise plafonne.** Le premier semestre de 2025 a été **inférieur de 3 % au premier
semestre de 2024** et de 8 % à 2019. Depuis la pandémie, seuls trois mois ont égalé leur niveau
de 2019 (août 2024, octobre 2024 et mai 2025). Pour la planification, la question n'est donc plus
« quand reviendrons-nous à la normale? », mais « quelle est la nouvelle normale? »

**La forme de l'année a changé.** Avant la pandémie, août était le mois calme, à 84 % d'un mois
moyen, et octobre le plus achalandé, à 109 %. En 2023 et 2024, le creux d'août était beaucoup
moins prononcé (92 %) et la pointe d'automne plus marquée : septembre à 114 %, octobre à 117 %.
Avril est devenu un mois faible (93 %). Dans l'ensemble, l'écart entre le mois le plus achalandé
et le plus calme s'est légèrement resserré, de 1,30 à 1,26. Une prévision qui réutilise l'ancienne
forme saisonnière sous-estimera septembre et octobre et surestimera l'été.

**Les usagers ont changé, eux aussi.** Entre 2019 et 2024, les laissez-passer mensuels pour
adultes et jeunes sont passés de 45 % à 32 % de l'achalandage par titre de transport, tandis que
les laissez-passer à faible revenu sont passés de 24 % à 32 %, et les paiements comptant et
billets à l'unité de 10 % à 15 %. Moins d'usagers s'engagent pour un mois; plus d'usagers paient
au fur et à mesure. Le CTrain assurait 52 % des montées en 2010, 56 % en 2019 et 57 % en 2024.

| Titre de transport | 2019 | 2024 |
|---|---|---|
| Laissez-passer mensuels (adultes et jeunes) | 45 % | 32 % |
| Laissez-passer à faible revenu | 24 % | 32 % |
| Comptant et billets à l'unité | 10 % | 15 % |
| U-Pass (études postsecondaires) | 9 % | 11 % |
| Carnets de billets | 8 % | 4 % |
| Laissez-passer pour aînés | 3 % | 5 % |
| Laissez-passer d'un jour | 1 % | 1 % |

**À quelle prévision se fier.** Sur l'année mise de côté :

| Méthode | Profil saisonnier | Erreur mensuelle moyenne |
|---|---|---|
| Niveau × saison | 2023 seulement | **4,8 %** |
| Niveau × saison | Mélange | 5,6 % |
| Niveau × saison | Avant la pandémie | 6,6 % |
| Naïve saisonnière | (aucun) | 7,8 % |
| Tendance × saison | 2023 seulement | 19,8 % |
| Tendance × saison | Avant la pandémie | 16,9 % |

La méthode qui prolongeait la tendance de la reprise a été de loin la pire, avec un écart de
17 % à 20 % par mois. Elle supposait que la remontée de 2022–2023 se poursuivrait, ce qui ne
s'est pas produit. La meilleure méthode ne faisait aucune hypothèse de tendance : elle prenait le
niveau récent et lui appliquait le profil saisonnier le plus récent. Ses écarts mensuels allaient
de 5,4 % trop haut (novembre 2024) à 10,8 % trop bas (avril 2025).

**La prévision.** Réajustée sur les données jusqu'à juin 2025, la méthode projette environ
**51,3 millions de déplacements de juillet à décembre 2025** et **99,7 millions pour 2026**, soit
1,5 % de moins qu'en 2024. Le mois le plus achalandé de 2026 est octobre (environ 9,7 millions de
déplacements) et le plus calme, août (environ 7,7 millions). D'après l'année mise de côté, un mois
donné pourrait se situer d'environ 5 % sous sa prévision à 11 % au-dessus.

#### Limites et reproductibilité

- **La prévision est une base de planification, pas une prédiction des décisions.** Des
  changements de tarifs, des ajouts de service comme la ligne verte (Green Line) ou un retour au
  bureau la feraient bouger. La méthode n'intègre volontairement aucune tendance; elle aura donc
  quelques mois de retard sur toute croissance réelle.
- **Une seule année mise de côté est un petit test.** Douze erreurs mensuelles suffisent pour
  classer des méthodes aussi différentes que celles-ci, pas pour départager les plus proches.
- **Les données s'arrêtent en juin 2025.** Quand la Ville remplira les mois suivants, relancer
  le script mettra à jour chaque chiffre de cette page.
- **Les parts par titre de transport** sont des parts de l'achalandage que la Ville attribue aux
  titres de transport, et non de l'achalandage total. Les laissez-passer à faible revenu
  regroupent les produits à faible revenu pour adultes, jeunes et aînés; les laissez-passer pour
  aînés ne comprennent que le produit régulier, pour que rien ne soit compté deux fois.

L'analyse tient en un seul script Python (pandas, NumPy, matplotlib) qui télécharge le jeu de
données, conserve l'instantané, calcule chaque chiffre cité ici et trace les graphiques :
`docs/open-data-demos/transit-ridership/build.py` dans le [dépôt public](https://github.com/DramanSalif/calgary-open-data-studies).

#### Recommandations

- **Planifier à partir du niveau récent, pas de la tendance de la reprise.** La méthode fondée
  sur la tendance a échoué nettement sur l'année mise de côté. Ne la reconsidérer que si plusieurs
  mois consécutifs dépassent la prévision.
- **Utiliser la forme saisonnière d'après la pandémie.** Prévoir le personnel et les horaires
  pour une pointe de septembre–octobre plus marquée et un mois d'août plus doux que ne le
  suggère le calendrier d'avant 2020.
- **Suivre la répartition des titres de transport comme indicateur avancé.** Le passage des
  laissez-passer mensuels au paiement à l'usage et aux laissez-passer à faible revenu indique
  que les usagers se déplacent moins régulièrement. Cela compte pour la planification des revenus,
  même là où le nombre total de déplacements se maintient.
- **Relancer l'analyse chaque mois.** Le script prend quelques secondes, et une prévision mise à
  jour à l'arrivée de chaque mois vaut bien plus qu'une prévision précise faite une fois par an.

La même approche (un profil saisonnier, un niveau récent, un test honnête sur des données mises
de côté et une fourchette tirée d'erreurs réelles) s'applique directement à la planification des
stocks, du personnel et du volume d'appels de toute entreprise dont la demande est saisonnière.
