use strict; use warnings;
# Ring-baseline latency for a variant run.
# usage: perl var_latency.pl <output dir> <ring prefix> <partner-observation prefix> [allowance seconds] [satellite letters] [satellite letters, default ABCDEF]
#   e.g. perl var_latency.pl out R600_ WPSHUB_ 600          (ring at 600 km, baseline partners)
#        perl var_latency.pl out L1030RING_ L1030HUB_ 600   (LTAN variant: its own partner observations)
# Same logic as wps_latency_d600.pl / sso_latency.pl (first usable-link satellite with the best pass wait).
my $D = shift; my $RP = shift; my $HP = shift; my $ALLOW = shift; $ALLOW = 600 unless defined $ALLOW;
my $NODES = shift; $NODES = "ABCDEF" unless defined $NODES;   # which AGAP-1 satellites count: letters A-F, e.g. ACE = three satellites 120 deg apart
my @IDX = map { ord($_) - 65 } split(//, $NODES);
sub ts { my ($d,$hms)=@_; my ($h,$mi,$s)=split(':',$hms); return ($d-1)*86400+$h*3600+$mi*60+$s; }
sub passes { my ($file,$sv)=@_; open(my $F,'<',"$D/$file") or die "$file"; my $obs=''; my @p;
  while(my $l=<$F>){ $l=~s/\r//g; if($l=~/^Observer: (\S+)/){$obs=$1; next}
    if($l=~/^(\d\d) \w\w\w \d\d\d\d (\S+)\s+(\d\d) \w\w\w \d\d\d\d (\S+)/){ next if (!$sv && $obs eq 'GS_SVALBARD'); push @p,[ts($1,$2), ts($3,$4), $obs]; } }
  close $F; @p = sort {$a->[0] <=> $b->[0]} @p; return \@p; }
sub nextpass { my ($p,$t)=@_; for my $iv (@$p){ return 0 if ($iv->[0] <= $t && $t <= $iv->[1]); return $iv->[0]-$t if $iv->[0] > $t; } return undef; }
sub stats { my @v = sort {$a <=> $b} @_; my $n=@v; return "n=0" unless $n; my $s=0; $s+=$_ for @v; my ($a,$b,$c,$d,$e)=(0,0,0,0,0);
  for (@v){ $a++ if $_<=900; $b++ if $_<=1800; $c++ if $_<=3600; $d++ if $_<=10800; $e++ if $_<=21600; }
  return sprintf("n=%3d mean %5.2f h med %5.2f h max %5.2f h | <=15m %5.1f%% <=30m %5.1f%% <=1h %5.1f%% <=3h %5.1f%% <=6h %5.1f%%",
    $n, $s/$n/3600, $v[int($n/2)]/3600, $v[-1]/3600, 100*$a/$n, 100*$b/$n, 100*$c/$n, 100*$d/$n, 100*$e/$n); }
open(my $F,'<',"$D/${RP}EO_Access.txt") or die "${RP}EO_Access.txt"; <$F>; my (@t,@fl);
while(my $l=<$F>){ $l=~s/\r//g; my @f=split(' ',$l); next unless @f>=11; push @t, $f[0]*86400;
  my @row; for my $n (0..5){ for my $k (0..2){ $row[$n][$k] = $f[19+$n*3+$k]; } } push @fl, \@row; } close $F;
my $N=@t; my @OBS; for my $k (0..2){ my $o = passes("${HP}Observations_EO".($k+1).".txt",1); for my $iv (@$o){ push @{$OBS[$k]}, $iv->[1] if $iv->[1] < 7*86400; } }
my $tot = scalar(@{$OBS[0]})+scalar(@{$OBS[1]})+scalar(@{$OBS[2]});
print "$RP nodes $NODES (partner observations from $HP): $tot observations in 7 days, allowance $ALLOW s\n";
for my $sv (0,1){ my @P = map { passes("${RP}Contacts_$_.txt",$sv) } qw(A B C D E F); my (@E,@T,$nolink); $nolink=0;
  for my $k (0..2){ for my $to (@{$OBS[$k]}){ my $i=int($to/60)-1; $i=0 if $i<0; $i++ while ($i<$N && $t[$i] < $to); my $j=-1;
      for (my $q=$i; $q<$N; $q++){ my $u=0; for my $n (@IDX){ $u=1 if $fl[$q][$n][$k]==1 } if($u){$j=$q; last} } if($j<0){$nolink++; next}
      my $t1=$t[$j]; my @cand = grep { $fl[$j][$_][$k]==1 } @IDX; my $best;
      for my $n (@cand){ my $w=nextpass($P[$n],$t1+$ALLOW); $w+=$ALLOW if defined $w; next unless defined $w; $best=$w if (!defined $best || $w<$best); } next unless defined $best;
      push @E, $t1-$to; push @T, $t1-$to+$best; } }
  printf "  %-17s wait for encounter : %s%s\n", ($sv ? "+Svalbard" : "PhilSA only"), stats(@E), ($nolink ? "  [no link: $nolink]" : "");
  printf "  %-17s product on ground  : %s\n", ($sv ? "+Svalbard" : "PhilSA only"), stats(@T); }
