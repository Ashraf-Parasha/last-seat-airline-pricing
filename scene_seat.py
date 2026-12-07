"""Bilingual explainer video: at what optimal price should the last seats on a plane be sold?
Follows the structure of the report. Rendering (after python last_seat.py and python music.py 330):
  manim -qh --frame_rate 30 -o last_seat_video scene_seat.py Explainer               # English (default)
  VIDEO_LANG=fr manim -qh --frame_rate 30 -o last_seat_video_fr scene_seat.py Explainer  # French"""
import json
import os
from math import exp, lgamma, log
import numpy as np
from manim import *

FR = os.environ.get("VIDEO_LANG", "en") == "fr"
R = json.load(open("results.json"))
NUIT, CYAN, MAGENTA, GRIS, OR = "#0B1026", "#22D3EE", "#E040FB", "#3B4466", "#FBBF24"
VERT, ROUGE, PRUNE, F = "#4ADE80", "#F87171", "#C084FC", "DejaVu Sans"
config.background_color = NUIT
Y, C = R["y_littlewood"], 180

L = lambda fr, en: fr if FR else en                                   # pick the language
nb = lambda v, d=1: f"{v:.{d}f}".replace(".", ",") if FR else f"{v:.{d}f}"
eur = lambda v, d=0: (f"{v:,.{d}f}".replace(",", " ").replace(".", ",") + " €") if FR else f"€{v:,.{d}f}"
pmf = lambda k, lam=45: exp(-lam + k * log(lam) - lgamma(k + 1))
p_au_moins = lambda x: 1 - sum(pmf(k) for k in range(x))             # P(D >= x)
prix_seuil = lambda x: 250 * p_au_moins(x)                            # opportunity cost of the x-th remaining seat

def courbe_revenu(n=1000):                                            # same 1,000 flights as last_seat.py
    rng = np.random.default_rng(0)
    d_bas, d_plein = rng.poisson(200, n), rng.poisson(45, n)
    rev = lambda y: (80 * np.minimum(d_bas, C - y) + 250 * np.minimum(d_plein, C - np.minimum(d_bas, C - y))).mean()
    return np.array([rev(y) for y in range(C + 1)])

def txt(s, size=26, color=WHITE, **kw):
    return Text(s, font=F, font_size=size, color=color, line_spacing=0.9, **kw)

