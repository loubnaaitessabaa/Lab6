import json
from collections import namedtuple
from dataclasses import FrozenInstanceError, asdict, dataclass, replace


@dataclass(frozen=True, slots=True)  # slots=True nécessite Python 3.10+
class Livre:
    titre: str
    auteur: str
    annee: int
    prix: float

    def __post_init__(self):
        # Validation : permise même en frozen, car on ne modifie rien.
        if self.prix < 0:
            raise ValueError("Le prix ne peut pas être négatif.")

    def to_json(self):
        return json.dumps(asdict(self), ensure_ascii=False)

    @classmethod
    def depuis_json(cls, texte):
        """Reconstitue un Livre à partir d'une chaîne JSON."""
        return cls(**json.loads(texte))

    def promo(self, prix_reduit):
        """Retourne un NOUVEAU livre au prix réduit ; l'original ne change pas."""
        if not 0 <= prix_reduit <= self.prix:
            raise ValueError("Le prix réduit doit être compris entre 0 et le prix actuel.")
        return replace(self, prix=prix_reduit)

    def __lt__(self, autre):
        """Comparaison par prix : permet sorted(livres) et a < b."""
        if not isinstance(autre, Livre):
            return NotImplemented
        return self.prix < autre.prix


def trier_par_prix(livres, decroissant=False):
    return sorted(livres, reverse=decroissant)


# Comparaison avec namedtuple
LivreNT = namedtuple("LivreNT", ["titre", "auteur", "annee", "prix"])


if __name__ == "__main__":
    # Exemple de l'énoncé
    livre = Livre("1984", "George Orwell", 1949, 9.90)
    print(livre.to_json())

    # Immutabilité
    print()
    try:
        livre.prix = 5
    except FrozenInstanceError as e:
        print("FrozenInstanceError:", e)
    print("Possède __dict__ ?", hasattr(livre, "__dict__"))  # False grâce à slots

    # promo : nouvel objet
    print()
    solde = livre.promo(6.50)
    print(livre.prix, "->", solde.prix, "| même objet ?", solde is livre)

    # Aller-retour JSON
    print()
    copie = Livre.depuis_json(livre.to_json())
    print(copie == livre, copie)

    # Tri par prix
    print()
    catalogue = [
        Livre("Le Petit Prince", "Antoine de Saint-Exupéry", 1943, 7.50),
        Livre("1984", "George Orwell", 1949, 9.90),
        Livre("L'Étranger", "Albert Camus", 1942, 6.20),
    ]
    for l in trier_par_prix(catalogue):
        print(f"{l.prix:>5.2f} € | {l.titre}")
    print("Moins cher < plus cher ?", catalogue[2] < catalogue[1])

    # Comparaison avec namedtuple
    print()
    nt = LivreNT("1984", "George Orwell", 1949, 9.90)
    print("namedtuple == tuple ordinaire :", nt == ("1984", "George Orwell", 1949, 9.90))
    print("dataclass  == tuple ordinaire :", livre == ("1984", "George Orwell", 1949, 9.90))
    print("accès par index :", nt[3], "| dataclass : livre[3] impossible")
    print("conversion dict :", nt._asdict() == asdict(livre))