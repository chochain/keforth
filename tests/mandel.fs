512      constant W
512      constant H
256      constant ITER
$1000000 constant F2I               \ 1.0 = $1000000 i.e. 8.24 fixed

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
    x2 y2 + $4000000 >            \ |z| > 4.0 (4 * $1000000)
    if drop i leave then
    zx zy F2I */ 2* cy + to zy    \ zy = 2*zx*zy + cy
    x2 y2 - cx +  to zx           \ zx = x^2 - y^2 + cx
  loop ;                          \ return ITER

0 value dX 0 value minX
0 value dY 0 value minY

: one_row ( -- )                  \ create one row of pixels
  here >r                         \ on parameter memory
  W 0 do
    i dX W */ minX - to cx        \ cx in [-2.5, +1.0]
    iter color ,                  \ calculate and store color
  loop
  r> here - allot ;               \ restore here pointer

: mandel ( -- )
  s" logo cs" java
  clock negate
  H 0 do
    i dY H */ minY - to cy        \ cy in [-1.5, +1.5]
    one_row                       \ scan one row
    i here W blit                 \ ( y addr len -- )
  loop
  clock + . ." msec." cr ;

: reset
  W H s" logo raw %d %d" java
  $3800000 to dX $2800000 to minX  \ [-2.5, +1.0] (3.5 = $38z5, 2.5=$28z5)
  $3000000 to dY $1800000 to minY  \ [-1.5, +1.5] (3.0 = $30z5, 1.5=$18z5)
  mandel ;

: zoom ( cx cy span -- )
  dup to dX H W */ to dY
  dY 2/ swap - to minY
  dX 2/ swap - to minX
  mandel ;

: seahorse
  -$C00000 $100000 $400000 zoom ;

\ reset
\ seahorse
