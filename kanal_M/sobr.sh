# sobr.sh M10: story.js = первый проход + вторые планы (v2.js); старые ролики (svoi.txt) — v2 в своём блоке, где видны все вещи движка
cd /home/user/library_M/$1/m && grep -v '^module.exports' story_v1.js > story.js
if [ -f svoi.txt ]; then K=$(MD=$PWD node -e "console.log(Object.keys(require('/home/user/library_M/dvizhok/shapka.js')).join(','))"); { echo "{const {$K}=Z;"; cat v2.js; echo "}"; } >> story.js; else cat v2.js >> story.js; fi
echo 'module.exports={X,END:M.END,corner:typeof corner=="undefined"?null:corner};' >> story.js
