import json
import unittest
from dataclasses import FrozenInstanceError

from film import Film, ListeFavoris


def film(**surcharges):
    valeurs = dict(titre="Pulp Fiction", realisateur="Quentin Tarantino", annee=1994, note=8.9)
    valeurs.update(surcharges)
    return Film(**valeurs)


class TestCreationEtImmutabilite(unittest.TestCase):
    def test_creation_valide(self):
        f = film()
        self.assertEqual((f.titre, f.realisateur, f.annee, f.note),
                         ("Pulp Fiction", "Quentin Tarantino", 1994, 8.9))

    def test_immuable(self):
        with self.assertRaises(FrozenInstanceError):
            film().note = 1

    def test_slots_pas_de_dict(self):
        self.assertFalse(hasattr(film(), "__dict__"))

    def test_egalite_et_hash(self):
        self.assertEqual(film(), film())
        self.assertEqual(len({film(), film()}), 1)

    def test_note_entiere_normalisee_en_float(self):
        f = film(note=8)
        self.assertIsInstance(f.note, float)
        self.assertIn('"note": 8.0', f.to_json())


class TestValidation(unittest.TestCase):
    def test_bornes_de_la_note_acceptees(self):
        self.assertEqual(film(note=0).note, 0.0)
        self.assertEqual(film(note=10).note, 10.0)

    def test_note_hors_bornes(self):
        for note in (-0.1, 10.1, -5, 100):
            with self.subTest(note=note):
                with self.assertRaises(ValueError):
                    film(note=note)

    def test_note_nan_inf(self):
        for note in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(note=note):
                with self.assertRaises(ValueError):
                    film(note=note)

    def test_valeurs_nulles(self):
        for champ in ("titre", "realisateur", "annee", "note"):
            with self.subTest(champ=champ):
                with self.assertRaises(TypeError):
                    film(**{champ: None})

    def test_types_invalides(self):
        cas = [
            dict(titre=123), dict(realisateur=["x"]),
            dict(annee="1994"), dict(annee=1994.5),
            dict(note="8"), dict(note=[8]),
        ]
        for surcharge in cas:
            with self.subTest(surcharge=surcharge):
                with self.assertRaises(TypeError):
                    film(**surcharge)

    def test_bool_refuse(self):
        with self.assertRaises(TypeError):
            film(annee=True)
        with self.assertRaises(TypeError):
            film(note=True)

    def test_chaines_vides(self):
        for champ in ("titre", "realisateur"):
            for vide in ("", "   "):
                with self.subTest(champ=champ, vide=vide):
                    with self.assertRaises(ValueError):
                        film(**{champ: vide})

    def test_annee_trop_ancienne(self):
        with self.assertRaises(ValueError):
            film(annee=1500)
        with self.assertRaises(ValueError):
            film(annee=-10)


class TestEstClassique(unittest.TestCase):
    def test_limites(self):
        self.assertTrue(film(annee=1999).est_classique())
        self.assertFalse(film(annee=2000).est_classique())
        self.assertFalse(film(annee=2024).est_classique())
        self.assertTrue(film(annee=1920).est_classique())


class TestJson(unittest.TestCase):
    def test_to_json_complet(self):
        self.assertEqual(
            film().to_json(),
            '{"titre": "Pulp Fiction", "realisateur": "Quentin Tarantino", '
            '"annee": 1994, "note": 8.9}')

    def test_accents_conserves(self):
        f = film(titre="Amélie", realisateur="Jean-Pierre Jeunet")
        self.assertIn("Amélie", f.to_json())

    def test_aller_retour(self):
        f = film(titre="Amélie")
        self.assertEqual(Film.from_json(f.to_json()), f)

    def test_json_invalide(self):
        with self.assertRaises(ValueError):
            Film.from_json("{pas du json")

    def test_json_pas_un_objet(self):
        for texte in ("[]", "42", '"film"', "null"):
            with self.subTest(texte=texte):
                with self.assertRaises(ValueError):
                    Film.from_json(texte)

    def test_champ_manquant_ou_en_trop(self):
        with self.assertRaises(TypeError):
            Film.from_json('{"titre": "X", "realisateur": "Y", "annee": 2000}')
        with self.assertRaises(TypeError):
            Film.from_json(film().to_json()[:-1] + ', "extra": 1}')

    def test_json_avec_valeur_invalide(self):
        with self.assertRaises(ValueError):
            Film.from_json('{"titre": "X", "realisateur": "Y", "annee": 2000, "note": 11}')
        with self.assertRaises(TypeError):
            Film.from_json('{"titre": "X", "realisateur": "Y", "annee": "2000", "note": 5}')


