# Tk Common Widgets (Libreria finestre)

**One Python module that makes Tkinter windows large, readable and scalable – tested once, copied into every program.**

`finestra_comune.py` collects everything learned while building more than twenty astronomy programs with Tkinter on a HiDPI Ubuntu laptop (Tk sees the 14" screen as 3072×1728): text that can be scaled from 100 % to 200 %, controls that grow with the text, plots that stay readable, buttons that are never cut or hidden, and a self-test that checks all of this automatically. The interface language of the widgets is Italian; scientific output (plots) is meant to be in English.

© 2026 Edoardo Battistel · BSD 3-Clause License

## Why

With the default Tk theme, scaling only the fonts is not enough: combobox arrows, check boxes, scrollbars, table rows, notebook tabs and the matplotlib toolbar stay tiny, labels do not wrap, buttons at the end of a row are silently cut, and plots drawn with the wrong dpi have microscopic labels. Every program needed several "graphics only" releases to fix the same problems. This module fixes them once.

## What it does

- **`Finestra`** – main window: `tk.Tk(className=…)` (use `classe_finestra(name)` for `StartupWMClass` in the `.desktop` file), opens at 88 % of the screen, icon, signature, `clam` theme, a fixed bottom bar packed *before* the content (so it never falls off the screen) and an expanding `corpo` frame.
- **Text scale 100–200 %** (default 150 %) on a *fixed* 13-point base; padding, combobox arrows, check-box indicators, scrollbars, Treeview row height, tab padding and sash thickness are all proportional to the real line height. A "Dimensione testo" combobox stores the choice in `~/.config/<program>/impostazioni.json`.
- **Widgets that behave at any scale:** wrapping labels (`Etichetta`), check boxes with wrapping text (`Spunta`), one grid per option row (`RigaTendina`, `RigaCampo`, `Contatore` with big − / + buttons), fixed button rows (`RigaPulsanti`) and **rows that wrap automatically** (`RigaACapo`), a scrollable command column whose width comes from the font, never from wrapping labels (`ColonnaScorrevole`), a paned layout that places its sash explicitly (`PannelloDiviso`), "hide/show options" (`PulsanteOpzioni`), notebooks whose tab font shrinks down to 9 points until all tabs fit (`Schede`), tables, a thread-safe log (`Registro`) and background jobs that disable their buttons while running (`Lavoro`).
- **`Grafico`** – matplotlib inside Tk: dpi tied to the text line height (`linespace / 1.2 × 0.85 × 72 / 10`) and limited so the figure is at least 7 × 4.5 inches, redrawn 60 ms after every resize, tab change or scale change and only when visible, `constrained_layout`, legends outside crowded plots (`legenda_fuori`), the matplotlib toolbar hidden and replaced by large buttons (Inizio, Indietro, Avanti, Sposta, Ingrandisci, Salva…).
- **Dialogs** – own resizable message and question windows with wrapping, selectable text (instead of the small fixed `messagebox`), and file/folder choosers through **zenity** (GNOME dialog, scales with the desktop) with a Tk fallback.
- **External programs from PyInstaller executables** – `avvia_esterno`, `ambiente_esterno_attivo` and `apri_con_sistema` restore `LD_LIBRARY_PATH` (zenity, ffmpeg launched by matplotlib, xdg-open).
- **Self-test `controlla_finestra(f, scale=(1.0, 1.5, 2.0))`** – at the real window size, for every scale and every notebook tab it checks that the widget at the centre of each button/combobox/check box/entry is that widget (and prints who covers whom), that button and combobox texts fit, that nothing leaves the window or the screen, that tabs fit, that command columns are not squeezed, that plots match the visible tab size, and that no texts contain emoji (colour glyphs can crash Tk on Linux) or combining accents.

## Quick start

```bash
sudo apt install python3-tk          # if tkinter is missing
pip install matplotlib numpy Pillow
python3 prova_finestra.py            # test window with every widget
python3 prova_finestra.py --scala 200
python3 prova_finestra.py --autotest # ends with "AUTOTEST SUPERATO"
```

Minimal program:

```python
import finestra_comune as fc

f = fc.Finestra("MyProgram", "My program 1.0 – subtitle", programma="my_program", versione="1.0")
pannello = fc.PannelloDiviso(f.corpo); pannello.pack(fill="both", expand=True)
col = fc.ColonnaScorrevole(pannello); destra = fc.ttk.Frame(pannello); pannello.metti(col, destra)
col.aggiungi(fc.RigaTendina(col.interno, "Galaxy", ["M 33", "NGC 3198"]))
col.aggiungi(fc.Spunta(col.interno, "A long option text that wraps by itself"))
col.aggiungi(f.tendina_scala(col.interno))
schede = fc.Schede(destra); schede.pack(fill="both", expand=True)
g = fc.Grafico(schede.aggiungi("Plot"), disegna=lambda fig: fig.add_subplot().plot([1, 2, 3]))
g.pack(fill="both", expand=True)
f.barra.pulsante("Esci", f.chiudi)
f.avvia()
```

The module is meant to be **copied** into each program's folder (so every repository is complete and PyInstaller picks it up by itself; with plots add `--hidden-import PIL._tkinter_finder`). `controlla_versioni_finestra.sh` lists the programs that carry an old copy.

## Files

| File | Purpose |
|---|---|
| `finestra_comune.py` | the library (`VERSIONE_FINESTRA = "1.1"`) |
| `prova_finestra.py` | test window with every widget, `--scala`, `--autotest`, `--lento` |
| `prova_finestra.png` | icon of the test window |
| `controlla_versioni_finestra.sh` | finds old copies of the library in `~/Claude/Astropy` |
| `LEGGIMI.md` | Italian guide |

## Tested

On Ubuntu (Python 3.14, Tk 8.6, matplotlib 3.10), window 2704×1456 Tk pixels, text line 49 / 73 / 96 px at 100 / 150 / 200 %: the test program passes **18/18 checks with 1762 window checks and 0 problems**. Version 1.0 found 51 problems in its first real run (cut buttons, tabs too wide at 200 %, a combobox too narrow, a page taller than the window), all fixed in 1.1. Used by Galaxy Rotation Curves, My Sky Photos and The Gamma-Ray Burst Sky.

## Known limits

- Nested notebooks are checked only on the tab they currently show.
- Combobox values should stay short (≤ 34 characters); very long status lines and very wide tables are better avoided (planned for 1.2).

## Version

1.1 (2026-11-25) – Status: stable, used in production by several programs.
