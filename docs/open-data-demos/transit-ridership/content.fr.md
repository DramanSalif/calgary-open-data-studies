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

*Correction du 28 décembre 2026. Une version précédente affirmait que les usagers délaissaient les
laissez-passer pour payer à l'usage, que la reprise plafonnait et que la prévision se trompait de 4,8 % par
mois. Ces affirmations n'ont pas résisté à la vérification. Le texte, le profil saisonnier et la prévision
sont corrigés. Voir Limites.*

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
2. **Profil saisonnier.** L'achalandage de chaque mois est divisé par la moyenne des 12 mois qui l'entourent.
   Ainsi, la reprise elle-même ne passe pas pour une saison. La forme d'avant la pandémie est la moyenne de
   janvier 2010 à août 2019; la forme récente, celle de 2023 et 2024.
3. **Trois méthodes de prévision**, chacune n'utilisant que les données connues au moment de
   la prévision :

    - *Naïve saisonnière* : le mois de l'an prochain égale le même mois de cette année.
    - *Niveau × saison* : la moyenne des 12 derniers mois, modulée par un profil saisonnier.
    - *Tendance × saison* : une droite ajustée à la série désaisonnalisée depuis septembre 2022
      (une fois les écoles et les bureaux revenus à la normale), modulée par un profil saisonnier.

4. **Test à partir de sept dates.** Chaque méthode a fait une prévision de 12 mois à partir de la fin de chaque
   mois, de décembre 2023 à juin 2024, avec les seules données antérieures. Elle a été évaluée selon son erreur
   absolue moyenne en pourcentage (MAPE) par rapport à ce qui s'est passé. Trois profils saisonniers ont été
   essayés : avant la pandémie, la dernière année disponible, et un mélange des deux.
5. **Prévision.** La méthode dont l'erreur moyenne est la plus faible, réajustée sur toutes les données jusqu'à
   juin 2025, projette la période de juillet 2025 à décembre 2026. La fourchette qui l'entoure contient les
   80 % centraux de ses erreurs mensuelles d'essai.

#### Résultats

**Le choc et la longue remontée.** L'achalandage a culminé à 110,2 millions de déplacements en
2014 et s'établissait à 106,5 millions en 2019. En avril 2020, il est tombé à 1,28 million de
déplacements, soit 14 % d'avril 2019. La reprise a pris des années, pas des mois : 2021 a été
plus faible que 2020 (31,3 millions contre 50,9 millions), l'achalandage a atteint pour la
première fois 90 % du mois correspondant de 2019 en août 2023, et l'a égalé pour la première fois
en août 2024. L'année 2024 s'est terminée à 101,1 millions de déplacements, **95 % de 2019**.

**La croissance a ralenti, avec un creux marqué.** Les 12 derniers mois, jusqu'à juin 2025, ont atteint
99,7 millions de déplacements, 2,6 % de plus que les 12 mois précédents. Le premier semestre de 2025 a été
inférieur de 3 % à celui de 2024, mais février (−20 %) et mars (−9 %) l'expliquent : les quatre autres mois
réunis étaient supérieurs de 3,3 %. Les données n'expliquent pas ce creux. Depuis la pandémie, seuls trois mois
ont égalé leur niveau de 2019 (août 2024, octobre 2024 et mai 2025).

**Août est moins calme et septembre plus achalandé.** Avant la pandémie, août était à 84 % d'un mois moyen. En
2023 et 2024, il était à environ 90 %, au-dessus de toutes les années de 2010 à 2019. Septembre est passé de
108 % à 111 %, lui aussi au-dessus de cet intervalle. Octobre est moins clair : ordinaire en 2023 (108 %) et
très élevé en 2024 (121 %). Deux années ne suffisent pas pour dire que le reste du calendrier a changé.

**Les usagers ont gardé leurs laissez-passer, mais ceux-ci ont changé.** Entre 2019 et 2024, les
laissez-passer mensuels réguliers pour adultes et jeunes sont passés de 45 % à 32 % de l'achalandage par titre
de transport, tandis que les laissez-passer à faible revenu sont passés de 24 % à 32 %. Tous les laissez-passer
réunis ont à peine bougé, de 81 % à 80 %. Parmi les usagers qui paient à l'usage, le comptant et les billets à
l'unité sont passés de 10 % à 15 % pendant que les carnets de billets passaient de 8 % à 4 %; ensemble, ils sont
passés de 19 % à 20 %. Le CTrain assurait 52 % des montées en 2010, 56 % en 2019 et 57 % en 2024.

| Titre de transport | 2019 | 2024 |
|---|---|---|
| Laissez-passer mensuels (adultes et jeunes) | 45 % | 32 % |
| Laissez-passer à faible revenu | 24 % | 32 % |
| Comptant et billets à l'unité | 10 % | 15 % |
| U-Pass (études postsecondaires) | 9 % | 11 % |
| Carnets de billets | 8 % | 4 % |
| Laissez-passer pour aînés | 3 % | 5 % |
| Laissez-passer d'un jour | 1 % | 1 % |