class TestOrdre(unittest.TestCase):
    def setUp(self):
        self.bas = film(titre="A", note=3)
        self.moyen = film(titre="B", note=6.5)
        self.haut = film(titre="C", note=9)

    def test_comparaison(self):
        self.assertTrue(self.bas < self.haut)
        self.assertFalse(self.haut < self.bas)
        self.assertTrue(self.haut > self.bas)

    def test_tri_croissant(self):
        self.assertEqual(sorted([self.haut, self.bas, self.moyen]),
                         [self.bas, self.moyen, self.haut])

    def test_min_max(self):
        films = [self.moyen, self.haut, self.bas]
        self.assertEqual(min(films), self.bas)
        self.assertEqual(max(films), self.haut)

    def test_comparaison_avec_autre_type(self):
        with self.assertRaises(TypeError):
            self.bas < 5


class TestFavoris(unittest.TestCase):
    def setUp(self):
        self.a = film(titre="A", note=7)
        self.b = film(titre="B", note=9)
        self.c = film(titre="C", note=5)

    def test_liste_vide(self):
        fav = ListeFavoris()
        self.assertEqual(len(fav), 0)
        self.assertEqual(fav.to_json(), "[]")
        self.assertEqual(len(ListeFavoris.from_json("[]")), 0)

    def test_ajout_et_contenance(self):
        fav = ListeFavoris()
        self.assertTrue(fav.ajouter(self.a))
        self.assertIn(self.a, fav)
        self.assertNotIn(self.b, fav)

    def test_pas_de_doublon(self):
        fav = ListeFavoris([self.a])
        self.assertFalse(fav.ajouter(film(titre="A", note=7)))
        self.assertEqual(len(fav), 1)

    def test_ajout_type_invalide(self):
        for valeur in ("film", None, {"titre": "A"}):
            with self.subTest(valeur=valeur):
                with self.assertRaises(TypeError):
                    ListeFavoris().ajouter(valeur)

    def test_retirer(self):
        fav = ListeFavoris([self.a, self.b])
        fav.retirer(self.a)
        self.assertEqual(list(fav), [self.b])
        with self.assertRaises(ValueError):
            fav.retirer(self.a)

    def test_meilleurs(self):
        fav = ListeFavoris([self.a, self.b, self.c])
        self.assertEqual(fav.meilleurs(2), [self.b, self.a])
        self.assertEqual(len(fav.meilleurs(10)), 3)

    def test_json_aller_retour(self):
        fav = ListeFavoris([self.a, self.b, self.c])
        copie = ListeFavoris.from_json(fav.to_json())
        self.assertEqual(list(copie), list(fav))

    def test_json_structure(self):
        fav = ListeFavoris([self.a, self.b])
        donnees = json.loads(fav.to_json())
        self.assertEqual([d["titre"] for d in donnees], ["A", "B"])

    def test_json_favoris_invalide(self):
        with self.assertRaises(ValueError):
            ListeFavoris.from_json('{"titre": "A"}')   # pas une liste
        with self.assertRaises(ValueError):
            ListeFavoris.from_json('[1, 2]')           # éléments invalides
        with self.assertRaises(ValueError):
            ListeFavoris.from_json('[{"titre": "X", "realisateur": "Y", "annee": 2000, "note": 99}]')


if __name__ == "__main__":
    unittest.main()