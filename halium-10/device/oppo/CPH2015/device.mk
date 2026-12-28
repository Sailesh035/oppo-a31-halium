# device.mk for Oppo A31 (CPH2015 / oppo6765_19581) — Halium 10.0 (Path A)

# Inherit proprietary vendor blobs once extracted from stock vendor.bin
$(call inherit-product-if-exists, vendor/oppo/CPH2015/CPH2015-vendor.mk)

# Copy verified fstab
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/fstab.mt6765:$(TARGET_COPY_OUT_VENDOR)/etc/fstab.mt6765

# Display properties (720x1600, PowerVR Rogue GE8320)
PRODUCT_PROPERTY_OVERRIDES += \
    ro.sf.lcd_density=320 \
    ro.opengles.version=196610 \
    ro.hardware.egl=mtk \
    ro.hardware.gralloc=mt6765 \
    ro.product.first_api_level=28

# Halium 10 / VNDK 28 compatibility placeholder (for stock Android 9 blobs)
PRODUCT_EXTRA_VNDK_VERSIONS := 28

# USB / debugging
PRODUCT_DEFAULT_PROPERTY_OVERRIDES += \
    ro.adb.secure=0 \
    persist.sys.usb.config=mtp,adb
