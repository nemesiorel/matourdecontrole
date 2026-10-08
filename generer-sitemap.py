#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""generer-sitemap.py — régénère sitemap.xml depuis les pages publiques qui
répondent 200. Les PDF du CV, pages tests et pages protégées/redirigées en sont exclues.

Règles de propreté SEO :
  1. Zéro URL avec meta noindex ou en-tête X-Robots-Tag: noindex
  2. Zéro redirection vers /web/login ou domaine tiers
  3. Zéro page interdite par robots.txt
  4. URLs canoniques absolues sous https://matourdecontrole.fr/...
"""
import os
import re
import sys
import urllib.request
import urllib.parse
import datetime

ORIGINE = "https://matourdecontrole.fr"
# 09/09/2026 : cet outil se faisait passer pour Googlebot. Resultat : 10 618
# faux passages de Google en 24 h dans le cahier du serveur, contre 27 vrais.
# La page des robots devenait illisible. Un outil de la maison dit son nom.
# 17/09/2026 : on demande chaque page EN SE DISANT GOOGLEBOT. C'est le
# seul moyen de savoir ce que Google RECEVRA vraiment. Le mur du serveur
# (choix d'Orel du 17/09 : « empeche tous les robots de s entrainer sur
# les pages qui ont de la valeur ») refuse les robots sur le contenu des
# articles. Une page refusee ne doit PAS entrer au plan : l'annoncer a
# Google puis lui claquer la porte au nez abime le site aux yeux du moteur.
# 17/09/2026, apres la pose de la porte du vrai Google : ce programme ne
# doit PAS se dire « Googlebot ». Le mur verifie l'ADRESSE, et ce programme
# tourne sur notre serveur, pas chez Google : il serait refuse, et le plan
# perdrait les 259 articles que le VRAI Google, lui, peut lire.
# Il garde donc son nom propre — qui ne contient ni « bot » ni « crawl »,
# et passe le mur. Le droit de Google, lui, se lit dans robots.txt.
UA = "Mozilla/5.0 (compatible; TourSitemap/1.0; +https://matourdecontrole.fr/)"
EXCLUS = {
    "cv-patrick.pdf", "cv-patrick-en.pdf", "security.txt", "robots.txt",
    "porte-etudes.html", "carriere.html", "carriere-en.html",
    "zzz-page-test.html", "zzz-page-test-en.html",
    "article-plan-de-controle-tour.html", "article-plan-de-controle-tour-en.html",
}

RE_NOINDEX = re.compile(r"<meta[^>]+name=[\"']robots[\"'][^>]*noindex", re.I)
RE_CANONIQUE = re.compile(r"<link[^>]+rel=[\"']canonical[\"'][^>]*href=[\"']([^\"']+)[\"']", re.I)


def dit_noindex(chemin):
    """La page sur disque demande-t-elle elle-même à ne pas être indexée ?"""
    try:
        with open(chemin, encoding="utf-8", errors="ignore") as f:
            return bool(RE_NOINDEX.search(f.read(32768)))
    except OSError:
        return False


def adresse_choisie(chemin, defaut):
    """L'adresse que la page déclare vouloir, rendue toujours absolue."""
    try:
        with open(chemin, encoding="utf-8", errors="ignore") as f:
            m = RE_CANONIQUE.search(f.read(32768))
    except OSError:
        return defaut
    if not m:
        return defaut
    href = m.group(1).strip()
    if href.startswith("http"):
        return href
    return ORIGINE + "/" + href.lstrip("/")


