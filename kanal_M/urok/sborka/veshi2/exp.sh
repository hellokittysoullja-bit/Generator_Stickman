# пересобрать строку экспорта для пробы
f=/home/user/library_M/dvizhok/veshi2.js
sed -i '/^module.exports=/,$d' $f
echo "module.exports={naGol,vLapu,mord,$(sed -n '/М14: бассейн/,$p' $f | grep -oE '^const [a-zA-Z0-9]+=\(c,x,y,k,T' | sed 's/const //;s/=.*//' | paste -sd,)};" >> $f
