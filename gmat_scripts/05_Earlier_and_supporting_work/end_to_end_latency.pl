use strict; use warnings;
my $D = shift;
sub ts { my ($d,$hms)=@_; my ($h,$mi,$s)=split(':',$hms); return ($d-1)*86400+$h*3600+$mi*60+$s; }
sub passes { my ($file,$sv)=@_; open(my $F,'<',"$D/$file") or die "$file"; my $obs=''; my @p;
  while(my $l=<$F>){ $l=~s/\r//g; if($l=~/^Observer: (\S+)/){$obs=$1; next}
    if($l=~/^(\d\d) \w\w\w \d\d\d\d (\S+)\s+(\d\d) \w\w\w \d\d\d\d (\S+)/){ next if (!$sv && $obs eq 'GS_SVALBARD'); push @p,[ts($1,$2), ts($3,$4)]; } }
  close $F; @p = sort {$a->[0] <=> $b->[0]} @p; return \@p; }
sub nextpass { my ($p,$t)=@_; for my $iv (@$p){ return 0 if ($iv->[0] <= $t && $t <= $iv->[1]); return $iv->[0]-$t if $iv->[0] > $t; } return undef; }
sub stats { my @v = sort {$a <=> $b} @_; my $n=@v; my $s=0; $s+=$_ for @v; my ($a,$b,$c)=(0,0,0); for (@v){ $a++ if $_<=900; $b++ if $_<=3600; $c++ if $_<=21600; } return sprintf("mean %5.2f h | within 15 min %4.1f%%  1 h %5.1f%%  6 h %5.1f%%", $s/$n/3600, 100*$a/$n, 100*$b/$n, 100*$c/$n); }
sub load { my ($file,$nn,$hub)=@_; open(my $F,'<',"$D/$file") or die; <$F>; my (@t,@fl);
  while(my $l=<$F>){ $l=~s/\r//g; my @f=split(' ',$l); next unless @f>=11; push @t, $f[0]*86400;
    my @row; for my $n (0..$nn-1){ for my $k (0..2){ $row[$n][$k] = $hub ? $f[7+$k] : $f[19+$n*3+$k]; } } push @fl, \@row; }
  close $F; return (\@t,\@fl); }
my @cfg = ( ['Hub, 1 sat','HUB_ISL_Access.txt',1,1,['HUB_Contacts_Hub.txt'],'own'],
            ['String, 6 sats 11 deg','STR_EO_Access.txt',6,0,[map {"STR_Contacts_$_.txt"} qw(A B C D E F)],'any'],
            ['Ring, 6 sats 60 deg','RING_EO_Access.txt',6,0,[map {"RING_Contacts_$_.txt"} qw(A B C D E F)],'own'] );
for my $sv (0,1){
  print "\n######## Ground segment: ", ($sv ? "PhilSA + Svalbard" : "PhilSA only"), " ########\n";
  for my $k (0..2){ my $p = passes("HUB_Contacts_EO".($k+1).".txt",$sv); my @L;
    for (my $t=0; $t<7*86400; $t+=60){ my $w=nextpass($p,$t); push @L,$w if defined $w; }
    printf "  Bent pipe, EO_%d own downlink        : %s\n", $k+1, stats(@L); }
  for my $c (@cfg){ my ($name,$file,$nn,$hub,$cf,$mode)=@$c; my ($t,$fl)=load($file,$nn,$hub); my @P = map { passes($_,$sv) } @$cf; my $N=@$t;
    for my $k (0..2){ my @nx; my $nxt=-1; for (my $i=$N-1;$i>=0;$i--){ my $u=0; for my $n (0..$nn-1){ $u=1 if $fl->[$i][$n][$k]==1 } $nxt=$i if $u; $nx[$i]=$nxt; }
      my (@L,@E);
      for (my $i=0; $i<$N && $t->[$i] < 7*86400; $i++){ my $j=$nx[$i]; next if $j<0; my $t1=$t->[$j];
        my @cand = $mode eq 'any' ? (0..$nn-1) : grep { $fl->[$j][$_][$k]==1 } (0..$nn-1);
        my $best; for my $n (@cand){ my $w=nextpass($P[$n],$t1); next unless defined $w; $best=$w if (!defined $best || $w<$best); }
        next unless defined $best; push @E, $t1-$t->[$i]; push @L, $t1-$t->[$i]+$best; }
      printf "  %-22s EO_%d  encounter wait: %s\n", $name, $k+1, stats(@E);
      printf "  %-22s EO_%d  end to end    : %s\n", $name, $k+1, stats(@L); } } }
