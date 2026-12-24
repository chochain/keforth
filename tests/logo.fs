\ keForth Logo - vocabulary
: cs ( -- )     s" logo cs"    java ;    \ clear screen
: ht ( -- )     s" logo ht"    java ;    \ hide turtle
: st ( -- )     s" logo st"    java ;    \ show turtle
: pd ( -- )     s" logo pd"    java ;    \ pen down
: pu ( -- )     s" logo pu"    java ;    \ pen up
: ct ( -- )     s" logo ct"    java ;    \ center turtle
: fd ( d -- )   s" logo fd %d" java ;    \ forward
: bk ( d -- )   s" logo bk %d" java ;    \ backward
: rt ( a -- )   s" logo rt %d" java ;    \ right turn
: lt ( a -- )   s" logo lt %d" java ;    \ left turn
: pc ( c -- )   s" logo pc %d" java ;    \ pen color 0~255
: fg ( rgb -- ) s" logo fg %d" java ;    \ foreground color (RGB)
: bg ( rgb -- ) s" logo bg %d" java ;    \ background color (RGB)
: pw ( n -- )   s" logo pw %d" java ;    \ pen width
: ts ( s -- )   s" logo ts %d" java ;    \ text size
: tt ( a w -- ) s" logo tt '%s'"  java ; \ text
: xy ( x y -- ) s" logo xy %d %d" java ; \ set xy position

: tic s" logo tt 'Forth'" java ;
: one ( i -- ) >r r@ 2* pc r@ 6 * fd 35 rt r> 10 + ts tic ;
: demo ( n -- ) st 0 do i one loop ;
\ 60 demo
