200 constant W
200 constant H

create row W cells allot

\ Pack 8-bit R, G, B into 32-bit ARGB (0xAARRGGBB)
: argb ( r g b -- color )
  swap 8  lshift or
  swap 16 lshift or
  $ff000000 or ;

\ Fill one scanline buffer at y and blit it
: fill-row ( y -- )
  W 1- for
    i over xor                   \ R = x ^ y
    over 255 * H /               \ G = vertical gradient
    i    255 * W /               \ B = horizontal gradient
    argb row i cells + !         \ store ARGB (32-bit) into row[x]
    next drop ;

: test-blit ( H -- )
  s" logo cs" java           \ clear screen
  1- for
    i fill-row
    here W 2/ i 2* blit      \ ( addr len y -- )
  next ;

s" logo raw 200 200" java    \ create raw bitmap 
\ H test-blit
