512      constant W
512      constant H
256      constant ITER
$1000000 constant F2I                  \ 24-bit fixed-point (1.0 = $1000000)
6 256 *  constant SEC                  \ 6 sectors of 256 divisions

\ Pack 8-bit R, G, B into 32-bit ARGB (0xFFRRGGBB)
: argb ( r g b -- color )
  255 and swap
  255 and 8  lshift or swap
  255 and 16 lshift or
  $FF000000 or ;

0 value _h  0 value _s  0 value _v
0 value _p  0 value _q  0 value _t  0 value _f

: hsv>argb ( h s v -- color )
  to _v  to _s  to _h
  _v 255 _s - 255 */ to _p                      \ p = v * (255 - s) / 255
  _h 255 and to _f                              \ f = h & 255
  255 _s _f 255 */ - _v swap 255 */ to _q       \ q = v * (255 - s*f/255) / 255
  255 _s 255 _f - 255 */ - _v swap 255 */ to _t \ t = v * (255 - s*(255-f)/255) / 255
  _h 8 rshift 6 mod                    \ sector 0..5 from _h!
  dup 0=  if drop _v _t _p argb exit then
  dup 1 = if drop _q _v _p argb exit then
  dup 2 = if drop _p _v _t argb exit then
  dup 3 = if drop _p _q _v argb exit then
  dup 4 = if drop _t _p _v argb exit then
  drop _v _p _q argb ;

create pal ITER 1+ cells allot         \ palette lookup table

: init_pal ( -- )
  ITER 0 do
    i 2458 ITER */ 922 + SEC mod       \ 922 = 0.60*SEC, 2458 = 1.6*SEC
    217 255 hsv>argb                   \ s = 217 (~0.85*256), v = 1.0
    pal i cells + !
  loop
  $FF000000 pal ITER cells + ! ;       \ pal[ITER] = black interior

0 value cx  0 value cy

\ Stack-only escape iteration: zero VALUE reads/writes in hot loop!
: iter ( -- n )
  0 0                                  ( zx zy )
  ITER 0 do
    over dup F2I */                    ( zx zy x2 )
    over dup F2I */                    ( zx zy x2 y2 )
    2dup + $4000000 >                  \ |z|^2 > 4.0?
    if 2drop 2drop i unloop exit
    then
    - cx + >r                          ( zx zy R: next_zx )
    F2I */ 2* cy +                     ( next_zy R: next_zx )
    r> swap                            ( next_zx next_zy )
  loop
  2drop ITER ;

0 value dX  0 value minX                \ Re
0 value dY  0 value minY                \ Im

: one_row ( -- )
  here >r                               \ save HERE as row buffer
  W 0 do
    i dX W */ minX - to cx
    pal iter cells + @ ,                \ calc color fetch from pal and store
  loop
  r> here - allot ;                     \ restore HERE pointer

: mandel ( -- )
  s" logo cs" java
  clock negate
  H 0 do
    i dY H */ minY - to cy
    one_row
    i here W blit
  loop
  clock + . ." msec." cr ;

: zoom ( cx cy span -- )
  dup to dX H W */ to dY
  dY 2/ swap - to minY
  dX 2/ swap - to minX
  mandel ;

: reset
  W H s" logo raw %d %d" java
  init_pal
  -$C00000 $0 $3800000 zoom ; \ [-2.5, +1.0] (3.5 = $38z5, 2.5=$28z5)
                              \ [-1.5, +1.5] (3.0 = $30z5, 1.5=$18z5)
: demo ( -- )
  ." core     " reset
  ." seahorse " -$C00000  $100000  $400000 zoom
  ." firey    " $455c55   -$957447 $6bc6b  zoom
  ." manjusri " -$FD9EF1  -$46A969 $13FC33 zoom
  ." tesla    " -$1038000 -$476000 $6600 zoom
  ." turbula  " -$1033000 -$413000 $8000 zoom ;

\ reset                       \ to init or reset the scene
\ seahorse, manjushri, tesla  \ to challenge or fancy
