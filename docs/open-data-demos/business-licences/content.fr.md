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

*Correction du 28 décembre 2026. Une version précédente affirmait que les renouvellements étaient facturés trois
mois à l'avance, que seuls 50 permis avaient dépassé leur date d'expiration et que les nouvelles entreprises se
concentraient en périphérie. Ces énoncés sont corrigés. Le nombre de permis, les âges et les graphiques n'ont pas
changé. Voir Limites.*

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
   première délivrance héritée (1er juin 2001), apparemment une valeur par défaut pour les anciens dossiers. Elles comptent dans « 10 ans ou plus », mais sont exclues du graphique par année de
   début.
3. **Charge de renouvellement.** Les permis qui expirent dans chacun des 12 prochains mois,
   selon que le cycle de renouvellement a commencé ou non.
4. **Segments.** Par type de permis (39 % des entreprises détiennent plus d'un type et comptent
   dans chacun) et par district, en ne gardant que les groupes d'au moins 100 permis : 37 types
   et 68 districts. La part des permis délivrés pour la première fois au cours des deux dernières
   années indique où la clientèle est la plus récente.

#### Résultats

**Une clientèle en règle pour l'essentiel.** 80 % des permis sont en règle et 19 % sont en cycle de
renouvellement. 146 permis, soit 0,6 %, ont dépassé leur date d'expiration : 85 appartiennent à des entreprises qui
déménagent, 50 sont en cycle de renouvellement et 11 ont un autre statut. La moitié des 146 ont expiré il y a plus de
300 jours. En tout, 183 entreprises déménagent et 4 ferment.

**Une clientèle jeune.** La moitié des entreprises titulaires d'un permis aujourd'hui ont moins de
5,4 ans; le quart ont obtenu leur premier permis au cours des deux dernières années. Seulement
32 % détiennent un permis depuis dix ans ou plus. Comptée par année de début, la clientèle monte
en flèche : 707 des entreprises actuelles ont commencé en 2016, 959 en 2019, 1 827 en 2023,
2 578 en 2025 et 3 277 en 2026.

Le groupe le plus récent demande de la prudence : 14 % des permis ont moins d'un an, et la plupart n'ont pas encore
connu de renouvellement. Certains disparaîtront donc au premier.

Cette courbe ascendante mêle deux effets qu'un seul instantané ne peut pas séparer : plus
d'entreprises qui ouvrent chaque année, et des cohortes plus anciennes qui s'amenuisent à mesure
que des entreprises ferment. Une courbe abrupte peut signifier une ville en plein essor ou un
taux d'échec élevé, et ces données ne peuvent pas dire lequel.

**Un calendrier de renouvellement prévisible.** Environ 1 750 à 2 000 permis arrivent à
renouvellement chaque mois d'avril à novembre 2027, avec une pointe de 2 017 en octobre. Les permis entrent dans le cycle jusqu'à environ 85 jours avant l'expiration, et la facture suit plus tard : 45 jours
avant, selon la Ville, et 95 % des permis facturés ici expirent d'ici 40 jours. Presque tous les permis qui expirent
en janvier et en février sont déjà dans le cycle, les deux tiers de ceux de mars le sont, et presque aucun à partir
d'avril. 4 698 renouvellements arrivent à échéance dans les 90 prochains jours. (Le premier et le dernier mois du
graphique sont partiels : la période va du 25 décembre 2026 au 24 décembre 2027. Les prochains mois paraissent aussi
plus faibles parce que 1 620 permis expirent maintenant dans plus d'un an, la plupart déjà renouvelés d'avance.)

**Où se trouvent les nouvelles entreprises.** La part des permis de moins de deux ans varie
beaucoup selon le type, de 44 % pour les entrepreneurs qui n'ont pas besoin de permis provincial
à 14 % pour les entrepreneurs titulaires d'un permis provincial.

Les entrepreneurs qui n'ont pas besoin de permis provincial se distinguent aussi autrement : 492 des permis actuels
datent de 2026, contre 245 de 2025. Un tel bond pourrait venir d'un changement de règle ou de dossier autant que de la
croissance, et les données ne le disent pas.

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

