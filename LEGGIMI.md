# Libreria finestre 1.1 – `finestra_comune.py`

© 2026 Edoardo Battistel · licenza BSD-3

Tutte le lezioni sulle finestre Tk (regole 1–20 del riepilogo) in un modulo solo, provato una volta per tutte.

## File

| File | A cosa serve |
|---|---|
| `finestra_comune.py` | la libreria (da **copiare** nella cartella di ogni programma) |
| `prova_finestra.py` | finestra con tutti i mattoni + `--autotest` |
| `prova_finestra.png` | icona della prova |
| `controlla_versioni_finestra.sh` | dice quali programmi hanno una copia vecchia |

## Prova (Edoardo, una volta sola)

```bash
cd ~/Claude/Astropy/libreria_finestre/versione_1.1
{ python3 prova_finestra.py --autotest; } 2>&1 | tee ~/Claude/Astropy/prova_finestra.txt
python3 prova_finestra.py --scala 100     # screenshot delle schede «Orbita» e «Affollato»
python3 prova_finestra.py --scala 150
python3 prova_finestra.py --scala 200
```

L'autotest finisce con `AUTOTEST SUPERATO` o `AUTOTEST CON ERRORI` (con la riga «PROBLEMA …» che dice chi copre chi).

## Come si usa in un programma

```python
import finestra_comune as fc

f = fc.Finestra("CurveRotazione", "Curve di rotazione 1.0 – le galassie girano troppo in fretta",
                programma="curve_rotazione", icona="curve_rotazione.png", versione="1.0",
                impostazioni_base={"galassia": "M 33"}, autotest=autotest)
pannello = fc.PannelloDiviso(f.corpo); pannello.pack(fill="both", expand=True)
col = fc.ColonnaScorrevole(pannello); destra = fc.ttk.Frame(pannello); pannello.metti(col, destra)
col.aggiungi(fc.RigaTendina(col.interno, "Galassia", ["M 33", "NGC 3198"]))
col.aggiungi(fc.Spunta(col.interno, "Testo lungo che va a capo da solo"))
col.aggiungi(f.tendina_scala(col.interno))
schede = fc.Schede(destra); schede.pack(fill="both", expand=True)
g = fc.Grafico(schede.aggiungi("Curva"), disegna=lambda fig: ...); g.pack(fill="both", expand=True)
f.barra.pulsante("Esci", f.chiudi)
f.avvia()
```

Nel file `.desktop`: `StartupWMClass=` + `fc.classe_finestra("CurveRotazione")` → `Curverotazione`.

## Mattoni

- `Finestra` – `tk.Tk(className=…)`, 88 % dello schermo, icona, firma, tema clam, scala 100–200 % (base fissa 13 punti), `barra` (in basso, impacchettata prima) e `corpo`; `messaggio`, `errore`, `domanda` (finestre proprie ridimensionabili), `scegli_file`, `salva_file`, `scegli_cartella` (zenity, ripiego su Tk), `tendina_scala`, `nascondi_da_scala`, `stato`, `al_cambio_scala`, `impostazioni`.
- `Etichetta`, `Suggerimento`, `Spunta`, `RigaTendina` (corta o `larga=True`), `RigaCampo`, `Contatore` (− / +), `RigaPulsanti` (fila fissa, per la colonna), `RigaACapo` (fila che va a capo da sola: barra in basso e pulsanti dei grafici), `ColonnaScorrevole` (con `caratteri=0` è una pagina di testo lunga in una scheda), `PannelloDiviso` (sashpos), `PulsanteOpzioni`, `Schede`, `Grafico`, `Tabella`, `Registro`, `Lavoro` (calcoli in sottofondo).
- Funzioni: `avvia_esterno`, `ambiente_esterno`, `ambiente_esterno_attivo` (per ffmpeg degli MP4), `apri_con_sistema`, `risorsa`, `legenda_fuori`, `firma_figura`, `nascondi` / `mostra`, `aspetta`, `controlla_finestra` (autotest comune).

## Regole d'uso

- Nella colonna di sinistra i mattoni si mettono con `col.aggiungi(...)` (grid, una riga ciascuno).
- Grafici: disegnare sempre con `grafico.disegna(funzione)`, dove `funzione(figura)` disegna da capo (si richiama da sola a ogni cambio di misura, scheda o scala). Testi dei risultati in inglese.
- Niente emoji nei testi, niente accenti combinanti (R̂): l'autotest li segnala.
- Autotest del programma: `Finestra(..., autotest=True)` (impostazioni di base, messaggi che non aspettano, niente zenity), poi `fc.controlla_finestra(f)`.
- PyInstaller con grafici: `--hidden-import PIL._tkinter_finder`.

## Novità della 1.1 (dopo il primo autotest sul PC)

- Pulsanti della barra in basso e dei grafici in una `RigaACapo`: vanno a capo invece di essere tagliati.
- Spazio attorno ai nomi delle linguette legato al carattere delle linguette (al 200 % valeva ~700 pixel).
- Una tendina larga allarga la colonna fino a 48 «0» per mostrare il valore più lungo.
- Autotest: la cornice interna della colonna scorrevole non è più segnalata come «fuori dal bordo».

## Limiti noti

- Le schede dentro altre schede vengono controllate solo sulla linguetta che mostrano.
- Su Wayland `winfo_containing` funziona solo dentro la finestra stessa (va bene per l'autotest).
