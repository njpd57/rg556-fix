# Marca el arranque como correcto
MODDIR=${0%/*}
until [ "$(getprop sys.boot_completed)" = 1 ]; do sleep 2; done
rm -f "$MODDIR/booting"
