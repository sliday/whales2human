# Input sorted by REC, then numeric onset. First tag sorts first.
function absval(x) {return x<0 ? -x : x}
{
    day=substr($1,1,5)
    if (!(day in tag)) tag[day]=substr($1,1,6)
    if (substr($1,1,6)!=tag[day]) next
    if ($1==rec && $33-t<=5 && $33-t>=x+y+.1 && n>=3 && $2>=4 &&
        role>0 && $32>0 && role!=$32) {
        p=$5+(y-x)/2
        gain[day]+=absval($6-$5)-absval($6-(p<0?0:p))
        count[day]++
        total++
    }
    rec=$1; t=$33+0; role=$32; n=$2; x=$4; y=$5
}
END {
    for (d in count) {sum+=gain[d]/count[d]; days++}
    print total,1000*sum/days
}