**À quelle prévision se fier.** Erreur moyenne à partir des sept dates :

| Méthode | Profil saisonnier | Erreur mensuelle moyenne |
|---|---|---|
| Niveau × saison | Mélange | **7,7 %** |
| Niveau × saison | Dernière année | 7,7 % |
| Niveau × saison | Avant la pandémie | 8,0 % |
| Naïve saisonnière | (aucun) | 9,5 % |
| Tendance × saison | N'importe lequel des trois | 15 % |

La méthode qui prolongeait la tendance de la reprise a été la pire à partir des sept dates. Elle supposait que
la remontée amorcée en 2022 se poursuivrait au même rythme, ce qui ne s'est pas produit. La meilleure méthode ne
faisait aucune hypothèse de tendance : elle prenait le niveau récent et le modulait selon la saison. Le choix du
profil saisonnier a eu peu d'effet.

**La prévision.** Réajustée sur les données jusqu'à juin 2025, la méthode projette environ
**49,8 millions de déplacements de juillet à décembre 2025** et **99,7 millions pour 2026**, soit
1,5 % de moins qu'en 2024. Le mois le plus achalandé de 2026 est octobre (environ 9,2 millions de
déplacements) et le plus calme, août (environ 7,2 millions). Huit erreurs mensuelles d'essai sur dix se
situaient entre 2 % sous la prévision et 16 % au-dessus; les plus grandes étaient de 13 % en dessous et de 24 %
au-dessus.

#### Limites et reproductibilité

- **La prévision est une base de planification, pas une prédiction des décisions.** Des
  changements de tarifs, des ajouts de service comme la ligne verte (Green Line) ou un retour au
  bureau la feraient bouger. La méthode n'intègre volontairement aucune tendance; elle aura donc
  quelques mois de retard sur toute croissance réelle.
- **La fourchette penche vers le haut.** La plupart des prévisions d'essai étaient trop basses, parce que la
  reprise se poursuivait au moment des premières. Si la croissance a ralenti, le haut de la fourchette est moins
  probable.
- **Les sept tests se chevauchent.** Ils partagent plusieurs des mêmes mois et comptent donc moins que sept
  tests distincts. Ils départagent la méthode de la tendance et les autres, mais pas les trois profils saisonniers.
- **Les données s'arrêtent en juin 2025.** Quand la Ville remplira les mois suivants, relancer
  le script mettra à jour chaque chiffre de cette page.
- **Les parts par titre de transport** sont des parts de l'achalandage que la Ville attribue aux
  titres de transport, et non de l'achalandage total. Les laissez-passer à faible revenu
  regroupent les produits à faible revenu pour adultes, jeunes et aînés; les laissez-passer pour
  aînés ne comprennent que le produit régulier, pour que rien ne soit compté deux fois.

- **Ce qui a été corrigé (28 décembre 2026).** La première version ne comptait que les laissez-passer mensuels
  réguliers quand elle disait que les usagers délaissaient les laissez-passer. Elle mesurait les saisons par
  rapport à la moyenne de l'année civile, ce qui mêlait la reprise à la pointe d'automne. Elle choisissait et
  évaluait aussi la prévision sur la même année, ce qui faisait paraître l'erreur plus petite (4,8 %).

L'analyse tient en un seul script Python (pandas, NumPy, matplotlib) qui télécharge le jeu de
données, conserve l'instantané, calcule chaque chiffre cité ici et trace les graphiques :
`docs/open-data-demos/transit-ridership/build.py` dans le [dépôt public](https://github.com/DramanSalif/calgary-open-data-studies).

#### Recommandations

- **Planifier à partir du niveau récent, pas de la tendance de la reprise.** La méthode fondée sur la tendance a
  été la pire à partir de chaque date. Ne la reconsidérer que si plusieurs mois consécutifs dépassent la
  prévision.
- **Prévoir un mois d'août et un mois de septembre plus achalandés** que ne le suggère le calendrier d'avant 2020,
  et attendre d'autres années avant de modifier le reste du plan saisonnier.
- **Suivre le passage aux laissez-passer à faible revenu.** Ils représentent maintenant autant de déplacements que
  les laissez-passer mensuels réguliers. Cela compte pour la planification des revenus, même là où le nombre total
  de déplacements se maintient.
- **Chercher ce qui s'est passé en février et en mars 2025** avant de voir une tendance dans le premier semestre.
- **Relancer l'analyse chaque mois.** Le script prend quelques secondes, et une prévision mise à
  jour à l'arrivée de chaque mois vaut bien plus qu'une prévision précise faite une fois par an.

La même approche (un profil saisonnier, un niveau récent, un test à partir de plusieurs dates et une fourchette tirée d'erreurs réelles) s'applique directement à la planification des
stocks, du personnel et du volume d'appels de toute entreprise dont la demande est saisonnière.
