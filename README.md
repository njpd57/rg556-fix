# Arreglo de rotación para Anbernic RG556 (GammaOS Next 1.2)

Módulo de Magisk que corrige la rotación automática: sin él, al poner la consola en vertical
la pantalla se pone horizontal y viceversa.

**Archivo para instalar:** `rg556_rotation_fix.zip` (no descomprimir).

## Sirve solo para

| Dato | Valor |
|---|---|
| Consola | Anbernic RG556 |
| ROM | GammaOS Next 1.2, edición Full, compilación del 10-12-2025 (`ro.build.date.utc=1765359686`) |
| Root | Magisk (probado con 27.0) |

El instalador comprueba la versión de la ROM y la librería, y se cancela si no coinciden.
Probado el 27-11-2026 en una consola: arrancó bien y la rotación quedó correcta.

## Instalar desde la consola (sin computador)

1. Copia `rg556_rotation_fix.zip` a la consola, por ejemplo a la carpeta `Download`
   (por USB, tarjeta SD o descargándolo).
2. Abre la app **Magisk**.
3. Entra en **Módulos**.
4. Toca **Instalar desde almacenamiento** y elige el zip.
5. Al terminar, toca **Reiniciar**.

## Instalar desde el Mac por adb

En la consola:

1. Ajustes > Acerca del teléfono: toca 7 veces **Número de compilación**.
2. Ajustes > Sistema > Opciones para desarrolladores: activa **Depuración USB**.
3. Conecta un cable de datos y acepta el aviso de depuración.

En la Terminal del Mac:

```sh
ADB=~/Android/sdk/platform-tools/adb
$ADB devices                      # debe aparecer la consola como "device"
$ADB push ~/rg556-fix/rg556_rotation_fix.zip /data/local/tmp/
$ADB shell "su -c 'magisk --install-module /data/local/tmp/rg556_rotation_fix.zip'"
$ADB reboot
```

Si `su` falla, abre Magisk en la consola y concede root a **Shell**.

## Comprobar que funciona

Activa la rotación automática y gira la consola dentro de una app como Ajustes o Chrome.
En la app Magisk, el módulo **RG556 rotation fix** debe aparecer activado.

## Desinstalar

- **En la consola:** Magisk > Módulos > eliminar el módulo > reiniciar.
- **Por adb:**

  ```sh
  $ADB shell "su -c 'touch /data/adb/modules/rg556_rotation_fix/remove'"
  $ADB reboot
  ```

El sistema original no se modifica: Magisk solo superpone el archivo mientras el módulo está activo.

## Si algo sale mal

**Se queda pegada al apagar o reiniciar.** En esta consola ya ocurría antes de instalar el módulo.
Desconecta el USB y mantén **Power** unos 15 a 30 segundos.

**No pasa del arranque.** Espera unos 3 minutos, fuerza el apagado y enciende otra vez. El módulo
está hecho para desactivarse solo si el arranque anterior no terminó. Si no basta:

- Por adb, si la consola aparece: `$ADB shell "su -c 'magisk --remove-modules'"`
  (**borra todos los módulos** y reinicia).
- Modo seguro de Magisk: mantener **Volumen abajo** durante el arranque.

Estas recuperaciones **no se han probado** en esta consola.

**El módulo aparece desactivado.** Ocurre si cambió la ROM, o si la consola se apagó antes de
terminar de arrancar. Si la ROM sigue siendo la misma, **vuelve a instalar el zip**; activarlo
con el interruptor de Magisk no basta.

## Al actualizar la ROM

No uses este zip en otra versión. Comprueba primero si la versión nueva ya trae la rotación
corregida (desinstala el módulo antes de actualizar). Si el fallo sigue, hay que rehacer el parche.

## Cómo funciona

El panel de la RG556 va montado girado 90°. La ROM lo compensa en `libsensorservice.so` para el
acelerómetro, el giroscopio y el magnetómetro, pero no para el sensor `Device Orientation`, que
es el que Android usa para girar la pantalla. Ese sensor quedaba desfasado:

| Posición | Informaba | Ahora informa |
|---|---|---|
| Horizontal normal | 1 | 0 |
| Un lado arriba | 2 | 1 |
| Horizontal invertida | 3 | 2 |
| Lado contrario arriba | 0 | 3 |

El parche desvía una instrucción (dirección `0x53f40`) hacia 84 bytes de código nuevo
(`0x68ac0`) que hacen esa conversión, y amplía el segmento ejecutable para incluirlos.

## Archivos

| Ruta | Contenido |
|---|---|
| `rg556_rotation_fix.zip` | Módulo listo para instalar |
| `module/` | Contenido del zip |
| `original/libsensorservice.so` | Librería original de la ROM |
| `src/cave.s` | Código nuevo en ensamblador |
| `src/patch.py` | Genera la librería parcheada |

## Reconstruir el zip

Necesita el NDK de Android 28.2.13676358 en `~/Android/sdk/ndk/`.

```sh
cd ~/rg556-fix
python3 -I src/patch.py original/libsensorservice.so module/system/lib64/libsensorservice.so
cd module && rm -f ../rg556_rotation_fix.zip && zip -qr ../rg556_rotation_fix.zip . -x '.*'
```
