#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Prova finestra – tutti i mattoni della libreria finestra_comune in una finestra sola
© 2026 Edoardo Battistel

Uso:
  prova_finestra.py                 apre la finestra (dimensione testo salvata, predefinita 150 %)
  prova_finestra.py --scala 200     apre la finestra al 200 % (anche 100, 125, 150, 175)
  prova_finestra.py --autotest      prova completa: parti senza finestra + finestra vera a 100/150/200 %
  prova_finestra.py --autotest --lento   come sopra, ma lascia vedere ogni vista più a lungo

Edoardo: aprire la finestra a 100, 150 e 200 % e fare uno screenshot per scala
(scheda «Orbita» e scheda «Affollato»). Se va bene, vale per tutti i programmi.
"""
import argparse
import math
import os
import sys
import tempfile
import time
import traceback

import finestra_comune as fc

VERSIONE = fc.VERSIONE_FINESTRA
NOME = "Prova finestra"
TITOLO = f"{NOME} {VERSIONE} – tutti i mattoni della libreria comune"
CLASSE = "ProvaFinestra"          # StartupWMClass=Provafinestra
PROGRAMMA = "prova_finestra"

# regola 12: testi brevi; una tendina larga allarga la colonna al massimo fino a 48 «0»
CATALOGHI = ["Gillessen 2017 (orbite di 40 stelle)",
             "Chu 2018 (velocità Keck di S2)",
             "Chu 2023 (velocità Keck di 28 stelle)"]


# =========================================================================== disegni di prova
def disegna_orbita(fig, e=0.88, giri=0.0):
    """Orbita ellittica con punti e barre d'errore: testi, assi, legenda dentro."""
    import numpy as np
    ax = fig.add_subplot(111)
    t = np.linspace(0, 2 * math.pi, 400)
    a = 1.0
    x = a * (np.cos(t) - e)
    y = a * math.sqrt(1 - e * e) * np.sin(t)
    c, s = math.cos(giri), math.sin(giri)
    ax.plot(c * x - s * y, s * x + c * y, color="#1d4ed8", label="fitted orbit")
    rng = np.random.default_rng(1)
    tt = np.linspace(0.2, 6.0, 25)
    xp = a * (np.cos(tt) - e) + rng.normal(0, 0.02, tt.size)
    yp = a * math.sqrt(1 - e * e) * np.sin(tt) + rng.normal(0, 0.02, tt.size)
    ax.errorbar(c * xp - s * yp, s * xp + c * yp, xerr=0.02, yerr=0.02, fmt="o", ms=4, color="#f59e0b",
                ecolor="#9ca3af", label="positions (test)")
    ax.plot([0], [0], "k*", ms=12, label="Sgr A*")
    ax.set_aspect("equal", adjustable="datalim")
    ax.set_xlabel("Δ RA (arcsec)")
    ax.set_ylabel("Δ Dec (arcsec)")
    ax.set_title(f"Test orbit (e = {e:.2f})")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper right")


def disegna_affollato(fig):
    """14 curve con la legenda fuori a destra (regola 20)."""
    import numpy as np
    ax = fig.add_subplot(111)
    x = np.linspace(0, 10, 300)
    for i in range(14):
        ax.plot(x, np.sin(x + i * 0.4) * (1 + 0.08 * i), label=f"star S{i + 1:02d} (test)")
    ax.set_xlabel("time (yr)")
    ax.set_ylabel("radial velocity (km/s)")
    ax.set_title("Crowded plot, legend outside")
    fc.legenda_fuori(ax)


def disegna_immagine(fig):
    """Due pannelli affiancati con barra dei colori: titoli corti (lezione del buco nero)."""
    import numpy as np
    yy, xx = np.mgrid[-1:1:300j, -1:1:300j]
    rng = np.random.default_rng(2)
    img = np.exp(-(xx ** 2 + (yy / 0.4) ** 2) * 6) + 0.05 * rng.normal(size=xx.shape)
    for i, (titolo, mappa) in enumerate((("Ks band", "inferno"), ("H band", "viridis"))):
        ax = fig.add_subplot(1, 2, i + 1)
        im = ax.imshow(img if i == 0 else img.T, origin="lower", cmap=mappa, extent=(-5, 5, -5, 5))
        ax.set_title(titolo)
        ax.set_xlabel("arcmin")
        fig.colorbar(im, ax=ax, shrink=0.8, label="flux (a.u.)")


