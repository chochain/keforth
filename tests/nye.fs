\ keForth New Year's Eve Fireworks (using FOR...NEXT)
: greet s" logo tt 'Happy New Year!'" java ;

\ Draw a single segmented firework ray ( color len -- )
: ray ( c len -- )
  5 /                   \ ( c seg_len )
  4 for                 \ counts 4, 3, 2, 1, 0 (5 segments)
    over 4 i - 2* + pc  \ shift hue outward
    dup fd pu           \ draw outward segment
    3 fd pd             \ tiny gap for sparkling trail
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
    pu 15 + bk              \ exact return: ray_len + (5 segments * 3px gap)
    dup rt                  \ turn by angle_step
  next
  drop 2drop ;

\ Launch trail from bottom up to burst center ( x y -- )
: launch ( x y -- )
  over 5 / -320 pu xy
  15 pc    pd xy ;

\ Full New Year's Eve finale
: nye ( -- )
  cs
  -180 20   launch 18 100 15 burst
  200 -20   launch 18 120 25 burst
  -300 -80  launch 12 120 5  burst
  -20  -50  launch 16 120 90 burst
   300 -120 launch 14 120 70 burst
  -240 260  launch 24 140 10 burst
  260  200  launch 24 150 20 burst
  0    160  launch 36 200 5  burst
  pu 0 -360 xy
  96 ts 10 pc greet ;

words
nye
