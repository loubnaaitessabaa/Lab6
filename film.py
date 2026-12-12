import json
import math
from dataclasses import asdict, dataclass

ANNEE_MIN = 1888  # année du plus ancien film connu


@dataclass(frozen=True, slots=True)  # slots=True nécessite Python 3.10+
class Film:
    titre: str
    realisateur: str
    annee: int
    note: float

    def __post_init__(self):
        for nom in ("titre", "realisateur"):
            valeur = getattr(self, nom)
            if not isinstance(valeur, str):
                raise TypeError(f"{nom} doit être une chaîne, reçu {type(valeur).__name__}.")
            if not valeur.strip():
                raise ValueError(f"{nom} ne peut pas être vide.")

        # bool est un sous-type de int : on le refuse explicitement
        if isinstance(self.annee, bool) or not isinstance(self.annee, int):
            raise TypeError(f"annee doit être un entier, reçu {type(self.annee).__name__}.")
        if self.annee < ANNEE_MIN:
            raise ValueError(f"annee doit être supérieure ou égale à {ANNEE_MIN}.")

        if isinstance(self.note, bool) or not isinstance(self.note, (int, float)):
            raise TypeError(f"note doit être un nombre, reçu {type(self.note).__name__}.")
        if not (math.isfinite(self.note) and 0 <= self.note <= 10):  # refuse aussi nan et inf
            raise ValueError("note doit être comprise entre 0 et 10.")
        # Normalise 8 -> 8.0. En frozen, on passe par object.__setattr__.
        object.__setattr__(self, "note", float(self.note))

    def est_classique(self):
        return self.annee < 2000

    def to_json(self):
        return json.dumps(asdict(self), ensure_ascii=False)

    @classmethod
    def from_json(cls, texte):
        donnees = json.loads(texte)  # JSON invalide -> json.JSONDecodeError (sous-classe de ValueError)
        if not isinstance(donnees, dict):
            raise ValueError("Le JSON d'un film doit être un objet.")
        return cls(**donnees)  # champs manquants ou inconnus -> TypeError

    def __lt__(self, autre):
        """Ordre naturel : par note croissante."""
        if not isinstance(autre, Film):
            return NotImplemented
        return self.note < autre.note


class ListeFavoris:
    def __init__(self, films=()):
        self._films = []
        for film in films:
            self.ajouter(film)

    def ajouter(self, film):
        """Ajoute un film. Retourne False s'il était déjà présent (pas de doublon)."""
        if not isinstance(film, Film):
            raise TypeError("Seuls des objets Film peuvent être ajoutés.")
        if film in self._films:
            return False
        self._films.append(film)
        return True

    def retirer(self, film):
        try:
            self._films.remove(film)
        except ValueError:
            raise ValueError("Ce film n'est pas dans les favoris.") from None

    def meilleurs(self, n=3):
        """Les n films les mieux notés, du meilleur au moins bon."""
        return sorted(self._films, reverse=True)[:n]

    def __len__(self):
        return len(self._films)

    def __iter__(self):
        return iter(self._films)

    def __contains__(self, film):
        return film in self._films

    def to_json(self, indent=None):
        return json.dumps([asdict(f) for f in self._films], ensure_ascii=False, indent=indent)

    @classmethod
    def from_json(cls, texte):
        donnees = json.loads(texte)
        if not isinstance(donnees, list):
            raise ValueError("Le JSON des favoris doit être une liste.")
        return cls(Film(**d) if isinstance(d, dict) else _refuser(d) for d in donnees)


def _refuser(element):
    raise ValueError(f"Élément de favoris invalide : {element!r}")


if __name__ == "__main__":
    f = Film("Pulp Fiction", "Quentin Tarantino", 1994, 8.9)
    print(f.to_json())
    print("Classique ?", f.est_classique())

    favoris = ListeFavoris([
        f,
        Film("Parasite", "Bong Joon-ho", 2019, 8.5),
        Film("Le Parrain", "Francis Ford Coppola", 1972, 9.2),
    ])
    print()
    for film in favoris.meilleurs(2):
        print(f"{film.note:>4} | {film.titre}")

    copie = ListeFavoris.from_json(favoris.to_json())
    print()
    print(len(copie), "favoris rechargés ; identiques :", list(copie) == list(favoris))