#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SIG-NOMINOMI | Author: KAMDEM FOTSO Patrick (nominomi) | B64: bm9taW5vbWktcGF0cmljay1jcmVhdGlvbi1zb3V2ZXJhaW5lLTIwMjY= | SHA256: af6152e817c761ccf74e9430053b2bd172802a3df02fd8a9bc8a13a415d40433 | KeyFP: f652572dc278490f
"""Banc TDD — Lecteur musical YouTube s6AonHqzOis + lien Labo Spatial 3D sur matourdecontrole.fr."""
import os
import unittest

ROOT = "/home/orel/matourdecontrole-public"


class TestCvMusiqueEtLabo(unittest.TestCase):
    def test_lecteur_musical_youtube_discret_et_lien_labo_presents(self):
        for rel in ("index.html", "en/index.html", "ja/index.html", "de/index.html"):
            p = os.path.join(ROOT, rel)
            self.assertTrue(os.path.isfile(p), f"Fichier manquant: {p}")
            with open(p, "r", encoding="utf-8") as f:
                html = f.read()
            self.assertIn("s6AonHqzOis", html, f"ID YouTube s6AonHqzOis absent de {rel}")
            self.assertIn('id="btnMusiqueCv"', html, f"Bouton musique absent de {rel}")
            self.assertIn("youtube-nocookie.com/embed/s6AonHqzOis", html, f"Embed privacy-enhanced absent de {rel}")
        with open(os.path.join(ROOT, "index.html"), "r", encoding="utf-8") as f:
            fr_html = f.read()
        self.assertIn("https://labo.matourdecontrole.fr", fr_html)


if __name__ == "__main__":
    unittest.main(verbosity=2)
