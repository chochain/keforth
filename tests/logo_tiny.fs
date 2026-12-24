\ keForth Logo demo - samll
: st ( -- )   s" logo st" java ;
: fd ( d -- ) s" logo fd %d" java ;
: rt ( a -- ) s" logo rt %d" java ;
: pc ( c -- ) s" logo pc %d" java ;
: ts ( s -- ) s" logo ts %d" java ;
: tt ( f -- ) s" logo tt 'Forth'" java ;
: one ( i -- ) dup 2* pc 5 * fd 35 rt tt ;
: demo ( n -- ) 0 do i one loop ;
\ 60 demo
