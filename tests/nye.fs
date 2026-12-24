\ keForth New Year's Eve Fireworks (using FOR...NEXT)
: st s" logo st" java ;
: pu s" logo pu" java ;
: pd s" logo pd" java ;
: fd s" logo fd %d" java ;
: bk s" logo bk %d" java ;
: rt s" logo rt %d" java ;
: pc s" logo pc %d" java ;
: ts s" logo ts %d" java ;
: tt s" logo tt 'Happy New Year!'" java ;
: xy s" logo setxy %d %d" java ;

\ Draw a single segmented firework ray ( color len -- )
: ray ( c len -- )
  5 /                   \ ( c seg_len )
  4 for                 \ counts 4, 3, 2, 1, 0 (5 segments)
    over 4 i - + pc     \ shift hue outward
    dup fd              \ draw outward segment
    pu 3 fd pd          \ tiny gap for sparkling trail
  next
  2drop ;

\ Explode a starburst at current position ( rays len color -- )
: burst ( rays len c -- )
  rot 360 over /        \ ( len c rays angle_step )
  swap 1-               \ ( len c angle_step rays-1 )
  for                   \ R: i (rays-1 .. 0) | S: ( len c angle_step )
    pd
    2 pick i 2 mod 10 * +   \ ( len c angle_step ray_len )
    2 pick over ray         \ ray consumes ( c ray_len ), leaves ( len c angle_step ray_len )
    pu
    15 + bk                 \ exact return: ray_len + (5 segments * 3px gap)
    dup rt                  \ turn by angle_step
  next
  drop 2drop ;

\ Launch trail from bottom up to burst center ( x y -- )
: launch ( x y -- )
  pu over -200 xy       \ start at bottom edge under target (x, -200)
  15 pc pd xy ;         \ draw thin launch streak up to (x, y)

\ Full New Year's Eve finale
: nye
  st
  0 80 launch    36 110 10 burst   \ 1. Center gold/orange grand burst
  -120 130 launch 24 75 90 burst   \ 2. Upper-left cyan/blue burst
  130 110 launch  24 80 150 burst  \ 3. Upper-right magenta/pink burst
  -90 10 launch   18 55 50 burst   \ 4. Lower-left green sparkle burst
  100 -10 launch  18 60 25 burst   \ 5. Lower-right bright yellow burst
  pu -110 -170 xy
  28 ts 15 pc tt ;

nye
