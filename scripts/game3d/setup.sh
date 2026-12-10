#!/bin/bash
# Установка формата «3D-игра» в новом контейнере (~5–10 мин, ~1 ГБ): Blender 4.2.5 LTS в /opt/blender, MPFB2
# (MakeHuman для Blender, расширение), ассеты CC0/CC-BY с files.makehumancommunity.org, системные библиотеки.
# Повторный запуск ничего не скачивает заново.  bash scripts/game3d/setup.sh
set -e
D=/opt/dl
U=/root/.config/blender/4.2/extensions/.user/user_default/mpfb/data
mkdir -p $D && cd $D
apt-get install -y -q libegl1 libgl1 libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6 libgl1-mesa-dri >/dev/null 2>&1 \
  || (apt-get update -q >/dev/null 2>&1 && apt-get install -y -q libegl1 libgl1 libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6 libgl1-mesa-dri >/dev/null)
get() { [ -s "$2" ] || curl -sfL -o "$2" "$1"; }
A=https://files.makehumancommunity.org/asset_packs
get https://download.blender.org/release/Blender4.2/blender-4.2.5-linux-x64.tar.xz blender.tar.xz &
get $A/makehuman_system_assets/makehuman_system_assets_cc0.zip mh_sys.zip &
get $A/shirts01/shirts01_cc0.zip shirts01_cc0.zip &
get $A/shirts02/shirts02_ccby.zip shirts02_ccby.zip &
get $A/hair01/hair01_cc0.zip hair01_cc0.zip &
get $A/poses01/poses01_cc0.zip poses01_cc0.zip &
get $A/poses02/poses02_cc0.zip poses02_cc0.zip &
get https://files.makehumancommunity.org/functional/faceunits01.zip faceunits01.zip &
wait
[ -x /opt/blender/blender ] || (tar xJf blender.tar.xz -C /opt && ln -sfn /opt/blender-4.2.5-linux-x64 /opt/blender)
if [ ! -d /root/.config/blender/4.2/extensions/user_default/mpfb ]; then
  # zip с codeload прокси облака отдаёт 403 (JSON вместо архива) — берём git clone, он проходит
  [ -d mpfb2/src/mpfb ] || (rm -rf mpfb2 && GIT_LFS_SKIP_SMUDGE=1 git clone -q --depth 1 https://github.com/makehumancommunity/mpfb2 mpfb2)
  (cd mpfb2/src && rm -f $D/mpfb_ext.zip && zip -qr $D/mpfb_ext.zip mpfb)
  /opt/blender/blender -c extension install-file -r user_default -e $D/mpfb_ext.zip
fi
mkdir -p $U
for z in mh_sys.zip shirts01_cc0.zip shirts02_ccby.zip hair01_cc0.zip poses01_cc0.zip poses02_cc0.zip faceunits01.zip; do
  unzip -qo $z -d $U
done
python3 -c "import soundfile, PIL, numpy" 2>/dev/null || pip install -q soundfile pillow numpy
echo "game3d готов: $(/opt/blender/blender -v | head -1)"
