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

    def test_zero_vieux_liens_morts_et_cv_complet(self):
        with open(os.path.join(ROOT, "index.html"), "r", encoding="utf-8") as f:
            html = f.read()
        dead = [
            "https://matourdecontrole.fr/articles",
            "https://matourdecontrole.fr/etude-cockpit",
            "https://matourdecontrole.fr/etude-alice",
            "https://uravity.matourdecontrole.fr",
            "https://github.com/fotsopatrick/control-tower",
            "https://github.com/fotsopatrick/agent-gates",
            "https://github.com/fotsopatrick/agent-tracer",
            "https://github.com/fotsopatrick/arthur-desktop-ai",
            "https://github.com/fotsopatrick/sentinelops",
            "https://github.com/fotsopatrick/skill-sage",
        ]
        for url in dead:
            self.assertNotIn(url, html)
        live = [
            "https://labo.matourdecontrole.fr",
            "https://etudes.matourdecontrole.fr",
            "https://github.com/fotsopatrick",
            "https://www.linkedin.com/in/patrick-kamdem-a39a419a",
            "https://www.youtube.com/@CodeNomiNomi",
        ]
        for url in live:
            self.assertIn(url, html)
        for token in (
            "Patrick KAMDEM FOTSO",
            "MK2i",
            "Acesy",
            "Econostic",
            "DEVAME",
            "SUPINFO",
            "INWI",
            "EPSI Grenoble",
            "RNCP",
            "CCNA",
            "AZ-900",
            "Spring Boot",
            "RabbitMQ",
            "Chorus Pro",
            "B2 Taxi",
            "PostgreSQL",
            "Proxmox",
            "+33 7 77 53 33 23",
        ):
            self.assertIn(token, html)
        for secret in ("127.0.0.1", "8795", "/home/orel", "7 62 38 89 38"):
            self.assertNotIn(secret, html)


if __name__ == "__main__":
    unittest.main(verbosity=2)
