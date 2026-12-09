use strict; use warnings;
# Per-observation dump for the ring baseline: one CSV line per WPS observation (first 7 days).
# usage: perl obs_dump.pl <output dir> [allowance seconds]
# columns: partner,point,obs_end_s,encounter_start_s,ready_s,delivered_s_philsa_only,delivered_s_with_svalbard
my $D = shift; my $ALLOW = shift; $ALLOW = 600 unless defined $ALLOW;
sub ts { my ($d,$hms)=@_; my ($h,$mi,$s)=split(':',$hms); return ($d-1)*86400+$h*3600+$mi*60+$s; }
sub passes { my ($file,$sv)=@_; open(my $F,'<',"$D/$file") or die "$file"; my $obs=''; my @p;
  while(my $l=<$F>){ $l=~s/\r//g; if($l=~/^Observer: (\S+)/){$obs=$1; next}
    if($l=~/^(\d\d) \w\w\w \d\d\d\d (\S+)\s+(\d\d) \w\w\w \d\d\d\d (\S+)/){ next if (!$sv && $obs eq 'GS_SVALBARD'); push @p,[ts($1,$2), ts($3,$4), $obs]; } }
  close $F; @p = sort {$a->[0] <=> $b->[0]} @p; return \@p; }
sub nextpass { my ($p,$t)=@_; for my $iv (@$p){ return 0 if ($iv->[0] <= $t && $t <= $iv->[1]); return $iv->[0]-$t if $iv->[0] > $t; } return undef; }
sub load { my ($file,$nn)=@_; open(my $F,'<',"$D/$file") or die; <$F>; my (@t,@fl);
  while(my $l=<$F>){ $l=~s/\r//g; my @f=split(' ',$l); next unless @f>=11; push @t, $f[0]*86400;
    my @row; for my $n (0..$nn-1){ for my $k (0..2){ $row[$n][$k] = $f[19+$n*3+$k]; } } push @fl, \@row; }
  close $F; return (\@t,\@fl); }
my ($t,$fl) = load("WPSRING_EO_Access.txt",6); my $N=@$t; my $nn=6;
my @cf = map {"WPSRING_Contacts_$_.txt"} qw(A B C D E F);
my %P; for my $sv (0,1){ $P{$sv} = [ map { passes($_,$sv) } @cf ]; }
print "partner,point,obs_end_s,encounter_start_s,ready_s,delivered_philsa_s,delivered_svalbard_s\n";
for my $k (0..2){ my $o = passes("WPSHUB_Observations_EO".($k+1).".txt",1);
  for my $iv (@$o){ next unless $iv->[1] < 7*86400; my $to=$iv->[1]; my $pt=$iv->[2]; $pt =~ s/^WPS_//;
    my $i=int($to/60)-1; $i=0 if $i<0; $i++ while ($i<$N && $t->[$i] < $to); my $j=-1;
    for (my $q=$i; $q<$N; $q++){ my $u=0; for my $n (0..$nn-1){ $u=1 if $fl->[$q][$n][$k]==1 } if($u){$j=$q; last} } next if $j<0;
    my $t1=$t->[$j]; my @cand = grep { $fl->[$j][$_][$k]==1 } (0..$nn-1); my @del;
    for my $sv (0,1){ my $best; for my $n (@cand){ my $w=nextpass($P{$sv}[$n],$t1+$ALLOW); $w+=$ALLOW if defined $w; next unless defined $w; $best=$w if (!defined $best || $w<$best); }
      push @del, defined $best ? $t1+$best : ''; }
    printf "EO_%d,%s,%.0f,%.0f,%.0f,%s,%s\n", $k+1, $pt, $to, $t1, $t1+$ALLOW, ($del[0] ne '' ? sprintf("%.0f",$del[0]) : ''), ($del[1] ne '' ? sprintf("%.0f",$del[1]) : ''); } }