# =========================================================================== finestra
class Prova:
    def __init__(self, f):
        self.f = f
        self.lavoro = None
        self.giri = 0.0
        tk, ttk = fc.tk, fc.ttk

        pannello = fc.PannelloDiviso(f.corpo, f)
        pannello.pack(fill="both", expand=True)
        col = self.colonna = fc.ColonnaScorrevole(pannello, f)
        destra = ttk.Frame(pannello, padding=(4, 4, 4, 0))
        pannello.metti(col, destra)
        self.pannello = pannello

        # ------------------------------------------------ colonna di sinistra
        i = col.interno
        col.aggiungi(ttk.Label(i, text="Opzioni di prova", style="Titolo.TLabel"))
        self.intro = col.aggiungi(fc.Etichetta(
            i, "Questa finestra contiene tutti i mattoni della libreria comune. Cambia la dimensione del "
               "testo e controlla che niente sia tagliato o coperto. Dal 180 % questa frase sparisce."))
        f.nascondi_da_scala(self.intro)
        self.opzioni = ttk.Frame(i)
        self.opzioni.columnconfigure(0, weight=1)
        self.bt_opzioni = col.aggiungi(fc.PulsanteOpzioni(i, self.opzioni, f), sticky="w")
        col.aggiungi(self.opzioni)
        o = self.opzioni
        righe = [
            fc.RigaTendina(o, "Banda", ["J", "H", "K"], comando=lambda v: f.stato(f"Banda {v}")),
            fc.RigaTendina(o, "Catalogo delle orbite", CATALOGHI, larga=True),
            fc.RigaTendina(o, "Passi della catena MCMC", ["40 000", "100 000", "200 000"]),
            fc.RigaCampo(o, "Raggio del campo (primi d'arco)", tk.StringVar(f.radice, value="10"), caratteri=6),
            fc.Contatore(o, "Numero di stelle", 1, 7, 3),
            fc.Spunta(o, "Aggiungi le velocità Keck fino al 2018, pericentro compreso (Do 2019, solo S2)",
                      tk.BooleanVar(f.radice, value=True)),
            fc.Spunta(o, "Precessione di Schwarzschild libera (f_SP)"),
            f.tendina_scala(o),
        ]
        self.righe = righe
        self.tendina_catalogo = righe[1]
        self.campo_raggio = righe[3]
        self.contatore = righe[4]
        self.spunta_keck = righe[5]
        for n, r in enumerate(righe):
            r.grid(row=n, column=0, sticky="ew", pady=(0, 8))
        self.suggerimento = col.aggiungi(fc.Suggerimento(i, f))
        rp = col.aggiungi(fc.RigaPulsanti(i, f), sticky="w")
        self.bt_calcola = rp.pulsante("Calcola", self.calcola, grande=True)
        self.bt_ferma = rp.pulsante("Ferma", self.ferma)
        self.bt_ferma.state(["disabled"])
        rp2 = col.aggiungi(fc.RigaPulsanti(i, f), sticky="w")
        rp2.pulsante("Messaggio lungo", self.messaggio_lungo)
        rp2.pulsante("Domanda", self.domanda)

        # ------------------------------------------------ schede a destra
        sc = self.schede = fc.Schede(destra, f)
        sc.pack(fill="both", expand=True)
        self.g_orbita = fc.Grafico(sc.aggiungi("Orbita"), f, nome_file="orbita_prova")
        self.g_orbita.pack(fill="both", expand=True)
        self.g_orbita.disegna(lambda fig: disegna_orbita(fig, giri=self.giri))
        self.g_affollato = fc.Grafico(sc.aggiungi("Affollato"), f, disegna_affollato, nome_file="affollato_prova")
        self.g_affollato.pack(fill="both", expand=True)
        self.g_immagine = fc.Grafico(sc.aggiungi("Immagini"), f, disegna_immagine, nome_file="immagini_prova")
        self.g_immagine.pack(fill="both", expand=True)
        self.tabella = fc.Tabella(sc.aggiungi("Tabella"), [
            ("stella", "stella", "S0-102 "), ("data", "data", "2018.712 "), ("ra", "Δ RA (″)", "−0.0123 "),
            ("dec", "Δ Dec (″)", "+0.1645 "), ("rv", "velocità (km/s)", "+4016.0 ± 15 "),
            ("note", "note", "Keck, Do et al. 2019")], f)
        self.tabella.pack(fill="both", expand=True)
        for k in range(60):
            self.tabella.inserisci((f"S{k % 40 + 1}", f"{2000 + k * 0.3:.3f}", f"{math.sin(k) * 0.1:+.4f}",
                                    f"{math.cos(k) * 0.1:+.4f}", f"{1000 * math.sin(k / 3):+.1f}", "prova"))
        pagina_reg = sc.aggiungi("Registro")
        self.registro = fc.Registro(pagina_reg, f)
        self.registro.pack(fill="both", expand=True)
        self.registro.scrivi(f"{TITOLO} · {fc.FIRMA}")
        self.registro.scrivi("Qui scrivono i calcoli in sottofondo (pulsante «Calcola»).")
        # 1.1: al 200 % il testo è più alto della scheda: pagina scorrevole
        scorre = fc.ColonnaScorrevole(sc.aggiungi("Testo"), f, caratteri=0)   # pagina, non colonna
        scorre.pack(fill="both", expand=True)
        pagina_testo = scorre.interno
        ttk.Label(pagina_testo, text="Testi che vanno a capo", style="Titolo.TLabel").grid(row=0, column=0, sticky="w")
        for n, frase in enumerate((
                "Ogni etichetta della libreria va a capo seguendo la larghezza che ha davvero: allarga e "
                "restringi la finestra e il testo deve sempre restare tutto visibile, senza tagli a destra.",
                "Le frecce delle tendine, i quadratini delle spunte, le barre di scorrimento, le righe "
                "della tabella e le linguette delle schede crescono insieme al testo.",
                "I grafici usano dpi legati all'altezza della riga di testo, misurano la scheda visibile e "
                "si ridisegnano 60 millisecondi dopo ogni cambio di misura o di scheda.")):
            fc.Etichetta(pagina_testo, frase, f).grid(row=n + 1, column=0, sticky="ew", pady=(10, 0))

        # ------------------------------------------------ barra in basso
        b = f.barra
        b.pulsante("Scegli un file FITS…", self.scegli_file)
        b.pulsante("Scegli una cartella…", self.scegli_cartella)
        b.pulsante("Apri la cartella personale", lambda: fc.apri_con_sistema(os.path.expanduser("~")))
        b.pulsante("Esci", f.chiudi)
        f.stato(f"Libreria finestre {VERSIONE}: testo al {int(f.scala * 100)} %")
        f.al_cambio_scala(lambda s: f.stato(f"Libreria finestre {VERSIONE}: testo al {int(round(s * 100))} %"))

    # ---------------------------------------------------------------- azioni
    def calcola(self, passi=30, pausa=0.08):
        def lavoro(avvisa, fermo):
            for k in range(passi):
                if fermo.is_set():
                    avvisa("Calcolo fermato")
                    return None
                time.sleep(pausa)
                self.registro.scrivi(f"passo {k + 1:3d}/{passi}: χ² = {100 / (k + 1):.3f}")
                if k % 5 == 4:
                    avvisa(f"Calcolo in corso: {k + 1} passi su {passi}")
            return passi

        def fine(risultato):
            self.bt_ferma.state(["disabled"])
            if risultato:
                self.giri += 0.4
                self.g_orbita.disegna(lambda fig: disegna_orbita(fig, giri=self.giri))
                self.f.stato(f"Calcolo finito: {risultato} passi")
                self.suggerimento.nascondi()
        self.suggerimento.mostra("Calcolo in corso: «Calcola» resta spento finché non finisce.")
        self.bt_ferma.state(["!disabled"])
        self.lavoro = fc.Lavoro(self.f, lavoro, al_termine=fine, pulsanti=[self.bt_calcola])
        return self.lavoro

    def ferma(self):
        if self.lavoro is not None:
            self.lavoro.ferma()

    def messaggio_lungo(self):
        self.f.messaggio("Messaggio di prova",
                         "Questa è una finestra di messaggio propria della libreria: è ridimensionabile, il "
                         "testo va a capo seguendo la larghezza e si può selezionare e copiare.\n\n"
                         + "Riga lunga di prova per vedere come va a capo il testo. " * 8)

    def domanda(self):
        si = self.f.domanda("Domanda di prova", "Ti piace come si vedono i pulsanti a questa dimensione del testo?")
        self.f.stato("Risposta: sì" if si else "Risposta: no")

    def scegli_file(self):
        p = self.f.scegli_file("Scegli un file FITS", os.path.expanduser("~/Scrivania/Astronomia"),
                               [("File FITS", "*.fits *.fit *.fts *.fits.gz")])
        self.f.stato(f"Scelto: {p}" if p else "Nessun file scelto")

    def scegli_cartella(self):
        p = self.f.scegli_cartella("Scegli una cartella", os.path.expanduser("~"))
        self.f.stato(f"Scelta: {p}" if p else "Nessuna cartella scelta")