# LA RACINE SE TROUVE TOUTE SEULE (08/09/2026).
# Avant, la vitrine etait cherchee dans « le dossier du compte qui lance ».
# Lance par le compte administrateur, ce script cherchait /root/vitrine — qui
# n existe pas — plantait, et comme ses paroles etaient jetees, PERSONNE ne le
# voyait. Le plan du site restait donc fige au 07/09 : chaque nouvel article en
# etait absent, et le dernier controle avant mise en ligne (« l article est-il
# dans le plan ? ») disait ROUGE. 108 refus le 08/09.
# Meme reparation que celle posee dans publier-vitrine.sh le 07/09 : la racine
# est deduite du chemin de CE fichier, pas du compte qui lance.
RACINE_VITRINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def interdites_par_robots(racine):
    """Ce que GOOGLEBOT n'a pas le droit de lire — lui, et personne d'autre.

    DEFAUT REPARE LE 17/09/2026, apres mesure. Cette fonction lisait TOUTES
    les lignes « Disallow: » du fichier, sans regarder A QUI elles parlaient.
    Or le fichier dit deux choses differentes :
      - a Googlebot : tu peux lire les articles ;
      - aux robots d'IA (OpenAI, Claude) : tu ne peux PAS lire /article-.
    Le plan appliquait donc a Google une interdiction ecrite pour les IA.
    Resultat mesure : 259 articles sur 259 sortis du plan, 56 pages au lieu
    de plus de 300. Nos meilleurs textes etaient invisibles pour Google.

    On utilise maintenant le lecteur de regles standard, celui qui sait quel
    bloc s'applique a quel robot. On ne rend plus une liste de prefixes : on
    rend un objet a qui on demande, page par page, « Google peut-il ? ».
    """
    import urllib.robotparser
    chemin = os.path.join(racine, "robots.txt")
    lecteur = urllib.robotparser.RobotFileParser()
    try:
        with open(chemin, encoding="utf-8", errors="replace") as fh:
            lecteur.parse(fh.read().splitlines())
    except FileNotFoundError:
        lecteur.parse([])       # pas de fichier = rien d'interdit
    return lecteur

def est_interdit(nom, lecteur):
    """Googlebot a-t-il le droit de lire cette page ? (17/09/2026)

    On pose la question au lecteur de regles, pour « Googlebot » et pour lui
    seul. Avant, on comparait des bouts de noms a la main : c'est ce qui
    faisait sortir tous les articles du plan.
    """
    adresse = ORIGINE + "/" + nom
    try:
        if not lecteur.can_fetch("Googlebot", adresse):
            return True
        # la page peut aussi exister sans « .html » : on verifie les deux
        if nom.endswith(".html"):
            if not lecteur.can_fetch("Googlebot", ORIGINE + "/" + nom[:-5]):
                return True
    except Exception:
        return False
    return False

# Le dossier et le fichier en cours d examen, pour pouvoir relire la VRAIE
# page sur le disque quand le serveur rend la porte a la place.
racine_courante = [""]
chemin_courant = [""]


