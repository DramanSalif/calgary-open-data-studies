#### Contexte et objectif

Une entreprise par abonnement surveille de près sa clientèle : qui en fait partie, depuis combien
de temps, quels renouvellements approchent et d'où viennent les nouveaux clients. La même lecture
s'applique à toute clientèle qui se renouvelle selon un cycle : licences de logiciels,
adhésions, contrats d'entretien, ou les permis d'entreprise de la Ville de Calgary, que chaque
entreprise titulaire renouvelle chaque année.

Cette démo construit ce portrait de la santé de la clientèle à partir des données ouvertes de la
Ville sur les permis d'entreprise, et dit tout aussi clairement ce que ces données ne peuvent pas
révéler. Un taux d'attrition exige de savoir qui est parti, et ce jeu de données ne liste que
ceux qui sont toujours là.

*Ceci est un projet de démonstration. Il a été réalisé à partir de données ouvertes publiques
pour illustrer la méthode; ce n'est pas un travail effectué pour la Ville de Calgary. Chaque
chiffre ci-dessous provient des données publiées par la Ville et peut être reproduit avec le
script indiqué sous Limites et reproductibilité.*

#### Données

| | |
|---|---|
| **Jeu de données** | Calgary Business Licenses, Portail de données ouvertes de la Ville de Calgary, jeu de données `vdjc-pybd` |
| **Couverture** | Tous les permis actifs à la date de l'instantané : 23 373 permis répartis dans 274 districts communautaires. Le jeu de données liste les entreprises qui ont un local; il ne contient aucune entreprise à domicile. |
| **Champs utilisés** | Statut du permis, type(s) de permis, district, date de première délivrance, date d'expiration. Les noms commerciaux et les adresses n'ont pas été téléchargés : l'analyse n'en a pas besoin. |
| **Instantané** | Téléchargé le 2026-12-25 et conservé avec l'analyse, pour que les chiffres restent fixes |

#### Méthode

1. **Statut.** Chaque permis est soit *en règle* (délivré, ou renouvelé et délivré), soit *en
   cycle de renouvellement* (renouvellement en attente, renouvellement facturé ou avis de
   renouvellement envoyé), soit en déménagement, soit en fermeture. Un permis en cycle de
   renouvellement dont la date d'expiration est passée est compté comme en retard.
2. **Âge de la clientèle.** L'âge d'une entreprise est le temps écoulé depuis la première
   délivrance de son permis. 1 972 entreprises plus anciennes portent toutes la même date de
   première délivrance héritée (1er juin 2001), parce que les dossiers de la Ville ne remontent pas
   plus loin. Elles comptent dans « 10 ans ou plus », mais sont exclues du graphique par année de
   début.
3. **Charge de renouvellement.** Les permis qui expirent dans chacun des 12 prochains mois,
   selon que le cycle de renouvellement a commencé ou non.
4. **Segments.** Par type de permis (39 % des entreprises détiennent plus d'un type et comptent
   dans chacun) et par district, en ne gardant que les groupes d'au moins 100 permis : 37 types
   et 68 districts. La part des permis délivrés pour la première fois au cours des deux dernières
   années indique où la clientèle est la plus récente.

#### Résultats

**Une clientèle saine et en règle.** 80 % des permis sont en règle et 19 % sont en cycle de
renouvellement. Seuls 50 permis, soit 0,2 %, ont dépassé leur date d'expiration sans
renouvellement terminé. 183 entreprises déménagent et 4 ferment.

**Une clientèle jeune.** La moitié des entreprises titulaires d'un permis aujourd'hui ont moins de
5,4 ans; le quart ont obtenu leur premier permis au cours des deux dernières années. Seulement
32 % détiennent un permis depuis dix ans ou plus. Comptée par année de début, la clientèle monte
en flèche : 707 des entreprises actuelles ont commencé en 2016, 959 en 2019, 1 827 en 2023,
2 578 en 2025 et 3 277 en 2026.

Cette courbe ascendante mêle deux effets qu'un seul instantané ne peut pas séparer : plus
d'entreprises qui ouvrent chaque année, et des cohortes plus anciennes qui s'amenuisent à mesure
que des entreprises ferment. Une courbe abrupte peut signifier une ville en plein essor ou un
taux d'échec élevé, et ces données ne peuvent pas dire lequel.

**Un calendrier de renouvellement prévisible.** Environ 1 750 à 2 000 permis arrivent à
renouvellement chaque mois d'avril à novembre 2027, avec une pointe de 2 017 en octobre. La Ville
lance le cycle de renouvellement environ trois mois à l'avance : presque tous les permis qui
expirent en janvier et en février sont déjà facturés ou en attente, les deux tiers de ceux de
mars le sont, et aucun à partir d'avril. 4 698 renouvellements arrivent à échéance dans les
90 prochains jours. (Le premier et le dernier mois du graphique sont partiels : la période va du
25 décembre 2026 au 24 décembre 2027.)

