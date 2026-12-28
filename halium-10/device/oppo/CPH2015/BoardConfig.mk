# BoardConfig.mk for Oppo A31 (CPH2015 / oppo6765_19581 / OP4C7D) — Halium 10.0 (Path A)
# Verified hardware & partition parameters from stock CPH2015 boot.img and vendor.bin.

DEVICE_PATH := device/oppo/CPH2015

# Architecture (MT6765 Helio P35, Cortex-A53 octa-core)
TARGET_ARCH := arm64
TARGET_ARCH_VARIANT := armv8-a
TARGET_CPU_ABI := arm64-v8a
TARGET_CPU_ABI2 :=
TARGET_CPU_VARIANT := generic
TARGET_CPU_VARIANT_RUNTIME := cortex-a53

TARGET_2ND_ARCH := arm
TARGET_2ND_ARCH_VARIANT := armv8-a
TARGET_2ND_CPU_ABI := armeabi-v7a
TARGET_2ND_CPU_ABI2 := armeabi
TARGET_2ND_CPU_VARIANT := generic
TARGET_2ND_CPU_VARIANT_RUNTIME := cortex-a53

# Platform
TARGET_BOARD_PLATFORM := mt6765
TARGET_BOOTLOADER_BOARD_NAME := oppo6765_19581
TARGET_NO_BOOTLOADER := true

# Kernel (official oppo-source/A31 kernel-4.9.117 + MDP/CMDQ camera fix + Halium 10 config)
TARGET_KERNEL_SOURCE := kernel/oppo/CPH2015/kernel-4.9
TARGET_KERNEL_CONFIG := oppo6765_19581_defconfig
TARGET_KERNEL_ADDITIONAL_CONFIG := halium-10-op4c7d.config
BOARD_KERNEL_IMAGE_NAME := Image.gz-dtb
TARGET_KERNEL_CLANG_COMPILE := false

# Boot header v1 — verified from stock boot.img
BOARD_BOOTIMG_HEADER_VERSION := 1
BOARD_KERNEL_BASE := 0x40078000
BOARD_KERNEL_PAGESIZE := 2048
BOARD_KERNEL_OFFSET := 0x00008000
BOARD_RAMDISK_OFFSET := 0x11a88000
BOARD_SECOND_OFFSET := 0x00f00000
BOARD_KERNEL_TAGS_OFFSET := 0x07808000
BOARD_KERNEL_CMDLINE := bootopt=64S3,32N2,64N2 androidboot.hardware=mt6765 androidboot.selinux=permissive apparmor=1 security=apparmor binder.devices=binder,hwbinder,vndbinder,anbox-binder,anbox-hwbinder,anbox-vndbinder
BOARD_MKBOOTIMG_ARGS += --header_version $(BOARD_BOOTIMG_HEADER_VERSION)
BOARD_MKBOOTIMG_ARGS += --ramdisk_offset $(BOARD_RAMDISK_OFFSET)
BOARD_MKBOOTIMG_ARGS += --tags_offset $(BOARD_KERNEL_TAGS_OFFSET)

# Static non-dynamic partitions (verified via fastboot getvar all / blockdev)
BOARD_BUILD_SYSTEM_ROOT_IMAGE := true
BOARD_BOOTIMAGE_PARTITION_SIZE := 33554432
BOARD_RECOVERYIMAGE_PARTITION_SIZE := 33554432
BOARD_SYSTEMIMAGE_PARTITION_SIZE := 6442450944
BOARD_VENDORIMAGE_PARTITION_SIZE := 1174405120
BOARD_CACHEIMAGE_PARTITION_SIZE := 452984832
BOARD_FLASH_BLOCK_SIZE := 131072
BOARD_SYSTEMIMAGE_FILE_SYSTEM_TYPE := ext4
BOARD_VENDORIMAGE_FILE_SYSTEM_TYPE := ext4
BOARD_CACHEIMAGE_FILE_SYSTEM_TYPE := ext4

# Treble / VNDK (Path A: Halium 10 container using stock Android 9.0 / VNDK 28 vendor blobs)
PRODUCT_FULL_TREBLE_OVERRIDE := true
BOARD_VNDK_VERSION := current
BOARD_PROPERTY_OVERRIDES_SPLIT_ENABLED := true
TARGET_COPY_OUT_VENDOR := vendor

# Stock VINTF manifest extracted from A31 vendor.bin (target-level=3)
DEVICE_MANIFEST_FILE := $(DEVICE_PATH)/manifest.xml

# Halium / SELinux (permissive during bring-up)
BOARD_SEPOLICY_DIRS := $(DEVICE_PATH)/sepolicy
TARGET_NO_RECOVERY := false

# Display / PowerVR Rogue GE8320
TARGET_SCREEN_WIDTH := 720
TARGET_SCREEN_HEIGHT := 1600
TARGET_USES_HWC2 := true
NUM_FRAMEBUFFER_SURFACE_BUFFERS := 3
