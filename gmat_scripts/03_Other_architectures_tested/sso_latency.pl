use strict; use warnings;
# Latency scoring for the ring baseline and the SSO trailing-companion case.
# Same logic as wps_latency_d600.pl; the transfer and processing allowance is now an argument (seconds)
# and the statistics add the 30 min and 3 h shares and the maximum.
# usage: perl sso_latency.pl <output dir> [allowance seconds, default 600]
my $D = shift; my $ALLOW = shift; $ALLOW = 600 unless defined $ALLOW;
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
sub load { my ($file,$nn)=@_; open(my $F,'<',"$D/$file") or die; <$F>; my (@t,@fl);
  while(my $l=<$F>){ $l=~s/\r//g; my @f=split(' ',$l); next unless @f>=11; push @t, $f[0]*86400;
    my @row; for my $n (0..$nn-1){ for my $k (0..2){ $row[$n][$k] = $f[19+$n*3+$k]; } } push @fl, \@row; }
  close $F; return (\@t,\@fl); }
# Observations: end of each partner access over a WPS point, first 7 days (same partner orbits in every case)
my @OBS; my @allobs;
for my $k (0..2){ my $o = passes("WPSHUB_Observations_EO".($k+1).".txt",1); for my $iv (@$o){ push @{$OBS[$k]}, $iv->[1] if $iv->[1] < 7*86400; } }
printf "Observations in 7 days: EO_1 %d, EO_2 %d, EO_3 %d (total %d); allowance %d s\n", scalar(@{$OBS[0]}), scalar(@{$OBS[1]}), scalar(@{$OBS[2]}), scalar(@{$OBS[0]})+scalar(@{$OBS[1]})+scalar(@{$OBS[2]}), $ALLOW;
my @cfg = ( ['Ring (baseline)','WPSRING_EO_Access.txt',6,[map {"WPSRING_Contacts_$_.txt"} qw(A B C D E F)]],
            ['SSO trailing x3','SSOCOMP_EO_Access.txt',3,[map {"SSOCOMP_Contacts_$_.txt"} qw(A B C)]],
            ['SSO trail+lead x6','SSOCOMP_EO_Access.txt',6,[map {"SSOCOMP_Contacts_$_.txt"} qw(A B C D E F)]] );
my %L;
for my $c (@cfg){ my ($name,$file,$nn,$cf)=@$c; my ($t,$fl)=load($file,$nn); $L{$name}=[$t,$fl,$nn,$cf]; }
for my $sv (0,1){
  print "\n#### Ground segment: ", ($sv ? "PhilSA + Svalbard" : "PhilSA only"), " ####\n";
  for my $c (@cfg){ my $name=$c->[0]; my ($t,$fl,$nn,$cf)=@{$L{$name}}; my @P = map { passes($_,$sv) } @$cf; my $N=@$t; my (@E,@T,$nolink,$phil_at_obs,$nobs);
    $nolink=0; $nobs=0;
    for my $k (0..2){ for my $to (@{$OBS[$k]}){ $nobs++; my $i=int($to/60)-1; $i=0 if $i<0; $i++ while ($i<$N && $t->[$i] < $to); my $j=-1;
        for (my $q=$i; $q<$N; $q++){ my $u=0; for my $n (0..$nn-1){ $u=1 if $fl->[$q][$n][$k]==1 } if($u){$j=$q; last} } if($j<0){$nolink++; next}
        my $t1=$t->[$j];
        my @cand = grep { $fl->[$j][$_][$k]==1 } (0..$nn-1);
        my $best; for my $n (@cand){ my $w=nextpass($P[$n],$t1+$ALLOW); $w+= $ALLOW if defined $w; next unless defined $w; $best=$w if (!defined $best || $w<$best); } next unless defined $best;
        push @E, $t1-$to; push @T, $t1-$to+$best; } }
    printf "  %-18s wait for encounter : %s%s\n", $name, stats(@E), ($nolink ? "  [no link: $nolink]" : "");
    printf "  %-18s product on ground  : %s\n", $name, stats(@T); } }
