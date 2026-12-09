use strict; use warnings;
# Delivery time for a v2 run (any number of AI satellites and EO satellites) and any set of ground stations.
# usage: perl v2_latency.pl <output dir> <tag> <nAI> <nEO> <allowance seconds> <comma list of station names>
#   e.g. perl v2_latency.pl out A_3EO_trail3 3 3 600 GS_QC,GS_ILOILO,GS_DAVAO,GS_SVALBARD,GS_TROLL
# Reads <tag>_EO_Access.txt, <tag>_Contacts_A..., <tag>_Observations_EO1...  (made by the script whose output prefix is <tag>; see docs/NAMES.md)
# Same logic as wps_latency_d600.pl: from each observation, the first minute any AI satellite has a usable link to that EO satellite;
# add the allowance; deliver at the next ground pass of the best linked AI satellite (immediately if already in a pass).
my ($D, $TAG, $NAI, $NEO, $ALLOW, $LIST) = @ARGV;
my %OK = map { $_ => 1 } split(/,/, $LIST);
sub ts { my ($d,$hms)=@_; my ($h,$mi,$s)=split(':',$hms); return ($d-1)*86400+$h*3600+$mi*60+$s; }
sub passes { my ($file)=@_; open(my $F,'<',"$D/$file") or die "$file"; my $obs=''; my @p;
  while(my $l=<$F>){ $l=~s/\r//g; if($l=~/^Observer: (\S+)/){$obs=$1; next}
    if($l=~/^(\d\d) \w\w\w \d\d\d\d (\S+)\s+(\d\d) \w\w\w \d\d\d\d (\S+)/){ next unless $OK{$obs}; push @p,[ts($1,$2), ts($3,$4)]; } }
  close $F; @p = sort {$a->[0] <=> $b->[0]} @p; return \@p; }
sub nextpass { my ($p,$t)=@_; for my $iv (@$p){ return 0 if ($iv->[0] <= $t && $t <= $iv->[1]); return $iv->[0]-$t if $iv->[0] > $t; } return undef; }
sub stats { my @v = sort {$a <=> $b} @_; my $n=@v; return "n=0" unless $n; my $s=0; $s+=$_ for @v; my ($a,$b,$c,$d)=(0,0,0,0);
  for (@v){ $a++ if $_<=1800; $b++ if $_<=3600; $c++ if $_<=10800; $d++ if $_<=21600; }
  return sprintf("n=%3d mean %5.2f h med %5.2f h max %5.2f h | <=30m %5.1f%% <=1h %5.1f%% <=3h %5.1f%% <=6h %5.1f%%", $n, $s/$n/3600, $v[int($n/2)]/3600, $v[-1]/3600, 100*$a/$n, 100*$b/$n, 100*$c/$n, 100*$d/$n); }
my $M = $NAI * $NEO; my $base = 1 + $M;
open(my $F,'<',"$D/${TAG}_EO_Access.txt") or die "${TAG}_EO_Access.txt"; <$F>; my (@t,@fl);
while(my $l=<$F>){ $l=~s/\r//g; my @f=split(' ',$l); next unless @f > $base + $M; push @t, $f[0]*86400;
  my @row; for my $n (0..$NAI-1){ for my $k (0..$NEO-1){ $row[$n][$k] = $f[$base + $n*$NEO + $k]; } } push @fl, \@row; } close $F;
my $N=@t; my @OBS;
for my $k (0..$NEO-1){ open(my $G,'<',"$D/${TAG}_Observations_EO".($k+1).".txt") or die "observations $k";
  while(my $l=<$G>){ $l=~s/\r//g; if($l=~/^(\d\d) \w\w\w \d\d\d\d (\S+)\s+(\d\d) \w\w\w \d\d\d\d (\S+)/){ my $e=ts($3,$4); push @{$OBS[$k]}, $e if $e < 7*86400; } } close $G; }
my @P = map { passes("${TAG}_Contacts_".chr(65+$_).".txt") } (0..$NAI-1); my (@T); my $nobs=0;
for my $k (0..$NEO-1){ for my $to (@{$OBS[$k]}){ $nobs++; my $i=int($to/60)-1; $i=0 if $i<0; $i++ while ($i<$N && $t[$i] < $to); my $j=-1;
    for (my $q=$i; $q<$N; $q++){ my $u=0; for my $n (0..$NAI-1){ $u=1 if $fl[$q][$n][$k]==1 } if($u){$j=$q; last} } next if $j<0;
    my $t1=$t[$j]; my $best;
    for my $n (0..$NAI-1){ next unless $fl[$j][$n][$k]==1; my $w=nextpass($P[$n],$t1+$ALLOW); next unless defined $w; $w+=$ALLOW; $best=$w if (!defined $best || $w<$best); }
    next unless defined $best; push @T, $t1-$to+$best; } }
printf "%-24s %-44s obs %3d  %s\n", $TAG, join(",", map { s/^GS_//r } split(/,/, $LIST)), $nobs, stats(@T);
