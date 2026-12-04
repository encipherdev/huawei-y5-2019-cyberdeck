#!/system/bin/sh
sleep 12
sysctl -w vm.swappiness=100
sysctl -w vm.page-cluster=0
sysctl -w vm.vfs_cache_pressure=50
echo 128 > /sys/block/mmcblk0/queue/read_ahead_kb 2>/dev/null
echo 500 > /sys/devices/system/cpu/cpufreq/schedutil/up_rate_limit_us 2>/dev/null
echo 5000 > /sys/devices/system/cpu/cpufreq/schedutil/down_rate_limit_us 2>/dev/null
if [ -b /dev/block/zram0 ]; then
    cur=$(cat /sys/block/zram0/disksize 2>/dev/null || echo 0)
    if [ "$cur" -lt 1200000000 ]; then
        swapoff /dev/block/zram0 2>/dev/null
        echo 1 > /sys/block/zram0/reset 2>/dev/null
        echo lz4 > /sys/block/zram0/comp_algorithm 2>/dev/null
        echo 1288490188 > /sys/block/zram0/disksize 2>/dev/null
        mkswap /dev/block/zram0 2>/dev/null
        swapon /dev/block/zram0 2>/dev/null
    fi
fi
