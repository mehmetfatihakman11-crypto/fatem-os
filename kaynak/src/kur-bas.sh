#!/bin/bash
# FATEM-GUNCELLEME surum=@V@
@NOTLAR@
# Kullanım (CMD içinde):  bash FATEM-Guncelleme-@V@.run
# Diske kurulu değilse durur; yine de denemek için sonuna --gecici ekle.
set -eE
S=@V@; OZET=@H@; F=$(readlink -f "$0")
if [ "$(id -u)" != 0 ]; then sudo -n true 2>/dev/null && exec sudo -n bash "$F" "$@"; echo "Güncelleme için parolan gerekiyor."; exec sudo bash "$F" "$@"; fi
s(){ echo "YUZDE $1 $2"; }; h(){ echo "HATA $1"; exit 1; }
trap 'echo "HATA Güncelleme durdu (satır $LINENO). Eski dosyalar /var/lib/fatem/yedek içinde."' ERR
[ -x /usr/bin/fatem-shell ] || h "Bu bilgisayar FATEM OS değil."
grep -q boot=live /proc/cmdline && [ "$1" != --gecici ] && h "FATEM OS diske kurulu değil. Önce masaüstündeki \"FATEM OS'u Diske Kur\" simgesini çalıştır, sonra güncellemeyi kur."
E=$(cat /usr/lib/fatem/surum 2>/dev/null || echo 1.0)
[ "$E" = "$S" ] && h "FATEM OS $S zaten kurulu."
[ "$(printf '%s\n' "$E" "$S" | sort -V | tail -1)" = "$S" ] || h "Daha yeni bir sürüm kurulu ($E)."
s 5 "Dosya denetleniyor"
T=$(mktemp -d /tmp/fatem-XXXXXX); N=$(grep -an -m1 '^__VERI__$' "$F" | cut -d: -f1); tail -n +$((N + 1)) "$F" > "$T/veri.tgz"
[ "$(sha256sum "$T/veri.tgz" | cut -d' ' -f1)" = "$OZET" ] || h "Dosya eksik veya bozuk inmiş. Yeniden indir."
[ "$(df --output=avail -k / | tail -1)" -gt 200000 ] || h "Diskte yer yok (en az 200 MB gerekir)."
s 20 "Yedek alınıyor"
tar -tzf "$T/veri.tgz" > "$T/liste"; : > "$T/eski"
if [ "$E" = 1.1 ] && [ -f /var/lib/fatem/yedek/1.0/dosyalar.tar ]; then     # 1.1 hatalıydı: geri dönüş 1.0'a kalsın
  Y=/var/lib/fatem/yedek/1.0; E=1.0
else Y=/var/lib/fatem/yedek/$E; mkdir -p "$Y"; : > "$Y/yeni.txt"; : | tar -cf "$Y/dosyalar.tar" -T -; fi
tar -tf "$Y/dosyalar.tar" > "$T/var"; cat "$Y/yeni.txt" >> "$T/var"
while read -r f; do grep -qxF "$f" "$T/var" && continue; if [ -e "/$f" ]; then echo "$f" >> "$T/eski"; else echo "$f" >> "$Y/yeni.txt"; fi; done < "$T/liste"
[ -s "$T/eski" ] && tar -C / -rf "$Y/dosyalar.tar" -T "$T/eski"
echo "$E" > /var/lib/fatem/yedek/son
s 45 "Dosyalar kuruluyor"; mkdir -p "$T/d"; tar --warning=no-timestamp -C "$T/d" -xzf "$T/veri.tgz" ./etc/sudoers.d/fatem 2>/dev/null || tar --warning=no-timestamp -C "$T/d" -xzf "$T/veri.tgz" etc/sudoers.d/fatem; visudo -cqf "$T/d/etc/sudoers.d/fatem" || h "Paket hatalı."
tar -C / --warning=no-timestamp --no-same-owner --no-overwrite-dir -xzpf "$T/veri.tgz"
s 75 "Ayarlar yapılıyor"
update-desktop-database -q || true; update-desktop-database -q /usr/local/share/applications || true; update-mime-database /usr/share/mime 2>/dev/null || true; gtk-update-icon-cache -qf /usr/share/icons/hicolor || true
K=fatem; EV=/home/$K
[ -f /var/lib/fatem/bios.json ] && python3 - <<'P' || true
import json
p = '/var/lib/fatem/bios.json'; a = json.load(open(p)); a['cozunurluk'] = 'Otomatik'; json.dump(a, open(p, 'w'), ensure_ascii=False)
P
install -d -o $K -g $K "$EV/.config/fatem"; install -o $K -g $K -m 644 /dev/null "$EV/.config/fatem/yeni-surum"
X="$EV/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-keyboard-shortcuts.xml"; [ -f "$X" ] && mv "$X" "$X.eski" || true
chown root:root /etc/sudoers.d/fatem; chmod 440 /etc/sudoers.d/fatem; id -nG $K | grep -qw sudo || usermod -aG sudo $K
[ -f /var/lib/fatem/dil ] || echo tr > /var/lib/fatem/dil
if command -v glxinfo >/dev/null; then :; else s 88 "Oyun desteği ekleniyor"; (setsid -w apt-get update -qq && setsid -w apt-get install -y -qq --no-install-recommends mesa-utils) >/dev/null 2>&1 < /dev/null || true; fi
if [ -f /boot/grub/grub.cfg ] && [ -d /boot/grub/fatem ]; then      # açılış menüsündeki ad ve resim; bozuk çıkarsa eskisi kalır
  sed 's|"BIOS Ayarları[^"]*"|"FATEM SETTINGS  (F2 / DEL)"|; s|menuentry "BIOS"|menuentry "FATEM SETTINGS"|' /boot/grub/grub.cfg > "$T/grub.cfg"
  if [ "$(grep -c '^ *menuentry' "$T/grub.cfg")" = "$(grep -c '^ *menuentry' /boot/grub/grub.cfg)" ] && grub-script-check "$T/grub.cfg" 2>/dev/null; then cp "$T/grub.cfg" /boot/grub/grub.cfg.yeni && sync && mv /boot/grub/grub.cfg.yeni /boot/grub/grub.cfg; fi
  cp /usr/share/fatem/grub/arka.png /boot/grub/fatem/arka.png || true
fi
s 90 "Güvenlik parçaları ekleniyor"; systemctl daemon-reload || true
(setsid -w /usr/lib/fatem/yetki parca link duvar saat izin saglik kalkan kamera) >/dev/null 2>&1 < /dev/null || true
timedatectl set-ntp true 2>/dev/null || true; systemctl enable fatem-acilis >/dev/null 2>&1 || true; systemctl enable --now fatem-saat.timer fatem-kalkan.timer >/dev/null 2>&1 || true
if [ ! -f /var/lib/fatem/gizlilik.json ]; then [ -x /usr/sbin/nft ] && /usr/lib/fatem/yetki duvar ac >/dev/null 2>&1 < /dev/null || true; [ -x /usr/sbin/NetworkManager ] && /usr/lib/fatem/yetki wifi-kimlik ac >/dev/null 2>&1 < /dev/null || true; fi
rm -rf "${T:?}"; sync; s 100 "FATEM OS $S kuruldu. Bilgisayarı yeniden başlat."
exit 0