def inspecter_url_en_ligne(url):
    """Vérifie que l'URL répond 200 sans redirection vers un login et sans noindex."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=15) as r:
            if r.status != 200:
                return False, f"status {r.status}"
            final = r.geturl()
            if "/web/login" in final:
                return False, "redirection vers login"
            headers = dict(r.headers)
            corps = r.read(16384).decode("utf-8", errors="ignore")
            # ─────────────────────────────────────────────────────────────
            # LA PORTE N EST PAS UN REFUS D INDEXATION — 22/09/2026.
            #
            # CE QUI S EST PASSE. Ce programme a ete lance ce jour-la : le
            # plan du site est tombe de 294 adresses a 70. Il jetait 257
            # articles.
            #
            # LA CAUSE, exacte. Depuis le 18/09, les articles sont derriere
            # une porte (adresse e-mail + question). Pour TOUT LE MONDE,
            # Caddy rend donc la porte, avec l en-tete « noindex ». MAIS le
            # vrai Googlebot a une porte a lui (le bloc @vrai_google, place
            # AVANT celui de la garde) : il recoit l ARTICLE ENTIER, et
            # SANS cet en-tete. Ce programme, lui, ne se fait pas passer
            # pour Google — et c est voulu, il ne doit pas mentir. Il voyait
            # donc la porte et croyait la page interdite.
            # Conclusion : il mesurait ce que LUI recoit, pas ce que GOOGLE
            # recoit. Un plan du site batti sur la mauvaise mesure efface le
            # travail de six mois en une commande.
            #
            # LA REGLE POSEE ICI. Un « noindex » ne compte que s il vient de
            # la PAGE ELLE-MEME, sur le disque. S il vient seulement de la
            # porte servie a la place, la page reste au plan : Google, lui,
            # verra la vraie page.
            # ─────────────────────────────────────────────────────────────
            # LA PORTE A CHANGE DE FORME — 23/09/2026. Deux heures apres la
            # reparation ci-dessus, la porte est devenue « Connectez-vous pour
            # lire » : le serveur REDIRIGE vers /porte-lecture.html, qui ne
            # porte aucune des trois marques. 277 pages rejetees a nouveau,
            # et la publication d un article annulee (plan non refait -> banc
            # rouge). On reconnait donc aussi l adresse d arrivee.
            c_est_la_porte = ("porte-etudes" in corps or "porte-humaine" in corps
                              or "Une question avant d" in corps
                              or "/porte-lecture" in final)
            if c_est_la_porte:
                fichier = os.path.join(racine_courante[0], chemin_courant[0])
                try:
                    vrai = open(fichier, encoding="utf-8", errors="ignore").read(16384)
                except Exception:
                    return False, "porte servie, et fichier illisible"
                if RE_NOINDEX.search(vrai):
                    return False, "la page elle-meme dit noindex"
                return True, "ok (gardee par la porte ; le vrai Google voit la page)"
            if "noindex" in headers.get("X-Robots-Tag", "").lower():
                return False, "X-Robots-Tag noindex"
            if RE_NOINDEX.search(corps):
                return False, "meta noindex dans la page servie"
            return True, "ok"
    except Exception as e:
        return False, str(e)


def url_abs(path):
    # ADRESSE PROPRE PAR DEFAUT (09/09/2026). Le site sert « /article-x » aussi
    # bien que « /article-x.html ». Presque toutes les pages declarent la forme
    # propre dans leur canonical, mais celles qui n en declarent AUCUN
    # retombaient sur la forme .html : deux adresses pour le meme texte, et un
    # moteur de recherche qui doit choisir. On enleve donc « .html » d office ;
    # si cette adresse ne repond pas, l appelant reessaie avec le .html.
    if path == "index.html":
        return ORIGINE + "/"
    propre = path[:-5] if path.endswith(".html") else path
    return ORIGINE + "/" + urllib.parse.quote(propre, safe="/.%-_")


def main():
    dossier = sys.argv[1] if len(sys.argv) > 1 else "essai"
    racine = os.path.join(RACINE_VITRINE, dossier)
    pages = sorted(f for f in os.listdir(racine)
                   if f.endswith(".html") and f not in EXCLUS and not f.startswith("zzz-")
                   and ".avant-" not in f and ".bak" not in f)

    interdits = interdites_par_robots(racine)

    entrees = []
    vues = set()
    for f in pages:
        src = os.path.join(racine, f)
        # on dit au controleur QUEL fichier il examine : s il recoit la porte
        # au lieu de la page, il ira lire la vraie page sur le disque.
        racine_courante[0], chemin_courant[0] = racine, f
        if est_interdit(f, interdits):
            print("  exclu (robots.txt l interdit) :", f)
            continue
        if dit_noindex(src):
            print("  exclu (la page dit noindex) :", f)
            continue
        
        # Adresse que la page désire
        u_base = url_abs(f)
        u = adresse_choisie(src, u_base)
        
        if u in vues:
            print("  exclu (meme adresse canonique qu une autre page) :", f)
            continue
        
        # Vérification en direct (seulement pour la prod)
        if dossier == "prod":
            valide, motif = inspecter_url_en_ligne(u)
            if not valide and not u.endswith(".html"):
                # Filet : une page servie uniquement avec son .html garde sa
                # forme longue plutot que de disparaitre du plan.
                u_html = u + ".html"
                valide2, motif2 = inspecter_url_en_ligne(u_html)
                if valide2:
                    u, valide, motif = u_html, True, motif2
            if not valide:
                print(f"  exclu ({motif}) :", f)
                continue

        vues.add(u)
        lastmod = datetime.date.fromtimestamp(os.path.getmtime(src)).isoformat()
        prio = "1.0" if f == "index.html" else ("0.8" if f.endswith("-en.html") and f == "index-en.html" else "0.5")
        entrees.append((u, lastmod, prio))

    # Qui est la traduction de qui : meme nom, suffixe de langue en moins.
    connues = {u for u, _, _ in entrees}
    def sans_suffixe(u):
        for suf in ("-en", "-ja", "-zh"):
            if u.endswith(suf):
                return u[: -len(suf)]
        return u
    familles = {}
    for u in connues:
        familles.setdefault(sans_suffixe(u), set()).add(u)
    soeurs = {}
    for base, membres in familles.items():
        if len(membres) < 2:
            continue
        for u in membres:
            lignes_langue = []
            for lang, suf in (("fr", ""), ("en", "-en"), ("ja", "-ja"), ("zh", "-zh")):
                cible = base + suf
                if cible in membres:
                    lignes_langue.append(
                        '    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (lang, cible))
            if base in membres:
                lignes_langue.append(
                    '    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % base)
            soeurs[u] = lignes_langue

    lignes = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        "<!-- Sitemap genere depuis les pages publiques qui repondent 200 "
        "(generer-sitemap.py). Lastmod = date du fichier source. -->",
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for u, lm, pr in entrees:
        lignes.append("  <url>")
        lignes.append("    <loc>%s</loc>" % u)
        lignes.append("    <lastmod>%s</lastmod>" % lm)
        lignes.append("    <priority>%s</priority>" % pr)
        # LES QUATRE LANGUES (09/09/2026). Le plan disait « voici mes pages »
        # sans jamais dire lesquelles sont la meme page dans une autre langue.
        # On l ecrit ici aussi : les moteurs relient les versions au lieu de
        # les prendre pour des pages concurrentes.
        for balise in soeurs.get(u, ()):
            lignes.append(balise)
        lignes.append("  </url>")
    lignes.append("</urlset>")

    out = os.path.join(racine, "sitemap.xml")

    # ─────────────────────────────────────────────────────────────────────
    # LE GARDE DU PLAN DU SITE — pose le 22/09/2026.
    #
    # CE QUI EST ARRIVE CE JOUR-LA : ce programme a ecrit un plan de 70
    # adresses par-dessus un plan de 294. Il a efface 224 pages d un coup,
    # SANS RIEN DIRE, et il a affiche « sitemap ecrit » comme un succes.
    # Il a fallu une sauvegarde prise a la main une minute avant pour
    # rattraper. Une sauvegarde prise a la main n est pas une securite.
    #
    # LA REGLE : si le nouveau plan perd plus d UN TIERS des adresses de
    # l ancien, on N ECRIT PAS. On garde l ancien, on dit pourquoi, et on
    # sort en erreur. Perdre un tiers d un site n arrive jamais par hasard :
    # c est toujours que la MESURE s est cassee, pas que les pages ont
    # disparu.
    # Pour passer outre volontairement (vraie suppression de masse) :
    #     PLAN_JE_SAIS_CE_QUE_JE_FAIS=1 python3 deploy/generer-sitemap.py prod
    # ─────────────────────────────────────────────────────────────────────
    avant = 0
    if os.path.exists(out):
        try:
            avant = open(out, encoding="utf-8").read().count("<loc>")
        except Exception:
            avant = 0
    if avant and len(entrees) < avant * 2 / 3:
        if os.environ.get("PLAN_JE_SAIS_CE_QUE_JE_FAIS") != "1":
            print("")
            print("=" * 62)
            print(" STOP — le plan du site n a PAS ete ecrit.")
            print("=" * 62)
            print(" L ancien plan portait %d adresses, le nouveau n en a que %d." % (avant, len(entrees)))
            print(" C est une perte de %d pages (%.0f %%)." % (avant - len(entrees), 100.0 * (avant - len(entrees)) / avant))
            print("")
            print(" Un site ne perd pas un tiers de ses pages tout seul.")
            print(" Regarde d abord les raisons d exclusion affichees plus haut :")
            print("   - « X-Robots-Tag noindex » en masse = le serveur rend une")
            print("     PORTE a la place des pages. Ce n est pas un refus")
            print("     d indexation : le vrai Google, lui, voit les pages.")
            print("   - « status 403 » en masse = le mur anti-robots a pris ce")
            print("     programme pour un robot.")
            print("")
            print(" L ancien plan est garde intact. Rien n a ete efface.")
            return 1

    open(out, "w", encoding="utf-8").write("\n".join(lignes) + "\n")
    print("sitemap ecrit : %s (%d URL)" % (out, len(entrees)))
    if avant:
        print("  (l ancien en portait %d)" % avant)
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
