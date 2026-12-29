set -e; cd /home/claude/fatem; V=1.7; mkdir -p pk cikti; ( cd cik12; find . -type f -not -path '*/__pycache__/*' | sort | while read -r f; do cmp -s "$f" "../ov/$f" || echo "${f#./}"; done ) > pk/liste
grep -v '^etc/\(hostname\|hosts\)' pk/liste > pk/l2; tar -C cik12 --owner=0 --group=0 -czf pk/veri.tgz -T pk/l2; H=$(sha256sum pk/veri.tgz | cut -d' ' -f1)
{ sed "s/@V@/$V/g; s/@H@/$H/g" src/kur-bas.sh | sed '/^@NOTLAR@$/,$d'; sed 's/^/# NOT: /' cik12/usr/lib/fatem/yenilikler.txt; sed "s/@V@/$V/g; s/@H@/$H/g" src/kur-bas.sh | sed '1,/^@NOTLAR@$/d'; echo __VERI__; cat pk/veri.tgz; } > cikti/FATEM-Guncelleme-$V.run
cat pk/l2; ls -la cikti/*.run
