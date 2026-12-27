# 1.3: gerçek bilgisayar sürücüleri. kur.sh'den önce bir kez çalıştırılır (chroot: root/).
set -e; cd /home/claude/fatem; KV=$(cat kver); R=$PWD/root
C(){ env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C.UTF-8 DEBIAN_FRONTEND=noninteractive chroot $R "$@"; }
C apt-get update -qq
C apt-get install -y --no-install-recommends network-manager wpasupplicant gir1.2-nm-1.0 wireless-regdb iw rfkill intel-microcode amd64-microcode upower firmware-sof-signed libinput-bin
C apt-get install -y --no-install-recommends linux-firmware-{amd-graphics,broadcom-wireless,intel-graphics,intel-misc,intel-wireless,misc,nvidia-graphics,mediatek,qualcomm-wireless,realtek,marvell-wireless}
# linux-modules-$KV ve linux-modules-extra-$KV paketlerinin lib/modules içeriği root/lib/modules/$KV altına yeniden açılır,
# sunucu donanımı (infiniband, fiber kanal, küme dosya sistemleri...) çıkarılır, ardından: depmod $KV
