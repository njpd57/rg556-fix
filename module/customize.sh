# Solo instala sobre la version exacta para la que se hizo el parche
ORIG=bb89fe6a8cfc465c6384b1f2c89a81f894f3379e9ae7bb172d81c60a84e1923e
NOW=$(sha256sum /system/lib64/libsensorservice.so | cut -d' ' -f1)
[ "$NOW" = "$ORIG" ] || abort "! libsensorservice.so distinta a la esperada: no se instala"
[ "$(getprop ro.build.date.utc)" = "1765359686" ] || abort "! Version de ROM distinta: no se instala"
set_perm $MODPATH/system/lib64/libsensorservice.so 0 0 0644 u:object_r:system_lib_file:s0
