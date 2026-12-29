#### Contexte et objectif

Toute organisation qui sert la population par plusieurs canaux veut savoir lequel fonctionne le
mieux. Un détaillant compare le Web, l'application et le magasin; une équipe de marketing
compare la recherche payante, les réseaux sociaux et le courriel. La première réponse habituelle
est une simple comparaison des moyennes par canal, et elle est souvent fausse. Les canaux ne
reçoivent pas le même genre de travail : un canal peut donc paraître lent, coûteux ou inefficace
uniquement à cause de ce qui y arrive.

Cette démo examine ce piège à l'aide des demandes de service 311 de Calgary, environ un demi-million
par année, chacune marquée du canal par lequel elle est arrivée : téléphone, Web, application 311
ou « autre ». La question : l'application règle-t-elle les problèmes plus lentement, comme le
suggèrent les chiffres bruts, ou reçoit-elle simplement des problèmes plus difficiles?

*Ceci est un projet de démonstration. Il a été réalisé à partir de données ouvertes publiques
pour illustrer la méthode; ce n'est pas un travail effectué pour la Ville de Calgary. Chaque
chiffre ci-dessous provient des données publiées par la Ville et peut être reproduit avec le
script indiqué sous Limites et reproductibilité.*

#### Données

| | |
|---|---|
| **Jeu de données** | 311 Service Requests, Portail de données ouvertes de la Ville de Calgary, jeu de données `iahh-g8bj` (7,6 millions de demandes) |
| **Tendance des canaux** | Nombre de demandes par année et par canal de réception, de 2012 à 2025, agrégé sur le portail |
| **Analyse détaillée** | Toutes les demandes faites en 2019 : 506 220 lignes avec la date de la demande, la date de fermeture, le statut, le canal et le service |
| **Instantané** | Téléchargé le 2026-12-25 et conservé avec l'analyse, pour que les chiffres restent fixes |

**Pourquoi 2019.** C'est la dernière année complète avant que la pandémie ne change ce que les
gens signalaient. C'est aussi avant le changement du codage des canaux : à partir de 2021,
presque toutes les demandes Web, puis les demandes téléphoniques, apparaissent comme « Autre »
(voir Résultats). En 2019, les quatre canaux sont encore enregistrés séparément.

#### Méthode

1. **Nettoyer l'année.** Les doublons et les enregistrements marqués pour suppression sont
   retirés (il reste 496 549 demandes). Le délai de fermeture est compté de la date de la demande
   à la date de fermeture pour les 493 118 demandes fermées. Les dates sont enregistrées au jour
   près : une demande fermée le jour même compte donc pour 0 jour, et le tiers des demandes se
   ferment ainsi.
2. **La comparaison brute.** Le délai médian de fermeture de chaque canal, sur tout ce que ce
   canal a reçu.
