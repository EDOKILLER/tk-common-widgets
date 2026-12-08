#!/usr/bin/env bash
# controlla_versioni_finestra.sh – dice quali programmi hanno una copia vecchia di finestra_comune.py
# © 2026 Edoardo Battistel
# Uso: controlla_versioni_finestra.sh [cartella]   (predefinita ~/Claude/Astropy)
set -u
BASE="${1:-$HOME/Claude/Astropy}"
LIB="$BASE/libreria_finestre"

leggi() { grep -m1 -E '^VERSIONE_FINESTRA *= *"' "$1" 2>/dev/null | sed -E 's/.*"([^"]+)".*/\1/'; }

ULTIMA_CARTELLA=$(ls -d "$LIB"/versione_* 2>/dev/null | sort -V | tail -1)
if [ -z "$ULTIMA_CARTELLA" ] || [ ! -f "$ULTIMA_CARTELLA/finestra_comune.py" ]; then
    echo "Non trovo la libreria in $LIB/versione_*/finestra_comune.py"
    exit 1
fi
ULTIMA=$(leggi "$ULTIMA_CARTELLA/finestra_comune.py")
echo "Ultima versione della libreria: $ULTIMA  ($ULTIMA_CARTELLA)"
echo

trovati=0; vecchi=0
while IFS= read -r f; do
    trovati=$((trovati + 1))
    v=$(leggi "$f"); v=${v:-?}
    if [ "$v" = "$ULTIMA" ]; then
        stato="aggiornata"
    else
        piu_nuova=$(printf '%s\n%s\n' "$v" "$ULTIMA" | sort -V | tail -1)
        if [ "$piu_nuova" = "$ULTIMA" ]; then stato="VECCHIA"; vecchi=$((vecchi + 1)); else stato="più nuova (?)"; fi
    fi
    printf '%-6s %-14s %s\n' "$v" "$stato" "${f#"$BASE"/}"
done < <(find "$BASE" -name finestra_comune.py -not -path "*/build/*" -not -path "*/dist/*" \
              -not -path "$LIB/*" -not -path "*/__pycache__/*" 2>/dev/null | sort)

echo
if [ "$trovati" -eq 0 ]; then
    echo "Nessun programma usa ancora la libreria."
else
    echo "$trovati copie, $vecchi vecchie. Le vecchie si aggiornano solo quando si fa comunque una versione nuova del programma."
fi