class Explainer(Scene):
    # ---------- helpers ----------
    def st(self, fr, en, attente=None):
        """Bilingual subtitle; same duration in both languages (~16 characters per second)."""
        t = txt(L(fr, en), 26)
        if t.width > 12.6: t.scale_to_fit_width(12.6)
        t.to_edge(DOWN, buff=0.35)
        new = VGroup(BackgroundRectangle(t, color="#050817", fill_opacity=0.85, buff=0.15), t)
        self.play(*([FadeOut(self.sous)] if self.sous else []), FadeIn(new), run_time=0.4)
        self.sous = new
        self.wait(max(2.3, max(len(fr), len(en)) / 16) if attente is None else attente)

    def titre(self, fr, en):
        t = txt(L(fr, en), 34, weight=BOLD).to_edge(UP, buff=0.3)
        self.play(*([FadeOut(self.ttl)] if self.ttl else []), FadeIn(t))
        self.ttl = t

    def nettoyer(self):
        self.play(*[FadeOut(m) for m in self.mobjects if m not in (self.sous, self.ttl)])

    def avion(self):
        corps = RoundedRectangle(width=10, height=2.3, corner_radius=1.1, color=WHITE, stroke_width=2)
        aile = Polygon([0.4, 1.15, 0], [1.9, 1.15, 0], [2.5, 2.2, 0], [1.8, 2.2, 0], color=WHITE, stroke_width=2)
        queue = Polygon([3.9, 1.15, 0], [4.5, 1.15, 0], [4.8, 1.7, 0], [4.4, 1.7, 0], color=WHITE, stroke_width=2)
        av = VGroup(corps, aile, queue, *[m.copy().flip(RIGHT, about_point=ORIGIN) for m in (aile, queue)])
        sieges = VGroup(*[Square(0.2, stroke_width=0, fill_color=GRIS, fill_opacity=1).move_to([-4.2 + 0.29 * r, y, 0])
                          for r in range(30) for y in (-0.8, -0.53, -0.26, 0.26, 0.53, 0.8)])
        return VGroup(av, sieges).shift(0.1 * DOWN)

    def remplir(self, sieges, couleur, rev, cible, duree):
        self.play(LaggedStart(*[s.animate.set_fill(couleur) for s in sieges], lag_ratio=0.05),
                  rev.animate.set_value(cible), run_time=duree, rate_func=linear)

    def carte(self, titre, corps, couleur):
        t = txt(titre, 30, couleur, weight=BOLD)
        c = txt(corps, 24)
        g = VGroup(t, c).arrange(DOWN, buff=0.35)
        cadre = RoundedRectangle(width=max(g.width + 0.8, 8), height=g.height + 0.7, corner_radius=0.2,
                                 color=couleur, stroke_width=2)
        return VGroup(cadre, g).move_to([0, 0.6, 0])

    def histogramme(self):
        x = lambda k: -5 + (k - 20) * 0.17
        barres = VGroup(*[Rectangle(width=0.14, height=pmf(k) * 40, stroke_width=0, fill_opacity=1, fill_color=MAGENTA)
                          .move_to([x(k), -1.6, 0], aligned_edge=DOWN) for k in range(20, 76)])
        axe = Line([x(19), -1.6, 0], [x(76), -1.6, 0], color=WHITE, stroke_width=2)
        rep = VGroup(*[txt(str(k), 20).next_to([x(k), -1.6, 0], DOWN, buff=0.12) for k in (30, 45, 60, 75)])
        return barres, VGroup(axe, rep)

    # ---------- video ----------
    def construct(self):
        self.sous = self.ttl = None
        self.add_sound("music_pad.wav", gain=-8)

        # ===== 1. Research question =====
        self.titre("Les derniers sièges d'un avion", "The last seats on a plane")
        plane = self.avion(); av, sieges = plane
        self.play(Create(av), FadeIn(sieges, lag_ratio=0.005), run_time=2)
        self.st("Un avion de 180 places. La compagnie vend le même siège à deux prix.",
                "A plane with 180 seats. The airline sells the very same seat at two prices.")
        bas = txt(L("Tarif bas : 80 €", "Low fare: €80"), 26, CYAN).move_to([-3.5, 2.6, 0])
        plein = txt(L("Plein tarif : 250 €", "Full fare: €250"), 26, MAGENTA).move_to([3.8, 2.6, 0])
        self.play(FadeIn(bas))
        self.st("Les voyageurs prévoyants réservent tôt et paient 80 €.",
                "Travellers who plan ahead book early and pay €80.")
        self.play(FadeIn(plein))
        self.st("Ceux qui se décident au dernier moment, souvent pour le travail,\npaient 250 €. Mais ils arrivent tard.",
                "Those who decide at the last minute, often for work,\npay €250. But they show up late.")
        rev = ValueTracker(0)
        cpt = always_redraw(lambda: txt(L("Revenu : ", "Revenue: ") + eur(rev.get_value()), 28, OR).move_to([-3.4, 2.6, 0]))
        self.play(FadeOut(bas), FadeOut(plein)); self.add(cpt)
        self.st("Si l'on vend au premier qui se présente…", "If you sell to whoever comes first…", 1.5)
        self.remplir(sieges, CYAN, rev, 80 * C, 5)
        self.st("… l'avion se remplit entièrement de billets à 80 €.", "… the plane fills up entirely with €80 tickets.", 2.5)
        arr = VGroup(*[Dot(radius=0.12, color=MAGENTA).move_to([7.5 + 0.5 * i, 0.6 * ((i % 3) - 1), 0]) for i in range(6)])
        complet = txt(L("COMPLET", "SOLD OUT"), 30, ROUGE, weight=BOLD).move_to([5.8, 1.6, 0])
        self.play(arr.animate.shift(2.3 * LEFT), run_time=1.5)
        self.play(FadeIn(complet), arr.animate.set_color(ROUGE))
        self.st("Quand les clients à 250 € arrivent, il n'y a plus de place :\non doit les refuser.",
                "When the €250 customers arrive, there is no room left:\nthey have to be turned away.")
        self.nettoyer()
        q = txt(L("À quel prix optimal vendre\nles derniers sièges d'un avion ?",
                  "What is the optimal price\nfor the last seats on a plane?"), 40, OR, weight=BOLD).move_to([0, 0.5, 0])
        self.play(FadeOut(self.ttl), Write(q), run_time=2); self.ttl = None
        self.st("D'où notre question. Le pluriel compte : la réponse ne sera pas un prix,\nmais une grille de prix qui dépend des places restantes.",
                "Hence our question. Note the plural: the answer is not one price,\nbut a price grid that depends on how many seats are left.")

        # ===== 2. Definitions =====
        self.nettoyer()
        self.titre("Quelques mots de vocabulaire", "A few key terms")
        defs = [
            (L("Yield management", "Yield management"),
             L("Vendre une capacité fixe et périssable\nau bon client, au bon moment, au bon prix.",
               "Selling a fixed, perishable capacity\nto the right customer, at the right time, at the right price."), CYAN,
             "Un siège vide au décollage est perdu pour toujours :\nle but n'est pas de remplir l'avion, mais de maximiser le revenu.",
             "An empty seat at take-off is lost forever:\nthe goal is not to fill the plane, but to maximise revenue."),
            (L("Coût d'opportunité", "Opportunity cost"),
             L("Ce à quoi l'on renonce en faisant un choix.", "What you give up when you make a choice."), MAGENTA,
             "Vendre un siège 80 € maintenant, c'est renoncer à le vendre\n250 € plus tard. Ce renoncement a une valeur.",
             "Selling a seat for €80 now means giving up the chance\nto sell it for €250 later. That chance has a value."),
            (L("Prix seuil", "Bid price"),
             L("Le coût d'opportunité d'un siège :\nle prix en dessous duquel il ne faut pas le vendre.",
               "A seat's opportunity cost:\nthe price below which it should not be sold."), OR,
             "C'est exactement ce que nous cherchons : le prix optimal\nd'un siège, place par place.",
             "This is exactly what we are after: the optimal price\nof a seat, one seat at a time."),
        ]
        prec = None
        for titre, corps, coul, sfr, sen in defs:
            c = self.carte(titre, corps, coul)
            self.play(*([FadeOut(prec)] if prec else []), FadeIn(c, shift=UP * 0.2))
            self.st(sfr, sen); prec = c
        self.play(FadeOut(prec))
        barres, axe = self.histogramme()
        lp = txt(L("Loi de Poisson : clients plein tarif par vol", "Poisson distribution: full-fare customers per flight"),
                 26, MAGENTA).move_to([0, 2.4, 0])
        self.play(FadeIn(lp), Create(axe), LaggedStart(*[GrowFromEdge(b, DOWN) for b in barres], lag_ratio=0.03), run_time=3)
        self.st("Le nombre de clients à 250 € change d'un vol à l'autre. La loi de Poisson\nle décrit : 45 en moyenne, parfois 35, parfois 55.",
                "The number of €250 customers varies from flight to flight. The Poisson\ndistribution captures this: 45 on average, sometimes 35, sometimes 55.")
        self.nettoyer()
        plane = self.avion(); av, sieges = plane
        for s in sieges[:C - Y]: s.set_fill(CYAN)
        zone = SurroundingRectangle(sieges[-Y:], color=MAGENTA, buff=0.08)
        lz = txt(L(f"seuil de protection : {Y} places", f"protection level: {Y} seats"), 24, MAGENTA).move_to([3.4, 2.6, 0])
        lb = txt(L(f"limite de réservation : {C - Y}", f"booking limit: {C - Y}"), 24, CYAN).move_to([-3.6, 2.6, 0])
        self.play(FadeIn(plane), Create(zone), FadeIn(lz), FadeIn(lb))
        self.st("Le seuil de protection, c'est le nombre de places refusées au tarif bas.\nAu-delà de la limite de réservation, on ferme ce tarif.",
                "The protection level is the number of seats withheld from the low fare.\nOnce the booking limit is reached, that fare is closed.")

        # ===== 3. Method =====
        self.nettoyer()
        self.titre("La méthode", "The method")
        hyp = VGroup(*[txt(s, 24) for s in L(
            ["A320 de 180 places", "Tarifs : 80 € et 250 €", "Clients plein tarif : Poisson, moyenne 45",
             "Les clients bas prix arrivent d'abord", "Ni annulation ni surbooking"],
            ["Airbus A320, 180 seats", "Fares: €80 and €250", "Full-fare customers: Poisson, mean 45",
             "Low-fare customers come first", "No cancellations, no overbooking"])]).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        hyp.move_to([0, 0.5, 0])
        self.play(LaggedStart(*[FadeIn(h, shift=RIGHT * 0.2) for h in hyp], lag_ratio=0.25), run_time=2.5)
        self.st("Le modèle est volontairement simple, avec des hypothèses explicites,\npour que tout le raisonnement tienne en quelques lignes.",
                "The model is deliberately simple, with explicit assumptions,\nso the whole argument fits in a few lines.")
        self.play(FadeOut(hyp))
        etapes = VGroup(*[txt(s, 26, c) for s, c in zip(L(
            ["1. Calculer le prix seuil de chaque siège", "2. En déduire combien de places protéger",
             "3. Vérifier en simulant 1 000 vols"],
            ["1. Compute the bid price of each seat", "2. Derive how many seats to protect",
             "3. Check by simulating 1,000 flights"]), (OR, MAGENTA, CYAN))]).arrange(DOWN, aligned_edge=LEFT, buff=0.4)
        etapes.move_to([0, 0.5, 0])
        self.play(LaggedStart(*[FadeIn(e, shift=RIGHT * 0.2) for e in etapes], lag_ratio=0.4), run_time=2.5)
        self.st("Trois étapes : le prix seuil, puis le nombre de places à protéger,\net enfin une vérification par simulation.",
                "Three steps: the bid price, then the number of seats to protect,\nand finally a check by simulation.")

        # ===== 4. Calculations =====
        self.nettoyer()
        self.titre("Ce que vaut un siège gardé", "What a held-back seat is worth")
        q0 = RoundedRectangle(width=3.6, height=1.5, corner_radius=0.2, color=WHITE).move_to([-4.6, 0.5, 0])
        tq = txt(L("un client à 80 €\nse présente,\nil reste x places", "an €80 customer\nturns up,\nx seats are left"), 22).move_to(q0)
        v = VGroup(RoundedRectangle(width=3.2, height=1.1, corner_radius=0.2, color=CYAN),
                   txt(L("vendre : 80 € sûrs", "sell: €80 for sure"), 22, CYAN)).move_to([0.2, 1.8, 0])
        g = VGroup(RoundedRectangle(width=3.2, height=1.1, corner_radius=0.2, color=MAGENTA),
                   txt(L("garder", "hold it"), 22, MAGENTA)).move_to([0.2, -0.8, 0])
        g1 = txt(L("250 € si au moins x clients\nplein tarif se présentent", "€250 if at least x full-fare\ncustomers show up"), 20, MAGENTA).move_to([4.8, 0.1, 0])
        g2 = txt(L("0 € sinon : le siège part vide", "€0 otherwise: it flies empty"), 20, "#9AA3B8").move_to([4.8, -1.6, 0])
        fl = VGroup(Arrow(q0.get_right(), v.get_left(), buff=0.1), Arrow(q0.get_right(), g.get_left(), buff=0.1),
                    Arrow(g.get_right(), g1.get_left(), buff=0.1, color=MAGENTA), Arrow(g.get_right(), g2.get_left(), buff=0.1, color="#9AA3B8"))
        self.play(Create(q0), FadeIn(tq))
        self.play(GrowArrow(fl[0]), FadeIn(v), GrowArrow(fl[1]), FadeIn(g))
        self.st("À chaque client bon marché, la compagnie fait un pari :\nvendre tout de suite, ou garder le siège.",
                "Every time a budget customer turns up, the airline makes a bet:\nsell now, or hold on to the seat.")
        self.play(GrowArrow(fl[2]), FadeIn(g1), GrowArrow(fl[3]), FadeIn(g2))
        self.st("Garder ne rapporte 250 € que si assez de clients plein tarif arrivent.\nSinon, le siège décolle vide.",
                "Holding only pays €250 if enough full-fare customers come along.\nOtherwise, the seat takes off empty.")
        self.nettoyer()
        formule = txt(L("prix seuil  =  250 €  ×  P(au moins x clients plein tarif)",
                        "bid price  =  €250  ×  P(at least x full-fare customers)"), 28, OR).move_to([0, 2.4, 0])
        self.play(FadeOut(self.ttl), Write(formule)); self.ttl = None
        self.st("La valeur moyenne d'un siège gardé, son coût d'opportunité, est donc\n250 € multiplié par la probabilité de le vendre à ce prix.",
                "So the average value of a held seat, its opportunity cost, is\n€250 times the probability of selling it at that price.")
        barres, axe = self.histogramme()
        self.play(Create(axe), FadeIn(barres))
        xv = ValueTracker(30)
        def maj(gr):
            for k, b in zip(range(20, 76), gr):
                b.set_fill(MAGENTA if k >= round(xv.get_value()) else GRIS)
        self.add(barres); barres.add_updater(maj)
        def panneau():
            x = int(round(xv.get_value())); p = p_au_moins(x); ps = 250 * p
            l1 = txt(L(f"Il reste {x} places : chance de toutes les vendre à 250 € = {nb(100 * p)} %",
                       f"{x} seats left: chance of selling all of them at €250 = {nb(100 * p)}%"), 22)
            l2 = txt(L(f"prix seuil = {eur(ps, 1)}   contre 80 € tout de suite", f"bid price = {eur(ps, 1)}   versus €80 right now"),
                     24, VERT if ps < 80 else ROUGE)
            return VGroup(l1, l2).arrange(DOWN, buff=0.15).move_to([0, 1.35, 0])
        pan = always_redraw(panneau); self.add(pan)
        self.st("La zone magenta montre cette probabilité. Plus il reste de places,\nplus elle diminue, et plus le siège perd de sa valeur.",
                "The magenta area shows that probability. The more seats are left,\nthe smaller it gets, and the less each seat is worth.", 1.5)
        self.play(xv.animate.set_value(Y), run_time=5, rate_func=linear)
        self.st(f"Avec 48 places restantes, le siège vaut encore {nb(prix_seuil(48))} € :\nplus que les 80 € proposés. On refuse le client bon marché.",
                f"With 48 seats left, the seat is still worth €{nb(prix_seuil(48))}:\nmore than the €80 on offer. The budget customer is turned down.")
        self.play(xv.animate.set_value(Y + 1), run_time=1)
        self.st(f"Avec 49 places restantes, il ne vaut plus que {nb(prix_seuil(49))} € :\nmieux vaut vendre à 80 €.",
                f"With 49 seats left, it is only worth €{nb(prix_seuil(49))}:\nbetter to take the €80.")
        self.play(xv.animate.set_value(Y), run_time=1)
        barres.clear_updaters(); pan.clear_updaters()
        self.st("On garde donc 48 places sur 180. C'est la règle de Littlewood, proposée\nen 1972 par un analyste de BOAC, l'ancêtre de British Airways.",
                "So 48 seats out of 180 are protected. This is Littlewood's rule, put forward\nin 1972 by an analyst at BOAC, the forerunner of British Airways.")

        # ===== 5. Results =====
        self.nettoyer()
        self.titre("La grille de prix", "The price grid")
        ax = Axes(x_range=[0, 180, 30], y_range=[0, 260, 50], x_length=10, y_length=4.1, tips=False,
                  axis_config={"color": WHITE, "stroke_width": 2}).move_to([0.3, 0.1, 0])
        gx = VGroup(*[txt(str(v), 18).next_to(ax.c2p(v, 0), DOWN, buff=0.1) for v in range(0, 181, 30)])
        gy = VGroup(*[txt(eur(v), 18).next_to(ax.c2p(0, v), LEFT, buff=0.1) for v in (0, 80, 150, 250)])
        lx = txt(L("places déjà vendues", "seats already sold"), 20).next_to(gx, DOWN, buff=0.1)
        courbe = VMobject(color=PRUNE, stroke_width=5).set_points_as_corners(
            [ax.c2p(n, prix_seuil(C - n)) for n in range(C)])
        l80 = DashedLine(ax.c2p(0, 80), ax.c2p(180, 80), color=CYAN)
        l250 = DashedLine(ax.c2p(0, 250), ax.c2p(180, 250), color=MAGENTA, dash_length=0.05)
        self.play(Create(ax), FadeIn(gx), FadeIn(gy), FadeIn(lx), Create(l80), Create(l250))
        self.play(Create(courbe), run_time=4, rate_func=linear)
        self.st("Voici le prix seuil du siège suivant, selon le remplissage de l'avion.\nTant que l'avion est presque vide, il est quasi nul.",
                "Here is the bid price of the next seat as the plane fills up.\nWhile the plane is nearly empty, it is close to zero.")
        d132 = Dot(ax.c2p(132, prix_seuil(48)), color=CYAN)
        t132 = txt(L("132 ventes : la courbe dépasse 80 €", "132 sold: the curve passes €80"), 20, CYAN).next_to(d132, UL, buff=0.15)
        self.play(FadeIn(d132), FadeIn(t132))
        self.st("Elle franchit les 80 € du tarif bas après 132 ventes :\nc'est là qu'on ferme le tarif bas.",
                "It crosses the €80 low fare after 132 sales:\nthat is when the low fare is closed.")
        d150 = Dot(ax.c2p(137, prix_seuil(43)), color=OR)
        t150 = txt(L("un client à 150 € : accepté jusqu'à 136 ventes", "a €150 customer: accepted up to 136 sales"), 20, OR) \
            .next_to(ax.c2p(137, 150), LEFT, buff=0.5).shift(0.5 * UP)
        self.play(FadeIn(d150), FadeIn(t150))
        self.st("La grille marche pour n'importe quel prix : un client prêt à payer 150 €\nserait accepté tant qu'il reste au moins 44 places.",
                "The grid works for any price: a customer willing to pay €150\nwould be accepted as long as at least 44 seats remain.")
        dfin = Dot(ax.c2p(179, prix_seuil(1)), color=MAGENTA)
        tfin = txt(L("dernier siège : 250 €", "last seat: €250"), 20, MAGENTA).next_to(dfin, UP, buff=0.15).shift(0.6 * LEFT)
        self.play(FadeIn(dfin), FadeIn(tfin))
        self.st("Et le tout dernier siège vaut pratiquement le plein tarif, 250 € :\nil ne faut jamais le brader.",
                "And the very last seat is worth almost the full fare, €250:\nit should never be sold off cheaply.")

        self.nettoyer()
        self.titre("Ce que ça rapporte", "What it earns")
        plane = self.avion(); av, sieges = plane
        zone = SurroundingRectangle(sieges[-Y:], color=MAGENTA, buff=0.08)
        lz = txt(L(f"{Y} places gardées", f"{Y} seats held back"), 24, MAGENTA).move_to([3.6, 2.6, 0])
        self.play(FadeIn(plane), Create(zone), FadeIn(lz))
        rev.set_value(0); self.add(cpt)
        self.st(f"Sur un vol typique : {C - Y} places à 80 €, puis le tarif bas se ferme…",
                f"On a typical flight: {C - Y} seats at €80, then the low fare closes…", 1.2)
        self.remplir(sieges[:C - Y], CYAN, rev, 80 * (C - Y), 4)
        self.st("… et les places gardées partent au plein tarif.", "… and the protected seats go at full fare.", 1.2)
        self.remplir(sieges[C - Y:C - Y + 45], MAGENTA, rev, 80 * (C - Y) + 250 * 45, 3.5)
        self.wait(1)
        self.nettoyer()
        self.titre("Vérification par simulation", "Checking by simulation")
        cr = courbe_revenu(); best = int(cr.argmax())
        ax2 = Axes(x_range=[0, 180, 30], y_range=[10000, 22000, 2000], x_length=10, y_length=4.1, tips=False,
                   axis_config={"color": WHITE, "stroke_width": 2}).move_to([0.3, 0.15, 0])
        gx2 = VGroup(*[txt(str(v), 18).next_to(ax2.c2p(v, 10000), DOWN, buff=0.1) for v in range(0, 181, 30)])
        gy2 = VGroup(*[txt(eur(v), 18).next_to(ax2.c2p(0, v), LEFT, buff=0.1) for v in (12000, 16000, 20000)])
        lx2 = txt(L("places protégées", "seats protected"), 20).next_to(gx2, DOWN, buff=0.1)
        tr = VMobject(color=CYAN, stroke_width=4).set_points_as_corners([ax2.c2p(i, r) for i, r in enumerate(cr)])
        self.play(Create(ax2), FadeIn(gx2), FadeIn(gy2), FadeIn(lx2))
        self.st("Pour vérifier, on simule 1 000 vols et on essaie tous les choix,\nde 0 à 180 places protégées.",
                "To check, we simulate 1,000 flights and try every option,\nfrom 0 to 180 protected seats.", 1.5)
        self.play(Create(tr), run_time=4, rate_func=linear)
        pt = Dot(ax2.c2p(best, cr[best]), color=MAGENTA, radius=0.09)
        lab = txt(L(f"meilleur choix : {best} places", f"best choice: {best} seats"), 22, MAGENTA).next_to(pt, RIGHT, buff=0.25).shift(0.25 * UP)
        self.play(FadeIn(pt), FadeIn(lab), Create(DashedLine(ax2.c2p(best, 10000), ax2.c2p(best, cr[best]), color=MAGENTA)))
        self.st("Le meilleur choix simulé tombe exactement sur 48 places :\nla simulation confirme le calcul.",
                "The best simulated choice lands exactly on 48 seats:\nthe simulation confirms the calculation.")
        self.ax2, self.cr, self.best, self.graphe2 = ax2, cr, best, VGroup(ax2, gx2, gy2, lx2, tr, pt, lab)
        self.nettoyer()
        self.titre("Ce que ça rapporte", "What it earns")
        h = lambda v: 3.4 * v / R["revenu_protege"]
        b1 = Rectangle(width=1.6, height=h(R["revenu_fcfs"]), fill_color=CYAN, fill_opacity=0.9, stroke_width=0).move_to([-2.3, -2.0, 0], aligned_edge=DOWN)
        b2 = Rectangle(width=1.6, height=h(R["revenu_protege"]), fill_color=MAGENTA, fill_opacity=0.9, stroke_width=0).move_to([2.3, -2.0, 0], aligned_edge=DOWN)
        t1 = VGroup(txt(eur(R["revenu_fcfs"]), 24).next_to(b1, UP), txt(L("premier arrivé", "first come, first served"), 20).next_to(b1, DOWN, buff=0.12))
        t2 = VGroup(txt(eur(R["revenu_protege"]), 24).next_to(b2, UP), txt(L(f"{Y} places gardées", f"{Y} seats protected"), 20).next_to(b2, DOWN, buff=0.12))
        gain = txt(f"+{R['gain_pct']:.0f} %" if FR else f"+{R['gain_pct']:.0f}%", 44, OR).move_to([0, -0.4, 0])
        self.play(GrowFromEdge(b1, DOWN), GrowFromEdge(b2, DOWN), FadeIn(t1), FadeIn(t2), run_time=2)
        self.play(Write(gain))
        self.st("En moyenne : 14 472 € par vol au premier arrivé, 21 411 € en gardant\n48 places. Soit 48 % de revenu en plus, avec les mêmes avions.",
                "On average: €14,472 per flight on a first-come basis, €21,411 with 48 seats\nprotected. That is 48% more revenue, from the same planes.")

        # ===== 6. Conclusion and limitations =====
        self.titre("Conclusion et limites", "Conclusion and limits")
        g2 = txt(f"+{R['gain_pct_si_demande_bas_150']:.0f} %" if FR else f"+{R['gain_pct_si_demande_bas_150']:.0f}%", 44, OR).move_to(gain)
        note = txt(L("si 150 clients à 80 €\nau lieu de 200", "with 150 budget customers\ninstead of 200"), 17, OR).next_to(g2, DOWN, buff=0.15)
        self.st("Attention, ce +48 % est un maximum : ici, sans stratégie, les clients\nbon marché prennent toutes les places. C'est le pire cas.",
                "Careful, though: +48% is an upper bound. Here, without a strategy, budget\ncustomers take every seat. It is the worst case.")
        self.play(Transform(gain, g2), FadeIn(note))
        self.st("Avec moins de clients à 80 €, il resterait des places libres\net le gain tomberait à +11 %.",
                "With fewer €80 customers, some seats would stay free anyway,\nand the gain would drop to +11%.")
        self.nettoyer()
        ax2, cr, best = self.ax2, self.cr, self.best
        perte = lambda y: 100 * (1 - cr[y] / cr[best])
        bande = Rectangle(width=ax2.c2p(52, 0)[0] - ax2.c2p(44, 0)[0], height=ax2.y_length, stroke_width=0,
                          fill_color=OR, fill_opacity=0.25).move_to([ax2.c2p(48, 0)[0], ax2.get_center()[1], 0])
        self.play(FadeIn(self.graphe2), FadeIn(bande))
        self.st(f"Bonne nouvelle : la courbe est plate au sommet. 44 ou 52 places au lieu\nde 48 ne coûtent qu'environ {nb(max(perte(44), perte(52)))} % du revenu.",
                f"Good news: the curve is flat at the top. 44 or 52 seats instead of 48\ncost only about {nb(max(perte(44), perte(52)))}% of revenue.")
        d30, d70 = Dot(ax2.c2p(30, cr[30]), color=ROUGE), Dot(ax2.c2p(70, cr[70]), color=ROUGE)
        l30 = txt(f"30 : −{nb(perte(30))} %" if FR else f"30: −{nb(perte(30))}%", 20, ROUGE).next_to(d30, DR, buff=0.1)
        l70 = txt(f"70 : −{nb(perte(70))} %" if FR else f"70: −{nb(perte(70))}%", 20, ROUGE).next_to(d70, UR, buff=0.1)
        self.play(FadeOut(bande), FadeIn(d30), FadeIn(l30), FadeIn(d70), FadeIn(l70))
        self.st("Mais elle est asymétrique : une place gardée en trop coûte au plus 80 €,\nune place manquante jusqu'à 170 €. Dans le doute, gardez-en un peu plus.",
                "But it is lopsided: one seat too many costs at most €80,\none too few up to €170. When in doubt, hold back a few more.")
        self.nettoyer()
        lim = VGroup(*[txt(s, 24) for s in L(
            ["Deux tarifs seulement (les compagnies en gèrent une dizaine)",
             "Clients bas prix et plein tarif arrivent l'un après l'autre",
             "Demande supposée connue exactement",
             "Ni annulations, ni absences, ni surbooking"],
            ["Only two fares (airlines manage about ten)",
             "Budget and full-fare customers arrive one after the other",
             "Demand assumed to be known exactly",
             "No cancellations, no-shows or overbooking"])]).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([0, 0.5, 0])
        self.play(LaggedStart(*[FadeIn(m, shift=RIGHT * 0.2) for m in lim], lag_ratio=0.3), run_time=2.5)
        self.st("Le modèle a ses limites. Les compagnies vont plus loin, avec plus\nde tarifs et un prix seuil recalculé à chaque réservation.",
                "The model has its limits. Airlines go further, with more fares\nand a bid price recalculated after every booking.")
        self.nettoyer()
        self.titre("En résumé", "In a nutshell")
        fin = VGroup(txt(L("Un siège se vend s'il rapporte plus que", "Sell a seat only if it brings in more than"), 28),
                     txt(L("plein tarif × chance de le vendre plus tard", "full fare × chance of selling it later"), 32, OR),
                     txt(L(f"dernier siège ≈ 250 €   ·   {Y} places protégées   ·   jusqu'à +48 %",
                           f"last seat ≈ €250   ·   {Y} seats protected   ·   up to +48%"), 24, CYAN)).arrange(DOWN, buff=0.45).move_to([0, 0.5, 0])
        self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.2) for m in fin], lag_ratio=0.5), run_time=3)
        self.st("Une idée simple, utilisée par toutes les compagnies aériennes,\nmais aussi par les hôtels, les trains et les salles de concert.",
                "A simple idea, used by every airline,\nbut also by hotels, railways and concert halls.")
        self.play(FadeOut(self.sous)); self.wait(2)