def crea(autotest=False, scala=None, cartella_impostazioni=None):
    f = fc.Finestra(CLASSE, TITOLO, programma=PROGRAMMA, icona="prova_finestra.png", versione=VERSIONE,
                    autotest=autotest, scala=scala, cartella_impostazioni=cartella_impostazioni)
    return f, Prova(f)


# =========================================================================== autotest
def autotest(lento=False):
    esiti = []

    def prova(nome, ok, dettaglio=""):
        esiti.append(bool(ok))
        print(f"[{'ok' if ok else 'ERRORE'}] {nome}  {dettaglio}", flush=True)

    print(f"{TITOLO} – autotest ({time.strftime('%Y-%m-%d %H:%M')})  {fc.FIRMA}")
    print(f"Python {sys.version.split()[0]}, Tk {fc.tk.TkVersion}, libreria finestra_comune {fc.VERSIONE_FINESTRA}")

    # ------------------------------------------------ parti senza finestra
    prova("classe della finestra per StartupWMClass", fc.classe_finestra(CLASSE) == "Provafinestra",
          fc.classe_finestra(CLASSE))
    vecchio = dict(os.environ)
    try:
        os.environ["LD_LIBRARY_PATH"] = "/tmp/_MEIxyz"
        os.environ["LD_LIBRARY_PATH_ORIG"] = "/usr/lib/vero"
        env = fc.ambiente_esterno()
        with fc.ambiente_esterno_attivo():
            dentro = os.environ.get("LD_LIBRARY_PATH")
        dopo = os.environ.get("LD_LIBRARY_PATH")
        prova("LD_LIBRARY_PATH ripristinato per zenity/ffmpeg/xdg-open",
              env["LD_LIBRARY_PATH"] == "/usr/lib/vero" and dentro == "/usr/lib/vero" and dopo == "/tmp/_MEIxyz")
    finally:
        os.environ.clear()
        os.environ.update(vecchio)
    prova("riconoscimento delle emoji",
          fc.ha_emoji("Salva \U0001F4BE") and fc.ha_emoji("Stella ★") and not fc.ha_emoji("Avanti → − … ± °"))
    prova("riconoscimento degli accenti combinanti", fc.ha_accenti_combinanti("R̂") and not fc.ha_accenti_combinanti("è à"))
    with tempfile.TemporaryDirectory() as tmp:
        imp = fc.Impostazioni("prova", {"stelle": "S2"}, cartella=tmp)
        imp.imposta("scala", 2.0)
        riletta = fc.Impostazioni("prova", {"stelle": "S2"}, cartella=tmp)
        base = fc.Impostazioni("prova", {"stelle": "S2"}, autotest=True, cartella=tmp)
        scala_base = base["scala"]
        base.imposta("scala", 1.0)
        dopo_autotest = fc.Impostazioni("prova", cartella=tmp)
        prova("impostazioni JSON (e autotest che non le tocca)",
              riletta["scala"] == 2.0 and riletta["stelle"] == "S2" and scala_base == fc.SCALA_PREDEFINITA
              and dopo_autotest["scala"] == 2.0, str(imp.file))
    for modulo in ("matplotlib", "numpy"):
        try:
            __import__(modulo)
            prova(modulo, True)
        except Exception as e:
            prova(modulo, False, f"{type(e).__name__}: {e}")
    try:
        from matplotlib.backends import backend_tkagg  # noqa: F401
        import PIL._tkinter_finder  # noqa: F401  (per PyInstaller: --hidden-import PIL._tkinter_finder)
        prova("matplotlib TkAgg e Pillow per Tk", True)
    except Exception as e:
        prova("matplotlib TkAgg e Pillow per Tk", False, f"{type(e).__name__}: {e}")
    prova("icona", os.path.exists(fc.risorsa("prova_finestra.png")), fc.risorsa("prova_finestra.png"))

    # ------------------------------------------------ finestra vera
    if not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        prova("finestra (saltata: nessuno schermo)", True)
    else:
        f = None
        try:
            with tempfile.TemporaryDirectory() as tmp:
                f, app = crea(autotest=True, cartella_impostazioni=tmp)
                r = f.radice
                fc.aspetta(r, 1.0)
                sw, sh = r.winfo_screenwidth(), r.winfo_screenheight()
                prova("prima apertura all'88 % dello schermo",
                      abs(r.winfo_width() - 0.88 * sw) < 0.05 * sw and abs(r.winfo_height() - 0.88 * sh) < 0.08 * sh,
                      f"schermo {sw}×{sh}, finestra {r.winfo_width()}×{r.winfo_height()}")
                prova("impostazioni di base nell'autotest", f.scala == fc.SCALA_PREDEFINITA, f"{int(f.scala * 100)} %")
                prova("base del testo fissa (13 punti al 100 %)",
                      fc.tkfont.nametofont("TkDefaultFont", root=r).actual("size") == round(13 * f.scala),
                      f"{fc.tkfont.nametofont('TkDefaultFont', root=r).actual('size')} punti al {int(f.scala * 100)} %")
                # opzioni nascoste e rimostrate
                app.bt_opzioni.invoke()
                fc.aspetta(r, 0.2)
                nascoste = app.opzioni.winfo_manager() == ""
                app.bt_opzioni.invoke()
                fc.aspetta(r, 0.2)
                prova("«Nascondi opzioni / Mostra opzioni»", nascoste and app.opzioni.winfo_manager() == "grid")
                # calcolo in sottofondo
                lav = app.calcola(passi=12, pausa=0.02)
                spento = app.bt_calcola.instate(["disabled"])
                t0 = time.time()
                while lav.attivo and time.time() - t0 < 10:
                    fc.aspetta(r, 0.1)
                prova("calcolo in sottofondo (pulsante spento, registro, fine)",
                      spento and lav.risultato == 12 and app.bt_calcola.instate(["!disabled"])
                      and app.registro.righe_scritte >= 14, f"{app.registro.righe_scritte} righe nel registro")
                prova("messaggi e domande (in autotest non aspettano)",
                      f.domanda("Prova", "Domanda dell'autotest") is True)
                # la frase introduttiva sparisce dal 180 %
                f.applica_scala(2.0, salva=False)
                fc.aspetta(r, 0.3)
                via = app.intro.winfo_manager() == ""
                f.applica_scala(1.0, salva=False)
                fc.aspetta(r, 0.3)
                prova("frase introduttiva nascosta dal 180 %", via and app.intro.winfo_manager() == "grid")
                # il controllo comune a 100/150/200 %
                print("Controllo della finestra alla dimensione vera:")
                n, problemi = fc.controlla_finestra(f, pausa=1.2 if lento else 0.35)
                prova("finestra a 100/150/200 % (comandi visibili, testi che ci stanno, grafici giusti)",
                      n > 100 and not problemi, f"{n} controlli, {len(problemi)} problemi")
                # salvataggio di un grafico (senza finestra di scelta)
                png = os.path.join(tmp, "orbita.png")
                f.schede[0].select(0)
                fc.aspetta(r, 0.4)
                app.g_orbita.figura.savefig(png, dpi="figure")
                prova("grafico salvato in PNG", os.path.getsize(png) > 10000, f"{os.path.getsize(png) // 1024} kB")
                f.chiudi()
                f = None
        except Exception as e:
            prova("finestra", False, f"{type(e).__name__}: {e}\n{traceback.format_exc()[-1500:]}")
            if f is not None:
                f.chiudi()
    ok = all(esiti)
    print(f"{sum(esiti)}/{len(esiti)} prove riuscite")
    print("AUTOTEST SUPERATO" if ok else "AUTOTEST CON ERRORI")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=TITOLO)
    ap.add_argument("--autotest", action="store_true", help="prova completa e uscita")
    ap.add_argument("--lento", action="store_true", help="con --autotest: ogni vista resta visibile più a lungo")
    ap.add_argument("--scala", type=int, choices=[100, 125, 150, 175, 200], help="dimensione del testo in %%")
    a = ap.parse_args()
    if a.autotest:
        sys.exit(autotest(a.lento))
    f, _ = crea(scala=a.scala / 100 if a.scala else None)
    f.avvia()


if __name__ == "__main__":
    main()
