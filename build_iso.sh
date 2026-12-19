#!/bin/bash
set -e

WORK_DIR="$PWD/iso_work"
CHROOT_DIR="$WORK_DIR/chroot"
ISO_DIR="$WORK_DIR/image"

mkdir -p "$CHROOT_DIR" "$ISO_DIR/live" "$ISO_DIR/boot/grub"

# 1. Base Debian System banayen
sudo debootstrap --arch=amd64 --variant=minbase bookworm "$CHROOT_DIR" http://debian.org

# 2. Zaroori system files mount karen
sudo mount --bind /dev "$CHROOT_DIR/dev"
sudo mount --bind /proc "$CHROOT_DIR/proc"
sudo mount --bind /sys "$CHROOT_DIR/sys"

# 3. Launcher copy karen
sudo cp launcher.py "$CHROOT_DIR/usr/local/bin/launcher.py"

# 4. Chroot ke andar Kernel, Xorg, Chrome, LibreOffice aur Auto-Start setup karen
sudo chroot "$CHROOT_DIR" /bin/bash << 'EOF'
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends \
    linux-image-amd64 live-boot systemd-sysv \
    xorg openbox python3 python3-tk pcmanfm \
    libreoffice-writer libreoffice-calc libreoffice-impress \
    wget gnupg ca-certificates sudo network-manager fonts-noto-color-emoji

# Google Chrome install karen
wget -q -O - https://google.com | gpg --dearmor -o /usr/share/keyrings/google-chrome.gpg
echo "deb [arch=amd64 signed-by=/usr/share/keyrings/google-chrome.gpg] http://google.com stable main" > /etc/apt/sources.list.d/google-chrome.list
apt-get update
apt-get install -y --no-install-recommends google-chrome-stable

# Live User aur Auto-Login banayen
useradd -m -s /bin/bash user
echo "user ALL=(ALL) NOPASSWD: ALL" >> /etc/sudoers

mkdir -p /etc/systemd/system/getty@tty1.service.d
cat << 'AUTOLOGIN' > /etc/systemd/system/getty@tty1.service.d/override.conf
[Service]
ExecStart=
ExecStart=-/sbin/agetty --autologin user --noclear %I $TERM
AUTOLOGIN

# Boot hote hi Xorg aur Launcher auto-start karen
cat << 'BASHRC' > /home/user/.bash_profile
if [ -z "$DISPLAY" ] && [ "$XDG_VTNR" = 1 ]; then
  exec startx
fi
BASHRC

cat << 'XINIT' > /home/user/.xinitrc
openbox &
python3 /usr/local/bin/launcher.py
XINIT

chown -R user:user /home/user
apt-get clean
rm -rf /var/lib/apt/lists/*
EOF

# Unmount
sudo umount "$CHROOT_DIR/dev"
sudo umount "$CHROOT_DIR/proc"
sudo umount "$CHROOT_DIR/sys"

# 5. SquashFS aur Kernel copy karen
sudo mksquashfs "$CHROOT_DIR" "$ISO_DIR/live/filesystem.squashfs" -e boot
sudo cp "$CHROOT_DIR"/boot/vmlinuz-* "$ISO_DIR/live/vmlinuz"
sudo cp "$CHROOT_DIR"/boot/initrd.img-* "$ISO_DIR/live/initrd"

# 6. GRUB Bootloader Config
cat << 'GRUB' > "$ISO_DIR/boot/grub/grub.cfg"
set default="0"
set timeout=1

menuentry "My Portable PC Launcher (Live Secure Mode)" {
    linux /live/vmlinuz boot=live toram quiet splash
    initrd /live/initrd
}
GRUB

# 7. Final Bootable ISO banayen
grub-mkrescue -o MyPortablePCLauncher.iso "$ISO_DIR"
