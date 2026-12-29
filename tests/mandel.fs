512  constant W
512  constant H
200  constant ITER
4096 constant F2I                   \ 1/256 * 1/256

\ Pack 8-bit R, G, B into 32-bit ARGB (0xAARRGGBB)
: color ( iter -- argb )
  dup ITER =
  if drop 0                         \ black for inside set
  else
     dup  11 * 255 and 16 lshift    \ R
     over 19 * 255 and 8  lshift or \ G
     swap 32 * 255 and or           \ B
  then                     
  $FF000000 or ;                    \ alpha = 255

0 value cx 0 value cy
0 value zx 0 value zy
0 value x2 0 value y2

\ Escape iteration count for (cx, cy); returns 0 if inside set
: iter ( -- n )
  0 dup to zx to zy
  ITER dup 0
  do                              \ ITER on stack (default return)
    zx dup F2I */ to x2           \ x2 = zx^2
    zy dup F2I */ to y2           \ y2 = zy^2
    x2 y2 + 16384 >               \ |z| > 4.0 (4 * 4096 = 16384)
    if drop i leave then
    zx zy F2I */ 2* cy + to zy    \ zy = 2*zx*zy + cy
    x2 y2 - cx +  to zx           \ zx = x^2 - y^2 + cx
  loop ;                          \ return ITER

create row W cells allot

14336 value dX 10240 value minX   \ [-2.5, +1.0]
12288 value dY  6144 value minY   \ [-1.5, +1.5]

: one_row ( -- )                  \ create one row of pixels
  W 0 do
    i dX W */ minX - to cx        \ cx in [-2.5, +1.0]
    iter color
    row i cells + !
  loop ;

: mandel ( -- )
  W H s" logo raw %d %d" java
  H 0 do
    i dY H */ minY - to cy        \ cy in [-1.5, +1.5]
    one_row
    i row W blit                  \ ( y addr len -- )
  loop ;

\ mandel
