# Product makefile for Oppo A31 (CPH2015) — Halium 10.0

$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/full_base_telephony.mk)
$(call inherit-product, device/oppo/CPH2015/device.mk)
$(call inherit-product-if-exists, vendor/halium/config/common.mk)

PRODUCT_NAME := halium_CPH2015
PRODUCT_DEVICE := CPH2015
PRODUCT_BRAND := OPPO
PRODUCT_MODEL := CPH2015
PRODUCT_MANUFACTURER := OPPO
PRODUCT_GMS_CLIENTID_BASE := android-oppo
