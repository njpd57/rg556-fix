// Alcanzado desde 0x53f40 para todo sensor que no es acelerometro, giroscopio
// ni magnetometro. x8 = buffer de eventos, x20 = offset, x19 = SensorService.
cave:
    add     x10, x8, x20
    ldr     w9, [x10, #8]          // tipo de sensor
    cmp     w9, #27                // DEVICE_ORIENTATION
    b.ne    out
    ldr     w11, [x19, #0x280]     // modo del acelerometro
    cmp     w11, #1                // 1 = ORIENTATION_90
    b.ne    out
    ldr     s0, [x10, #0x18]       // valor 0..3
    fcmp    s0, #0.0
    b.lt    out                    // negativo o NaN: no tocar
    b.eq    wrap
    fmov    s1, #3.0
    fcmp    s0, s1
    b.gt    out                    // fuera de rango: no tocar
    fmov    s1, #1.0
    fsub    s0, s0, s1             // 1,2,3 -> 0,1,2
    str     s0, [x10, #0x18]
    b       out
wrap:
    fmov    s0, #3.0               // 0 -> 3
    str     s0, [x10, #0x18]
    b       out
