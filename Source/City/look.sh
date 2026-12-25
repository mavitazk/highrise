# look.sh now|109 tag [extra] : the stage pictures of that version from all units, into the temporary folder. Extra: "-Swaps=x.json"
n=$1;t=${2:-v$n};D="$(cd "$(dirname "$0")";pwd)"
DAY="=$t-day,h14.25,wclear,loff,@U02,f52,corner,north,side,room,=$t-day47,f47,corner,north,=$t-day,@U03,f52,u3win,u3room,@L10,f41,l10win,l10win2,l10bed,l10liv,=$t-day52,f52,l10win"
GREY="=$t-grey,wovercast,f41,l10win,@U02,f52,corner,side,@U03,f52,u3win"
DUSK="=$t-dusk,h16.75,u3win,@U02,f52,north,side,corner,@L10,f41,l10win,=$t-dusklamps,@U02,f52,lon,room,north,=$t-dusk"
NIGHT="=$t-night,h20,wclear,loff,north,side,@U03,f52,u3win,@L10,f41,l10win"
case "${4:-all}" in day)L=$DAY;;dark)L="${GREY/=$t-grey,wovercast,f41/@L10,=$t-grey,h14.25,wovercast,f41},$DUSK,$NIGHT";;*)L=$DAY,$GREY,$DUSK,$NIGHT;;esac
bash "$D/run.sh" $n capture.py "-List=$L -Out=${OUT:-v$n} $3"
