480  constant W
480  constant H
200  constant ITER
4096 constant F2I                   \ float to integer (1/256 * 1/256)

: color ( iter -- argb )
  dup ITER =
  if drop 0                         \ black for inside set
  else
     dup  8  * $FF and 16 lshift    \ R
     over 16 * $FF and 8  lshift or \ G
     swap 32 * $FF and or           \ B
  then                     
  $FF000000 or ;                    \ alpha = 255

0 value zx 0 value zy
0 value x2 0 value y2
0 value cx 0 value cy

: iter ( -- n )
  ITER dup for                      \ i = ITER..0
    zx dup F2I */ to x2             \ x^2 (scaled down 1/256*1/256)
    zy dup F2I */ to y2             \ y^2
    x2 y2 + 16384 >                 \ (x2^+y^2) > 4.0 (* F2I)
    if drop i leave then            \ break, return i
    zx zy F2I */ 2* cy + to zy      \ zy = 2.0 * zx * zy + cy
    x2 y2 - cx +  to zx             \ zx = x^2 - y^2 + cx
  next ;                            \ return ITER (black)

: one_row ( w -- )                  \ create one row of pixels
    here >r                         \ save HERE, used as row buffer
    1- for                          \ x = w-1 .. 0
      i 12288 * over / 8192 - to cx \ cx = xmin + x * dx
      iter color ,                  \ store ARGB pixel into row buffer
    next
    r> here - allot ;               \ restore HERE
    
\ blit ( addr len y -- )
: mandel ( w h -- )
  2dup s" logo init %d %d" java
  1- for                            \ y = h-1 .. 0
    i 10240 * over / 5120 - to cy   \ cy = ymin + y * dy
    dup one_row                     \ pass w to one_row
    dup here swap i blit            \ blit ( addr len y -- )
  next drop ;                       \ drop off w





