# Sac à dos & portefeuille d'actions par algorithme génétique

![Python](https://img.shields.io/badge/python-3.9%2B-blue)

## Le problème

Imaginez que vous partiez en randonnée avec un sac qui ne peut pas porter plus
de 20 kg. Devant vous, une trentaine d'objets, chacun avec un poids et une
utilité. **Lesquels emporter pour que le sac soit le plus utile possible, sans
dépasser 20 kg ?** C'est le *problème du sac à dos*, l'un des grands classiques
de l'optimisation combinatoire.

Il paraît simple, mais le nombre de combinaisons explose : avec 30 objets, il y
a déjà plus d'un milliard de sacs possibles ($2^{30}$), et avec 100 objets,
davantage qu'il n'y a d'étoiles dans l'univers observable. Prendre « les objets les plus rentables
d'abord » ne suffit pas non plus : cette stratégie gloutonne passe souvent à côté
de la meilleure solution. Le problème est d'ailleurs NP-difficile : on ne connaît
aucun algorithme capable de le résoudre rapidement dans tous les cas.

La même structure se retrouve dans de nombreux problèmes concrets : choisir des
projets sous un budget, charger un camion ou un conteneur, allouer du temps de
calcul… et **constituer un portefeuille d'actions**. Il s'agit alors de décider
combien de parts acheter de chaque titre pour maximiser le gain espéré, sans
dépasser son budget et sans mettre plus de 20 % de son argent sur un même titre,
pour limiter le risque.

## Ce que fait ce projet

Ce projet résout le **problème du sac à dos borné** par un algorithme génétique
écrit from scratch en NumPy. Cette méthode s'inspire de l'évolution naturelle :
une population de solutions se croise, mute et se fait sélectionner, génération
après génération. Elle est appliquée à deux cas :

- **sac à dos 0/1** : choisir des objets (poids, valeur) sans dépasser la capacité du sac ;
- **portefeuille d'actions** : acheter des parts de titres sous un budget, sans
  exposer plus de 20 % du budget sur un même titre.

Chaque solution est **comparée à l'optimum exact** (programmation dynamique), et
un benchmark reproductible compare les opérateurs génétiques sur 8 instances.

## Les notebooks

| Notebook | Contenu |
|---|---|
| [`01_algorithme.ipynb`](notebooks/01_algorithme.ipynb) | Tout le projet : modélisation, opérateurs génétiques, algorithme, solveur exact, démonstration et vérifications |
| [`02_benchmark.ipynb`](notebooks/02_benchmark.ipynb) | Comparaison des configurations et des opérateurs (20 graines × 8 instances), génération des figures |

## Résultats en bref

| Configuration | Écart moyen à l'optimum | Exécutions qui trouvent l'optimum |
|---|---:|---:|
| Configuration minimale (pop. 8, 100 générations) | 4,68 % | 48 % |
| Base (pop. 50, 200 générations) | 0,57 % | 72 % |
| **Meilleure combinaison** (roulette, croisement uniforme, réparation gloutonne) | **0,01 %** | **93 %** |

![Convergence](docs/figures/convergence.png)

![Écart par instance](docs/figures/ecarts.png)

## Modélisation

Les deux variantes se ramènent à un **sac à dos borné** :

$$
\max_{x} \sum_j v_j\,x_j \quad \text{s.c.} \quad \sum_j c_j\,x_j \le C, \qquad 0 \le x_j \le b_j,\; x_j \in \mathbb{N}
$$

| | Sac à dos 0/1 | Portefeuille |
|---|---|---|
| $x_j$ | objet pris ou non | nombre de parts du titre $j$ |
| $c_j$, $v_j$ | poids, valeur | prix d'une part, gain estimé |
| $C$ | capacité du sac | budget total |
| $b_j$ | $1$ | $\lfloor 0{,}2 \cdot C / c_j \rfloor$ |

L'idée clé est que la **contrainte de risque devient une simple borne par
variable**. Elle est donc respectée par construction, au lieu d'être pénalisée
après coup.

## L'algorithme génétique

| Étape | Opérateurs disponibles |
|---|---|
| Codage | vecteur d'entiers $x \in [0, b]^n$ |
| Sélection | élitiste, tournoi, roulette (robuste aux fitness négatives) |
| Croisement | un point, deux points, uniforme |
| Mutation | pas ±1 (= inversion de bit si $b_j = 1$), échange de deux gènes |
| Contrainte de capacité | pénalité, réparation aléatoire, réparation gloutonne (*drop & add* selon le ratio valeur/coût) |
| Remplacement | générationnel avec élitisme |

Tous les tirages passent par un `numpy.random.Generator`, donc chaque exécution
est reproductible à partir d'une graine.

### Ce que montre le benchmark

- **La gestion de la contrainte est le levier n°1.** La pénalité laisse la
  population explorer des zones irréalisables (4,68 % d'écart). La réparation
  aléatoire ramène l'écart à 0,57 %, la réparation gloutonne à 0,02 %.
  ![Gestion de la contrainte](docs/figures/contrainte.png)
- **La roulette bat le tournoi** sur ces instances (0,19 % contre 0,57 %) :
  elle maintient davantage de diversité dans une petite population.
- **Le croisement uniforme** est le plus efficace (0,39 %). L'ordre des titres
  n'a pas de sens ici, donc il n'y a pas de « blocs » de gènes à préserver.
- **La mutation par échange est mauvaise** (2,11 %) : échanger les quantités de
  deux titres de prix différents déséquilibre fortement le budget.

### Et pourquoi pas juste la programmation dynamique ?

Le sac à dos est NP-difficile, mais quand la capacité est un entier raisonnable,
la programmation dynamique le résout exactement en $O(C \cdot \sum_j b_j)$.
Sur ces instances, elle est instantanée et sert d'**étalon** pour mesurer
l'algorithme génétique.

L'intérêt de l'algorithme génétique apparaît dès qu'on sort de ce cadre :
capacité très grande, contraintes non linéaires (corrélation entre titres, frais
de transaction, plusieurs dimensions de capacité) ou objectif non additif. Dans
ces cas, la programmation dynamique ne s'applique plus, alors que l'AG garde la
même structure : seuls la fitness et la réparation changent.

## Lancer le projet

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
jupyter notebook notebooks/
```

`01_algorithme.ipynb` s'exécute en quelques secondes ; ses dernières cellules
vérifient le code avec des `assert` (solveur exact comparé à la force brute,
respect du budget et des 20 %, reproductibilité). `02_benchmark.ipynb` prend
environ 2 minutes et régénère les figures de `docs/figures/`.

## Structure

```
notebooks/
├── 01_algorithme.ipynb   # le projet complet
└── 02_benchmark.ipynb    # comparaisons et figures
data/
├── objets/               # 4 instances de sac à dos 0/1
└── portefeuille/         # 4 instances de portefeuille d'actions
docs/figures/             # graphiques du README
```
