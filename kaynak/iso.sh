set -e
cd /home/claude/fatem; R=$PWD/root; KV=$(cat kver)
for p in $(ls /proc | grep -E '^[0-9]+$'); do [ "$(readlink /proc/$p/root 2>/dev/null)" = "$R" ] && kill $p || true; done; sleep 1
umount $R/tmp/.X11-unix 2>/dev/null || true
bash kur.sh > /tmp/kur.log 2>&1
for m in dev/pts dev sys proc; do umount $R/$m 2>/dev/null || true; done
rm -rf $R/run/* $R/tmp/* $R/tmp/.X* $R/home/fatem/.cache $R/home/fatem/.config/{xfce4,dconf,fatem,mtpaint} $R/home/fatem/.dbus $R/home/fatem/.fatem_gecmis $R/home/fatem/.local $R/home/fatem/.viminfo
rm -rf iso; mkdir -p iso/live iso/boot/grub/fatem
cp $R/boot/vmlinuz-$KV iso/live/vmlinuz; cp $R/boot/initrd.img-$KV iso/live/initrd.img
cp $R/usr/share/fatem/grub/* iso/boot/grub/fatem/; cp iso-grub12.cfg iso/boot/grub/grub.cfg
C=${1:-xz}; [ $C = xz ] && O="-comp xz -b 1M -Xdict-size 100% -Xbcj x86" || O="-comp zstd -Xcompression-level 3"
mksquashfs $R iso/live/filesystem.squashfs $O -noappend -no-progress -wildcards -e 'boot/*' 'var/cache/apt/*.bin' 'var/cache/apt/archives/*.deb' 'var/lib/apt/lists/*' 'var/log/*' 'usr/share/doc/*' 'usr/share/man/*' 'usr/share/help/*' '.ilk' '.mod' '.vid' '.v12' '.v14' '.v20' 'lib/firmware/nvidia/*/gsp' 'usr/lib/firmware/nvidia/*/gsp' 'usr/lib/firmware/'{dpaa2,liquidio,cxgb4,bnx2x,vxge,ueagle-atm,asihpi,xe,ti-connectivity,nxp,libertas,qcom} 'usr/share/fonts/truetype/noto/*-Condensed*' 'usr/share/fonts/truetype/noto/NotoSerif*' 'usr/share/fonts/truetype/noto/NotoMusic*' 'usr/share/locale/[!etl]*' 'usr/share/icons/Adwaita/cursors-*' '**/__pycache__' 'usr/lib/x86_64-linux-gnu/dri/*_drv_video.so' >/dev/null
mkdir -p cikti; grub-mkrescue -o cikti/FATEM-OS-2.0-Beta.iso iso -- -volid FATEM_OS >/tmp/iso.log 2>&1
ls -lh cikti iso/live