**Où se trouvent les nouvelles entreprises.** La part des permis de moins de deux ans varie
beaucoup selon le type, de 44 % pour les entrepreneurs qui n'ont pas besoin de permis provincial
à 14 % pour les entrepreneurs titulaires d'un permis provincial.

| Type de permis | Permis actifs | Moins de 2 ans | Âge médian |
|---|---|---|---|
| Entrepreneur (aucun permis provincial requis) | 1 676 | 44 % | 2,5 ans |
| Service personnel | 2 140 | 36 % | 3,2 ans |
| Centre de massage (commercial) | 941 | 32 % | 3,9 ans |
| Restauration, local avec places assises | 3 583 | 25 % | 5,4 ans |
| Détaillant, local | 7 514 | 22 % | 5,9 ans |
| Grossiste | 2 013 | 18 % | 7,8 ans |
| Fabricant | 1 636 | 17 % | 8,3 ans |
| Entrepreneur (titulaire d'un permis provincial) | 1 058 | 14 % | 13,3 ans |
| Tous les permis | 23 373 | 25 % | 5,4 ans |

La même division apparaît selon le lieu. Dans les districts en forte croissance en périphérie de
la ville, la clientèle est récente : 53 % des 310 permis de Stoney 3 et 42 % des 436 de Westwinds
ont moins de deux ans, tout comme environ 45 % de ceux de West Springs et de Sage Hill. Des
secteurs établis de longue date comme Eastfield, East Fairview Industrial et Valleyfield ont un
âge médian des entreprises proche de dix ans. Les plus grands districts d'affaires se situent
près de la moyenne de la ville : Beltline (1 013 permis, 27 % récents), le centre-ville
commercial, Downtown Commercial Core (905, 31 %), et Foothills (902, 21 %).

#### Limites et reproductibilité

- **Aucun taux d'attrition, à dessein.** Les permis échus et fermés quittent le jeu de données
  presque aussitôt (seuls 50 permis en retard restent visibles), et le portail ne conserve aucun
  historique. Tout « taux de rétention » calculé à partir de cet instantané serait inventé. Une
  clientèle jeune est compatible avec un roulement élevé, mais elle n'en est pas la preuve.
- **Locaux seulement.** Les entreprises à domicile ne figurent pas dans le jeu de données : ce
  portrait couvre les commerces, bureaux et entreprises industrielles, et non toutes les
  entreprises de Calgary.
- **Un permis n'est pas une entreprise.** Une entreprise peut détenir plusieurs types de permis
  et compte dans chacun dans le tableau par type; les lignes de ce tableau totalisent donc plus
  de 23 373.
- **Les étapes de renouvellement sont celles de la Ville.** « Renouvellement en attente » est lu
  ici comme « en cycle de renouvellement », parce que presque tous ces permis n'ont pas encore
  atteint leur date d'expiration.

L'analyse tient en un seul script Python (pandas, NumPy, matplotlib) qui télécharge les données,
conserve l'instantané, calcule chaque chiffre cité ici et trace les graphiques :
`docs/open-data-demos/business-licences/build.py` dans le [dépôt public](https://github.com/DramanSalif/calgary-open-data-studies).

#### Recommandations

- **Commencer à conserver des instantanés.** Enregistrer le jeu de données une fois par mois ne
  coûte rien et, en un an, transforme ce portrait ponctuel en véritable rétention par cohorte :
  qui a renouvelé, qui a laissé expirer son permis, et après combien de temps. Le même conseil
  vaut pour toute entreprise dont les systèmes écrasent le statut des clients au lieu d'en
  conserver l'historique.
- **Concentrer les rappels de renouvellement là où la clientèle est la plus récente.** Les
  entrepreneurs sans permis provincial, les services personnels et les centres de massage ont la
  clientèle la plus jeune. Dans la plupart des entreprises par abonnement, le premier
  renouvellement est le moment où les clients risquent le plus de partir : c'est donc dans ces
  segments que les rappels et le soutien rapportent le plus.
- **Planifier la capacité de renouvellement à partir du calendrier.** Avec 1 750 à 2 000
  renouvellements par mois et une facturation trois mois à l'avance, le personnel et les
  campagnes de rappel peuvent être planifiés un trimestre à l'avance.
- **Surveiller les districts de la périphérie.** Stoney 3, Westwinds, West Springs et Sage Hill
  sont les endroits où les nouvelles entreprises se concentrent; c'est là que les services de
  soutien aux nouvelles entreprises compteront le plus.

Un portrait de la santé de la clientèle n'a pas besoin de données parfaites pour être utile. Il
doit dire clairement ce que signifie chaque chiffre, et ce que les données ne peuvent pas montrer.