3. **La comparaison à travail égal.** Pour chaque type de service (un nid-de-poule, un bac non
   ramassé, une question sur l'impôt foncier), comparer le délai médian de fermeture de chaque
   canal avec la médiane de ce service, tous canaux confondus. Faire ensuite la moyenne de ces
   écarts sur les demandes du canal. Les types de service comptant moins de 30 demandes fermées
   dans un canal sont exclus; ce qui reste couvre toujours plus de 97 % des demandes de chaque
   canal.
4. **Ce que reçoit chaque canal.** La répartition des services par canal, et la part de
   l'application dans les services les plus signalés.

Les médianes sont utilisées partout parce que les délais de fermeture sont très asymétriques :
la plupart des demandes se ferment en quelques jours, quelques-unes restent ouvertes pendant des
années.

#### Résultats

**La répartition des canaux a évolué régulièrement, jusqu'à ce que le suivi se brise.** En 2012,
83 % des demandes arrivaient par téléphone, 9 % par le Web et 8 % par d'autres voies;
l'application n'existait pas encore. En 2019, le téléphone était descendu à 63 %, le Web monté
à 15 %, l'application à 10 % et « autre » à 12 %. L'évolution s'est poursuivie en 2020
(téléphone 55 %, Web 19 %, application 11 %).

Puis l'enregistrement change de nature. En 2021, le Web passe de 19 % à 3 % pendant que « autre »
double, à 30 %. En 2024, le téléphone est à 9 % et « autre » à 69 %; en 2025, le téléphone et le
Web sont pratiquement à zéro et « autre » atteint 81 %. Les résidents n'ont pas cessé d'appeler
le 311. Le volume total a à peine bougé (entre environ 480 000 et 550 000 demandes chaque année
de 2013 à 2025). L'explication la plus probable est un changement dans la façon d'enregistrer le
canal de réception, et à partir de 2021 les données ne peuvent plus dire comment les gens
joignent la Ville, sauf pour l'application.

**Chiffres bruts : l'application semble deux fois plus lente.** En 2019, la demande médiane se
fermait en 2 jours par téléphone, 3 jours par le Web et 4 jours par l'application. Les délais
moyens racontent la même histoire en plus fort : 22 jours par téléphone contre 43 par
l'application.

**À travail égal : l'application est légèrement plus rapide.** En comparant chaque canal aux
autres canaux pour le même service, les demandes faites par l'application se fermaient 0,6 jour
*plus vite* que la médiane du service, alors que les demandes téléphoniques prenaient 0,2 jour
de plus et les demandes Web 0,3 jour de plus. L'écart des chiffres bruts vient du travail, pas
du canal.

| Canal | Demandes (2019) | Délai médian de fermeture | À travail égal, par rapport au même service | Services comparés |
|---|---|---|---|---|
| Téléphone | 313 653 | 2 | +0,2 jour | 307 |
| Web | 76 154 | 3 | +0,3 jour | 178 |
| Application | 45 791 | 4 | −0,6 jour | 55 |
| Autre | 60 951 | 3 | −0,4 jour | 199 |

**Pourquoi : l'application reçoit le travail sur le terrain.** L'application n'a traité que 73
types de demandes en 2019, contre 460 par téléphone, et cinq d'entre eux représentaient 38 % de
son volume : les messages généraux « Contact Us », les graffitis, la neige et la glace sur les
trottoirs, les herbes hautes et les mauvaises herbes, et les lampadaires. Les résidents signalent
ce qu'ils peuvent voir et photographier depuis la rue. Ce travail demande une équipe sur place et
attend souvent la bonne saison : les nids-de-poule avaient un délai médian de fermeture de 40
jours, et près du tiers d'entre eux arrivaient par l'application. Le téléphone, lui, reçoit les
questions administratives rapides qui n'arrivent jamais par l'application : 95 % des demandes de
renseignements sur l'impôt foncier et 91 % des demandes liées aux bacs arrivaient par téléphone.

| Service (2019) | Part soumise par l'application |
|---|---|
| 311 Contact Us | 61 % |
| Graffitis | 55 % |
| Neige et glace sur le trottoir | 29 % |
| Entretien des lampadaires | 20 % |
| Préoccupation concernant un arbre | 16 % |
| Renseignements sur un compte d'impôt foncier | 0 % |
| Gestion des bacs | 0 % |
| Toutes les demandes | 9 % |

#### Limites et reproductibilité

- **Le délai de fermeture n'est pas la qualité du service.** Une demande peut être fermée comme
  « transférée » ou « aucune mesure requise »; les données ne disent pas si le problème a été
  bien réglé.
- **Une seule année, avant la pandémie.** La méthode à travail égal peut s'appliquer à n'importe
  quelle année, mais après 2021 la plupart des demandes sont marquées « Autre » : une comparaison
  des canaux n'isolerait plus que l'application.
- **« Autre » n'est pas détaillé.** Les données ne disent pas quelles voies de réception il
  regroupe, ni avant ni après 2021.
- **Le chiffre ajusté est une moyenne d'écarts de médianes** entre types de service, pondérée par
  le volume de chaque canal. Comme les dates sont enregistrées au jour près, les écarts de moins
  d'un jour sont faibles et doivent se lire comme « à peu près la même vitesse », et non comme
  des écarts précis.

L'analyse tient en un seul script Python (pandas, NumPy, matplotlib) qui télécharge les données,
conserve l'instantané, calcule chaque chiffre cité ici et trace les graphiques :
`docs/open-data-demos/311-channels/build.py` dans le [dépôt public](https://github.com/DramanSalif/calgary-open-data-studies).

#### Recommandations

- **Ne jamais comparer des canaux sur des moyennes brutes.** Apparier d'abord selon le type de
  travail. Ici, la comparaison brute aurait joué contre l'application; la comparaison à travail
  égal la soutient.
- **Corriger le marquage des canaux.** Enregistrer la plupart des demandes comme « Autre » depuis
  2021 empêche la Ville de mesurer le virage vers les canaux numériques dans lequel elle investit.
  Rétablir des codes distincts pour le téléphone, le Web, le courriel et le comptoir est un petit
  changement au grand bénéfice analytique.
- **Étendre l'application là où elle convient.** Les graffitis, les lampadaires et la neige sur
  les trottoirs arrivent déjà surtout par l'application; les services semblables, où l'on voit,
  photographie et signale, sont les prochains candidats naturels. Les questions administratives
  comme l'impôt foncier resteront au téléphone.
- **Suivre le délai de fermeture par service, pas par canal**, pour que les cibles de rendement
  reflètent le travail et non la voie par laquelle il est arrivé.

La même rigueur s'applique à l'attribution marketing : avant d'attribuer un mérite ou un échec à
un canal, il faut le comparer sur les mêmes clients, les mêmes produits et la même intention, et
s'assurer que le suivi qui étiquette chaque conversion fonctionne toujours.