La même division apparaît selon le lieu, mais sans tendance simple. Les clientèles les plus récentes se trouvent à
Stoney 3 (53 % des 310 permis ont moins de deux ans), West Springs (46 %), Sage Hill (45 %) et Westwinds (42 % des
436), tous loin du centre. Pourtant, South Calgary (38 %) et West Hillhurst (34 %), près du centre, figurent aussi
parmi les huit premiers. Des secteurs plus anciens comme Eastfield, East Fairview Industrial et Valleyfield ont un âge
médian des entreprises proche de dix ans. Les plus grands districts d'affaires se situent près de la moyenne de la
ville : Beltline (1 013 permis, 27 % récents), le centre-ville commercial, Downtown Commercial Core (905, 31 %), et
Foothills (902, 21 %).

#### Limites et reproductibilité

- **Aucun taux d'attrition, à dessein.** Le portail ne conserve aucun historique, et les données ne montrent ni
  quand ni pourquoi un permis en sort. Certains y restent longtemps après leur expiration. Tout « taux de
  rétention » calculé à partir de cet instantané serait inventé. Une clientèle jeune est compatible avec un roulement
  élevé, mais elle n'en est pas la preuve.
- **Locaux seulement.** Les entreprises à domicile ne figurent pas dans le jeu de données : ce
  portrait couvre les commerces, bureaux et entreprises industrielles, et non toutes les
  entreprises de Calgary.
- **Un permis n'est pas une entreprise.** Une entreprise peut détenir plusieurs types de permis
  et compte dans chacun dans le tableau par type; les lignes de ce tableau totalisent donc plus
  de 23 373.
- **Les étapes de renouvellement sont celles de la Ville.** « Renouvellement en attente » est lu
  ici comme « en cycle de renouvellement », parce que presque tous ces permis n'ont pas encore
  atteint leur date d'expiration.

- **Ce qui a été corrigé (28 décembre 2026).** La première version prenait le début du cycle de renouvellement pour la
  date de facturation, ne comptait les permis expirés que dans ce cycle, affirmait que les permis échus quittent les
  données presque aussitôt et décrivait les nouvelles entreprises comme un phénomène de périphérie. Elle affirmait
  aussi que les clients risquent le plus de partir au premier renouvellement, ce que ces données ne peuvent pas montrer.

L'analyse tient en un seul script Python (pandas, NumPy, matplotlib) qui télécharge les données,
conserve l'instantané, calcule chaque chiffre cité ici et trace les graphiques :
`docs/open-data-demos/business-licences/build.py` dans le [dépôt public](https://github.com/DramanSalif/calgary-open-data-studies).

#### Recommandations

- **Commencer à conserver des instantanés.** Enregistrer le jeu de données une fois par mois ne
  coûte rien et, en un an, transforme ce portrait ponctuel en véritable rétention par cohorte :
  qui a renouvelé, qui a laissé expirer son permis, et après combien de temps. Le même conseil
  vaut pour toute entreprise dont les systèmes écrasent le statut des clients au lieu d'en
  conserver l'historique.
- **Tester des rappels là où la clientèle est la plus récente.** Les entrepreneurs sans permis provincial, les services
  personnels et les centres de massage comptent le plus d'entreprises devant un premier renouvellement. Il vaudra la
  peine de mesurer si leurs permis expirent plus souvent, une fois des instantanés conservés.
- **Planifier la capacité de renouvellement à partir du calendrier.** Avec 1 750 à 2 000 renouvellements par mois et un
  cycle qui commence jusqu'à 85 jours d'avance, le personnel et les rappels peuvent être planifiés plus de deux mois à
  l'avance.
- **Faire le suivi des permis expirés depuis longtemps.** 74 permis ont expiré il y a plus de 300 jours : 39 sont
  encore en cycle de renouvellement et 27 appartiennent à des entreprises inscrites comme en déménagement.

Un portrait de la santé de la clientèle n'a pas besoin de données parfaites pour être utile. Il
doit dire clairement ce que signifie chaque chiffre, et ce que les données ne peuvent pas montrer.
