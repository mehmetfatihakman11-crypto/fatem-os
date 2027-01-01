set -e
cd /home/claude/fatem; R=$PWD/root; KV=$(cat kver)
export DEBIAN_FRONTEND=noninteractive LC_ALL=C.UTF-8
mountpoint -q $R/proc || mount -t proc proc $R/proc; mountpoint -q $R/sys || mount -t sysfs sys $R/sys; mountpoint -q $R/dev || mount --bind /dev $R/dev; mountpoint -q $R/dev/pts || mount --bind /dev/pts $R/dev/pts
C(){ env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C.UTF-8 DEBIAN_FRONTEND=noninteractive chroot $R "$@"; }
if [ ! -f $R/.ilk ]; then
 rm -f $R/etc/resolv.conf; cp -L /etc/resolv.conf $R/etc/resolv.conf
 C apt-get update -qq; C apt-get install -y --reinstall tar >/dev/null; C apt-get install -y --no-install-recommends xcape libcurl3t64-gnutls libgtk-3-0t64 libnspr4 python3-pil- >/dev/null
 C dpkg-divert --local --rename --add /usr/sbin/update-grub; ln -sf /bin/true $R/usr/sbin/update-grub
 touch $R/.ilk
fi
find $R/etc/apt/sources.list $R/etc/apt/sources.list.d -type f -delete 2>/dev/null || true
cp -a --no-preserve=ownership cik12/. $R/; echo tr > $R/var/lib/fatem/dil; touch $R/var/lib/fatem/ilk; C update-desktop-database -q /usr/local/share/applications || true; C update-mime-database /usr/share/mime || true; chown root:root $R/etc/sudoers.d/fatem; chmod 440 $R/etc/sudoers.d/fatem
printf 'tr_TR.UTF-8 UTF-8\nen_US.UTF-8 UTF-8\n' > $R/etc/locale.gen; [ -d $R/usr/lib/locale/tr_TR.utf8 ] || C locale-gen >/dev/null || true
echo 'LANG=tr_TR.UTF-8' > $R/etc/default/locale; ln -sf /usr/share/zoneinfo/Europe/Istanbul $R/etc/localtime; echo Europe/Istanbul > $R/etc/timezone
C id fatem >/dev/null 2>&1 || C useradd -m -s /bin/bash -c FATEM fatem
echo 'fatem:fatem' | C chpasswd; for g in audio video sudo adm plugdev cdrom input vboxsf; do C usermod -aG $g fatem 2>/dev/null || true; done
mkdir -p $R/home/fatem/.config $R/var/lib/fatem; echo tr_TR > $R/home/fatem/.config/user-dirs.locale
for d in Masaüstü Belgeler İndirilenler Resimler Müzik Videolar Şablonlar Genel; do mkdir -p $R/home/fatem/$d; done
cat > $R/home/fatem/.config/user-dirs.dirs <<'X'
XDG_DESKTOP_DIR="$HOME/Masaüstü"
XDG_DOWNLOAD_DIR="$HOME/İndirilenler"
XDG_TEMPLATES_DIR="$HOME/Şablonlar"
XDG_PUBLICSHARE_DIR="$HOME/Genel"
XDG_DOCUMENTS_DIR="$HOME/Belgeler"
XDG_MUSIC_DIR="$HOME/Müzik"
XDG_PICTURES_DIR="$HOME/Resimler"
XDG_VIDEOS_DIR="$HOME/Videolar"
X
C chown -R fatem:fatem /home/fatem
C plymouth-set-default-theme fatem 2>/dev/null || { C update-alternatives --install /usr/share/plymouth/themes/default.plymouth default.plymouth /usr/share/plymouth/themes/fatem/fatem.plymouth 200; C update-alternatives --set default.plymouth /usr/share/plymouth/themes/fatem/fatem.plymouth; }
C systemctl enable fatem-post fatem-desktop systemd-networkd NetworkManager systemd-resolved systemd-timesyncd >/dev/null 2>&1; C systemctl set-default graphical.target >/dev/null 2>&1
C systemctl mask grub-common grub-initrd-fallback ldconfig motd-news.timer NetworkManager-wait-online e2scrub_reap systemd-networkd-wait-online apt-daily.timer apt-daily-upgrade.timer e2scrub_all.timer getty@tty1 plymouth-quit-wait >/dev/null 2>&1
ln -sf ../run/systemd/resolve/stub-resolv.conf $R/etc/resolv.conf
: > $R/etc/machine-id; rm -f $R/var/lib/dbus/machine-id
touch $R/etc/.updated $R/var/.updated
[ -f $R/.vid ] || { cp -L /etc/resolv.conf /tmp/rc; rm -f $R/etc/resolv.conf; cp /tmp/rc $R/etc/resolv.conf; C apt-get update -qq; C apt-get install -y --no-install-recommends xserver-xorg-video-fbdev xserver-xorg-video-vesa >/dev/null; ln -sf ../run/systemd/resolve/stub-resolv.conf $R/etc/resolv.conf; touch $R/.vid; }
[ -f $R/.v12 ] || { rm -f $R/etc/resolv.conf; cp -L /etc/resolv.conf $R/etc/resolv.conf; C apt-get update -qq; C apt-get install -y --no-install-recommends mesa-utils fonts-noto-core fonts-droid-fallback >/dev/null; ln -sf ../run/systemd/resolve/stub-resolv.conf $R/etc/resolv.conf; touch $R/.v12; }
[ -f $R/.v14 ] || { rm -f $R/etc/resolv.conf; cp -L /etc/resolv.conf $R/etc/resolv.conf; C apt-get update -qq; C apt-get install -y --no-install-recommends nftables clamav clamav-freshclam apparmor smartmontools gir1.2-gst-plugins-base-1.0 gstreamer1.0-plugins-good gstreamer1.0-gtk3 gstreamer1.0-pulseaudio util-linux-extra >/dev/null; ln -sf ../run/systemd/resolve/stub-resolv.conf $R/etc/resolv.conf; touch $R/.v14; }
[ -f $R/.v20 ] || { rm -f $R/etc/resolv.conf; cp -L /etc/resolv.conf $R/etc/resolv.conf; C apt-get update -qq; C apt-get install -y --no-install-recommends ntfs-3g efibootmgr qrencode fdisk util-linux >/dev/null; ln -sf ../run/systemd/resolve/stub-resolv.conf $R/etc/resolv.conf; touch $R/.v20; }
C systemctl disable clamav-freshclam nftables apparmor smartmontools >/dev/null 2>&1 || true; C systemctl enable fatem-duvar fatem-acilis fatem-saat.timer fatem-kalkan.timer >/dev/null 2>&1
printf '# Her Wi-Fi ağına farklı donanım adresi gösterilir\n[connection]\nwifi.cloned-mac-address=stable\nipv6.ip6-privacy=2\n' > $R/etc/NetworkManager/conf.d/91-fatem-kimlik.conf; echo '{"duvar": true, "kimlik": true}' > $R/var/lib/fatem/gizlilik.json
sed -i '/pam_lastlog.so/d' $R/etc/pam.d/login
printf 'ACTIVE_CONSOLES="/dev/tty[1-6]"\nCHARMAP="UTF-8"\nCODESET="Lat15"\nFONTFACE="TerminusBold"\nFONTSIZE="8x16"\nVIDEOMODE=\n' > $R/etc/default/console-setup; C setupcon --save-only || true
# modül ayıklama
M=$R/lib/modules/$KV/kernel; if [ ! -f $R/.mod ]; then
 cd $M; rm -rf drivers/net/wireless drivers/infiniband sound/soc drivers/iio drivers/staging drivers/isdn drivers/comedi drivers/mtd drivers/hwmon drivers/gpu/drm/{amd,nouveau,i915,radeon,xe,gma500,ast,mgag200,panel,bridge} drivers/media/{pci,dvb-frontends,tuners,i2c,platform,test-drivers} drivers/media/usb/{dvb*,em28xx,cx231xx,au0828,tm6000,pvrusb2,go7007,gspca} fs/{ceph,ocfs2,gfs2,btrfs,xfs,jfs,reiserfs,bcachefs,smb,nfs,nfsd,afs,ubifs,f2fs,orangefs,dlm,coda,lockd} net/{ceph,wireless,mac80211,bluetooth,sctp,tipc,openvswitch,batman-adv,rxrpc,dccp,rds,smc,can} drivers/bluetooth drivers/nfc drivers/scsi/{lpfc,qla2xxx,qla4xxx,bfa,be2iscsi,bnx2fc,bnx2i,cxgbi,mpt3sas,megaraid,aic7xxx,aic94xx,isci,smartpqi,elx,mpi3mr} drivers/crypto drivers/accel drivers/fpga drivers/edac drivers/leds drivers/regulator drivers/mfd drivers/power drivers/rtc drivers/w1 drivers/greybus drivers/most drivers/ntb drivers/platform drivers/thunderbolt drivers/target drivers/vdpa drivers/net/{can,wwan,ieee802154,hamradio,dsa,fddi,usb,arcnet} 2>/dev/null || true
 cd drivers/net/ethernet && ls | grep -vE '^(intel|amd|realtek)$' | xargs rm -rf; rm -rf intel/{ice,i40e,iavf,ixgbe,ixgbevf,fm10k,igc,igb,igbvf,idpf} amd/{xgbe,pds_core}; cd /home/claude/fatem; touch $R/.mod
fi
for a in thunar-bulk-rename htop python3.12 xfce4-file-manager xfce4-mail-reader xfce4-terminal-emulator xfce4-web-browser xfce4-accessibility-settings xfce4-color-settings xfce4-settings-editor xfce4-mime-settings xfce-workspaces-settings xfce-wmtweaks-settings xfce-wm-settings xfce-ui-settings xfce-settings-manager xfce-display-settings org.xfce.mousepad-settings thunar-settings; do f=$R/usr/share/applications/$a.desktop; [ -f $f ] && { grep -q ^NoDisplay $f && sed -i 's/^NoDisplay=.*/NoDisplay=true/' $f || sed -i '/^\[Desktop Entry\]/a NoDisplay=true' $f; }; done || true
C update-desktop-database -q || true; C gtk-update-icon-cache -qf /usr/share/icons/hicolor || true
C depmod $KV; printf 'vmwgfx\nvboxvideo\nbochs\novl\nisofs\nahci\nsd_mod\nsr_mod\nloop\nsquashfs\noverlay\n' | grep -v ovl > $R/etc/initramfs-tools/modules
C update-initramfs -c -k $KV 2>&1 | grep -v '^W' || true
ls -lh $R/boot; grep -l . $R/etc/apt/sources.list.d/*
