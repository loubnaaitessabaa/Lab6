# Lab6 : Dataclasses en Python

Travaux pratiques de programmation orientée objet en Python consacrés au décorateur **`@dataclass`** : classes d'enregistrement immuables, options `frozen` et `slots`, validation des données, sérialisation JSON et comparaison d'objets.

Ce dépôt contient deux exercices :

1. **Catalogue de livres** : classe `Livre`, copie modifiée, chargement JSON, tri par prix et comparaison avec `namedtuple`.
2. **Films** : classe `Film` validée, tests unitaires complets et liste de favoris sérialisable.

## Prérequis

- Python **3.10** ou supérieur (l'option `slots=True` de `@dataclass` n'existe pas avant)
- Aucune dépendance externe (bibliothèque standard uniquement)

```bash
python --version
```

## Installation et exécution

```bash
git clone https://github.com/loubnaaitessabaa/Lab6.git
cd Lab6
python livre_dataclass.py
python film.py
```

Pour lancer les tests unitaires :

```bash
python -m unittest test_film -v
```

---

## Exercice 1 : Catalogue de livres

### Objectif

Comprendre l'usage de `@dataclass` pour simplifier la définition de classes d'enregistrement, et explorer les options `frozen`, `slots` ainsi que la comparaison avec `namedtuple`.

### Diagramme UML

```
+-----------------------------+
|           Livre             |
+-----------------------------+
| - titre: str                |
| - auteur: str               |
| - annee: int                |
| - prix: float               |
+-----------------------------+
| + to_json()                 |
+-----------------------------+
```

### Définition de base

```python
@dataclass(frozen=True, slots=True)
class Livre:
    titre: str
    auteur: str
    annee: int
    prix: float

    def to_json(self):
        return json.dumps(asdict(self), ensure_ascii=False)
```

### Exemple d'utilisation

```python
livre = Livre("1984", "George Orwell", 1949, 9.90)
print(livre.to_json())
```

Résultat :

```
{"titre": "1984", "auteur": "George Orwell", "annee": 1949, "prix": 9.9}
```

### Extensions réalisées

- `promo(prix_reduit)` : retourne un nouveau livre au prix modifié grâce à `dataclasses.replace`, sans modifier l'original.
- `depuis_json(texte)` : méthode de classe qui reconstitue un `Livre` à partir d'une chaîne JSON.
- Comparaison par prix croissant grâce à `__lt__`, ce qui permet `sorted(livres)`.
- Validation : un prix négatif est refusé dans `__post_init__`.

### Comparaison avec `namedtuple`

| Critère | `@dataclass(frozen=True, slots=True)` | `namedtuple` |
|---|---|---|
| Immuabilité | oui (`FrozenInstanceError`) | oui |
| Égalité avec un tuple ordinaire | non | oui |
| Accès par indice (`obj[3]`) | non | oui |
| Validation et méthodes personnalisées | simples (`__post_init__`, méthodes) | possibles par héritage |
| Annotations de types | oui | non (version simple) |
| Conversion en dictionnaire | `asdict(obj)` | `obj._asdict()` |

---

## Exercice 2 : Films

### Objectif

Approfondir l'utilisation des dataclasses pour modéliser des entités métier : immuabilité, sérialisation JSON, comparaison d'objets et couverture des cas limites par les tests.

### Spécifications

- Champs : `titre`, `realisateur`, `annee`, `note` (de 0 à 10).
- Objet immuable (`frozen=True`) et optimisé (`slots=True`).
- `to_json()` renvoie la représentation JSON complète.
- `est_classique()` retourne `True` si l'année est antérieure à 2000.

### Règles de validation

| Contrôle | Exception levée |
|---|---|
| Type incorrect (dont `None` et `bool`) | `TypeError` |
| `titre` ou `realisateur` vide | `ValueError` |
| `annee` inférieure à 1888 | `ValueError` |
| `note` hors de l'intervalle 0 à 10, ou `nan` / `inf` | `ValueError` |

Une note entière (par exemple `8`) est convertie en `float` (`8.0`).

### Exemple d'utilisation

```python
f = Film("Pulp Fiction", "Quentin Tarantino", 1994, 8.9)
print(f.to_json())
print(f.est_classique())
```

Résultat :

```
{"titre": "Pulp Fiction", "realisateur": "Quentin Tarantino", "annee": 1994, "note": 8.9}
True
```

### Extensions réalisées

- **Ordre naturel** par note croissante (`__lt__`) : `sorted(films)`, `min`, `max`.
- **Chargement JSON** : `Film.from_json(texte)`.
- **Liste de favoris** (`ListeFavoris`) :
  - ajout sans doublon et retrait
  - `meilleurs(n)` : les n films les mieux notés
  - `len`, `in` et itération
  - sérialisation et désérialisation JSON de plusieurs films

### Tests unitaires

Le fichier `test_film.py` contient 34 tests, dont les cas limites suivants :

- bornes de la note (0 et 10 acceptées, -0.1 et 10.1 refusées), `nan` et `inf`
- valeurs nulles et types invalides pour chaque champ, booléens refusés
- chaînes vides ou composées d'espaces
- limite de `est_classique` (1999 et 2000)
- JSON invalide, JSON qui n'est pas un objet, champs manquants ou en trop
- immutabilité, absence de `__dict__`, égalité et hachage
- favoris : liste vide, doublons, retrait d'un film absent, JSON invalide

---

## Structure du dépôt

```
Lab6/
├── README.md
├── livre_dataclass.py    # Exercice 1
├── film.py               # Exercice 2 : classe Film et ListeFavoris
└── test_film.py          # Exercice 2 : tests unitaires
```

Adapter les noms de fichiers à ceux présents dans le dépôt.

## Concepts abordés

- Décorateur `@dataclass` et ses options `frozen`, `slots`
- Méthode spéciale `__post_init__` pour la validation
- `asdict` et `replace` du module `dataclasses`
- Sérialisation et désérialisation JSON
- Méthodes de comparaison (`__lt__`) et tri
- Comparaison entre dataclass et `namedtuple`
- Tests unitaires et cas limites

## Auteure

loubnaaitessabaa : https://github.com/loubnaaitessabaa

## Licence

Projet distribué sous licence MIT.
