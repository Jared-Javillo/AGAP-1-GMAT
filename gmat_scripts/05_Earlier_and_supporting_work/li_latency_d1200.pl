use strict; use warnings;
my $D = shift;
sub ts { my ($d,$hms)=@_; my ($h,$mi,$s)=split(':',$hms); return ($d-1)*86400+$h*3600+$mi*60+$s; }
sub passes { my ($file,$sv)=@_; open(my $F,'<',"$D/$file") or die "$file"; my $obs=''; my @p;
  while(my $l=<$F>){ $l=~s/\r//g; if($l=~/^Observer: (\S+)/){$obs=$1; next}
    if($l=~/^(\d\d) \w\w\w \d\d\d\d (\S+)\s+(\d\d) \w\w\w \d\d\d\d (\S+)/){ next if (!$sv && $obs eq 'GS_SVALBARD'); push @p,[ts($1,$2), ts($3,$4), $obs]; } }
  close $F; @p = sort {$a->[0] <=> $b->[0]} @p; return \@p; }
sub nextpass { my ($p,$t)=@_; for my $iv (@$p){ return 0 if ($iv->[0] <= $t && $t <= $iv->[1]); return $iv->[0]-$t if $iv->[0] > $t; } return undef; }
sub stats { my @v = sort {$a <=> $b} @_; my $n=@v; return "n=0" unless $n; my $s=0; $s+=$_ for @v; my ($a,$b,$c)=(0,0,0); for (@v){ $a++ if $_<=900; $b++ if $_<=3600; $c++ if $_<=21600; }
  return sprintf("n=%3d mean %5.2f h  median %5.2f h | <=15 min %5.1f%%  <=1 h %5.1f%%  <=6 h %5.1f%%", $n, $s/$n/3600, $v[int($n/2)]/3600, 100*$a/$n, 100*$b/$n, 100*$c/$n); }
sub load { my ($file,$nn,$hub)=@_; open(my $F,'<',"$D/$file") or die; <$F>; my (@t,@fl);
  while(my $l=<$F>){ $l=~s/\r//g; my @f=split(' ',$l); next unless @f>=11; push @t, $f[0]*86400;
    my @row; for my $n (0..$nn-1){ for my $k (0..2){ $row[$n][$k] = $hub ? $f[7+$k] : $f[19+$n*3+$k]; } } push @fl, \@row; }
  close $F; return (\@t,\@fl); }
# Observations: end of each partner access over a WPS point, first 7 days
my @OBS; my @allacc;
for my $k (0..2){ my $o = passes("LIHUB_Observations_EO".($k+1).".txt",1); for my $iv (@$o){ push @allacc, [$iv->[0],$iv->[1]]; push @{$OBS[$k]}, $iv->[1] if $iv->[1] < 7*86400; } }
my %pt; for my $k (0..2){ my $o = passes("LIHUB_Observations_EO".($k+1).".txt",1); $pt{$_->[2]}++ for grep { $_->[1] < 7*86400 } @$o; }
printf "WPS observation opportunities in 7 days: EO_1 %d, EO_2 %d, EO_3 %d (total %d); by point: %s\n", scalar(@{$OBS[0]}), scalar(@{$OBS[1]}), scalar(@{$OBS[2]}), scalar(@{$OBS[0]})+scalar(@{$OBS[1]})+scalar(@{$OBS[2]}), join(', ', map {"$_ $pt{$_}"} sort keys %pt);
my @m = sort {$a->[0] <=> $b->[0]} grep { $_->[0] < 7*86400 } @allacc; my @g; my $pe=$m[0][1]; for my $i (1..$#m){ my $gap=$m[$i][0]-$pe; push @g,$gap if $gap>0; $pe=$m[$i][1] if $m[$i][1]>$pe; }
@g = sort {$a<=>$b} @g; my $sg=0; $sg+=$_ for @g; printf "Group revisit over WPS (any partner, any point): %d gaps, mean %.2f h, median %.2f h, max %.2f h\n", scalar(@g), $sg/@g/3600, $g[int(@g/2)]/3600, $g[-1]/3600;
my @cfg = ( ['LI ring 750 km (6)','LIRING_EO_Access.txt',6,0,[map {"LIRING_Contacts_$_.txt"} qw(A B C D E F)],'own',[0..5]],            ['LI companions 500 km (6)','LICOMP_EO_Access.txt',6,0,[map {"LICOMP_Contacts_$_.txt"} qw(A B C D E F)],'own',[0..5]],            ['LI companions 500 km (3)','LICOMP_EO_Access.txt',6,0,[map {"LICOMP_Contacts_$_.txt"} qw(A B C D E F)],'own',[0..2]] );
my %L;
for my $c (@cfg){ my ($name,$file,$nn,$hub,$cf,$mode,$sub)=@$c; my ($t,$fl)=load($file,$nn,$hub); $L{$name}=[$t,$fl,$nn,$cf,$mode,$sub]; }
for my $sv (0,1){
  print "\n#### Ground segment: ", ($sv ? "PhilSA + Svalbard" : "PhilSA only"), " ####\n";
  my @B; my @Bsame; for my $k (0..2){ my $p = passes("LIHUB_Contacts_EO".($k+1).".txt",$sv); for my $t (@{$OBS[$k]}){ my $w=nextpass($p,$t); next unless defined $w; push @B,$w; } }
  printf "  %-16s raw data on ground   : %s\n", 'Bent pipe', stats(@B);
  for my $c (@cfg){ my $name=$c->[0]; my ($t,$fl,$nn,$cf,$mode,$sub)=@{$L{$name}}; my @P = map { passes($_,$sv) } @$cf; my $N=@$t; my (@E,@T);
    for my $k (0..2){ for my $to (@{$OBS[$k]}){ my $i=int($to/60)-1; $i=0 if $i<0; $i++ while ($i<$N && $t->[$i] < $to); my $j=-1;
        for (my $q=$i; $q<$N; $q++){ my $u=0; for my $n (@$sub){ $u=1 if $fl->[$q][$n][$k]==1 } if($u){$j=$q; last} } next if $j<0; my $t1=$t->[$j];
        my @cand = grep { $fl->[$j][$_][$k]==1 } @$sub;
        my $best; for my $n (@cand){ my $w=nextpass($P[$n],$t1+1200); $w+= 1200 if defined $w; next unless defined $w; $best=$w if (!defined $best || $w<$best); } next unless defined $best;
        push @E, $t1-$to; push @T, $t1-$to+$best; } }
    printf "  %-16s wait for encounter   : %s\n", $name, stats(@E);
    printf "  %-16s product on ground    : %s\n", $name, stats(@T); } }
