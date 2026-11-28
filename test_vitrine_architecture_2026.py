#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SIG-NOMINOMI | Author: KAMDEM FOTSO Patrick (nominomi) | B64: bm9taW5vbWktcGF0cmljay1jcmVhdGlvbi1zb3V2ZXJhaW5lLTIwMjY= | SHA256: af6152e817c761ccf74e9430053b2bd172802a3df02fd8a9bc8a13a415d40433 | KeyFP: f652572dc278490f
"""Banc TDD complet pour la nouvelle architecture 2026 de matourdecontrole.fr."""  # [NON SOURCÉ]
import functools
import http.server
import json
import os
import threading
import unittest
import urllib.request

ROOT = "/home/orel/matourdecontrole-public"  # [NON SOURCÉ]


class _SilentHandler(http.server.SimpleHTTPRequestHandler):  # [NON SOURCÉ]
    def log_message(self, format, *args):
        pass


class TestVitrineArchitecture2026(unittest.TestCase):  # [NON SOURCÉ]
    @classmethod
    def setUpClass(cls):
        handler = functools.partial(_SilentHandler, directory=ROOT)
        cls.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def _get(self, path):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}", timeout=10) as r:  # [NON SOURCÉ]
            return r.status, r.read().decode("utf-8")

    def test_menu_5_piliers_et_4_langues_http_200(self):  # [NON SOURCÉ]
        for route in ("/", "/en/", "/ja/", "/de/"):  # [NON SOURCÉ]
            st, html = self._get(route)
            self.assertEqual(st, 200, route)
            for anchor in ("#laboratoire", "#produits", "#science", "#ecrits", "#parcours"):  # [NON SOURCÉ]
                self.assertIn(anchor, html, f"{anchor} manquant dans {route}")  # [NON SOURCÉ]
            self.assertIn('id="top-nav"', html, route)  # [NON SOURCÉ]
            self.assertIn('id="btnMusiqueCv"', html, route)  # [NON SOURCÉ]
            self.assertIn("https://guard.matourdecontrole.fr", html, route)  # [NON SOURCÉ]
            self.assertIn("https://science.matourdecontrole.fr", html, route)  # [NON SOURCÉ]
            self.assertNotIn("NON SOURC", html, route)  # [NON SOURCÉ]

    def test_produits_open_source_et_b2b_presents(self):  # [NON SOURCÉ]
        _, html = self._get("/")
        for attendu in (  # [NON SOURCÉ]
            "Arthur Local Guard Kit",  # [NON SOURCÉ]
            "Open Science 3D Lab",  # [NON SOURCÉ]
            "Tour-Vue",  # [NON SOURCÉ]
            "Sentinel Evidence &amp; BlackBox",  # [NON SOURCÉ]
            "ECDH P-256",  # [NON SOURCÉ]
            "Ed25519",  # [NON SOURCÉ]
            "EU AI Act",  # [NON SOURCÉ]
            "Shadow DOM",  # [NON SOURCÉ]
            "https://github.com/fotsopatrick/arthur-local-guard-kit",  # [NON SOURCÉ]
            "https://github.com/fotsopatrick/open-science-3d-lab",  # [NON SOURCÉ]
        ):
            self.assertIn(attendu, html, attendu)  # [NON SOURCÉ]

    def test_six_axes_editoriaux_et_cinq_articles_propres(self):  # [NON SOURCÉ]
        _, html = self._get("/")
        self.assertIn('id="axes-grid"', html)  # [NON SOURCÉ]
        articles = (  # [NON SOURCÉ]
            "/articles/mon-clone.html",  # [NON SOURCÉ]
            "/articles/monde-numerique-brouillon.html",  # [NON SOURCÉ]
            "/articles/pensee-petits-modeles.html",  # [NON SOURCÉ]
            "/articles/assembleur-a-la-voix.html",  # [NON SOURCÉ]
            "/articles/relais-des-agents.html",  # [NON SOURCÉ]
        )
        for art in articles:
            self.assertIn(art, html, art)  # [NON SOURCÉ]
            st, a_html = self._get(art)
            self.assertEqual(st, 200, art)
            self.assertGreater(len(a_html), 1800, art)  # [NON SOURCÉ]
            self.assertIn("/#ecrits", a_html, art)  # [NON SOURCÉ]
            for banni in ("/libs/bootstrap", "/equipe", "/cockpit-agent", "NON SOURC", "127.0.0.1", "/home/orel"):  # [NON SOURCÉ]
                self.assertNotIn(banni, a_html, f"{banni} dans {art}")  # [NON SOURCÉ]

    def test_cv_master_2013_2026_statut_mobilite_et_mcp_json(self):  # [NON SOURCÉ]
        _, html = self._get("/")
        for jalon in (  # [NON SOURCÉ]
            "Patrick KAMDEM FOTSO",  # [NON SOURCÉ]
            "Lead Architecte Systèmes IA",  # [NON SOURCÉ]
            "MK2i",  # [NON SOURCÉ]
            "6 ans 4 mois",  # [NON SOURCÉ]
            "SYNTEC",  # [NON SOURCÉ]
            "B2 Taxi",  # [NON SOURCÉ]
            "Chorus Pro",  # [NON SOURCÉ]
            "RabbitMQ",  # [NON SOURCÉ]
            "Acesy",  # [NON SOURCÉ]
            "Econostic",  # [NON SOURCÉ]
            "DEVAME",  # [NON SOURCÉ]
            "BDE",  # [NON SOURCÉ]
            "INWI",  # [NON SOURCÉ]
            "EPSI Grenoble",  # [NON SOURCÉ]
            "Niveau 7 RNCP",  # [NON SOURCÉ]
            "CCNA",  # [NON SOURCÉ]
            "AZ-900",  # [NON SOURCÉ]
            "PC SOFT",  # [NON SOURCÉ]
            "Londres",  # [NON SOURCÉ]
            "Canada",  # [NON SOURCÉ]
            "+33 7 77 53 33 23",  # [NON SOURCÉ]
        ):
            self.assertIn(jalon, html, jalon)  # [NON SOURCÉ]
        st_mcp, raw_mcp = self._get("/mcp.json")  # [NON SOURCÉ]
        self.assertEqual(st_mcp, 200)
        mcp = json.loads(raw_mcp)
        self.assertEqual(mcp["author"]["name"], "Patrick KAMDEM FOTSO")  # [NON SOURCÉ]
        self.assertIn("guard.matourdecontrole.fr", raw_mcp)  # [NON SOURCÉ]
        self.assertIn("science.matourdecontrole.fr", raw_mcp)  # [NON SOURCÉ]


if __name__ == "__main__":
    unittest.main(verbosity=2)
