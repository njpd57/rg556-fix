# Se ejecuta antes de que Magisk monte los archivos del modulo
MODDIR=${0%/*}
off() { touch "$MODDIR/disable" "$MODDIR/skip_mount"; }
# Si cambio la ROM, no superponer una libreria antigua
[ "$(getprop ro.build.date.utc)" = "1765359686" ] || { off; exit 0; }
# Si el arranque anterior no termino, desactivar el modulo
[ -e "$MODDIR/booting" ] && { off; exit 0; }
touch "$MODDIR/booting"
