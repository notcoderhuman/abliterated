"""Build the sourced hardware database and check every numeric fact against its source.

Each seed row names one official manufacturer or cloud-provider page. `build`
fetches that page (cached under .cache/hardware/) and records whether each
capacity and bandwidth value appears in its text. Unconfirmed bandwidth becomes
unknown. Unconfirmed capacity is retained but flagged for manual source review,
because the page may be rendered client-side or block automated requests.
Existing hand-reviewed records are preserved unless a seed row replaces them.
"""
import argparse
import hashlib
import html
import json
import re
import time
from datetime import date
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from scripts.hub import ROOT, read, write

OUT = 'data/hardware/components.json'
CHECKS = 'data/hardware/source-checks.json'
NV_DESK = 'https://www.nvidia.com/en-us/geforce/graphics-cards/compare/'
NV_LAP = 'https://www.nvidia.com/en-us/geforce/laptops/compare/'
NV_16 = 'https://www.nvidia.com/en-us/geforce/graphics-cards/16-series/'
NV_30 = 'https://www.nvidia.com/en-us/geforce/graphics-cards/30-series/'
NV_40 = 'https://www.nvidia.com/en-us/geforce/graphics-cards/40-series/'
LAPTOP_NOTE = ('Laptop GPU power limits and memory clocks are OEM-configurable; performance differs '
               'between laptops with the same GPU name. No performance estimate is assigned.')
NOMINAL = ('Nominal manufacturer capacity; enter actual installed memory and available storage. '
           'Runtime and driver compatibility are evaluated separately.')

# (id, name, kind, manufacturer, variant, architecture, vram, ram, unified, bandwidth GB/s, qualifier, memory type, source, extra)
G = 'gpu'
SEED = [
    ('rtx-2070-max-q', 'GeForce RTX 2070 Max-Q · 8 GB', 'gpu', 'NVIDIA', 'laptop', 'Turing', 8, None, False, None, None, 'GDDR6', 'https://www.nvidia.com/en-gb/geforce/news/geforce-rtx-20-series-laptops/', {'notes': ['Laptop GPU power limits and memory clocks are OEM-configurable; performance differs between laptops with the same GPU name. No performance estimate is assigned.']}),
    ('rtx-2080-max-q', 'GeForce RTX 2080 Max-Q · 8 GB', 'gpu', 'NVIDIA', 'laptop', 'Turing', 8, None, False, None, None, 'GDDR6', 'https://www.nvidia.com/en-gb/geforce/news/geforce-rtx-20-series-laptops/', {'notes': ['Laptop GPU power limits and memory clocks are OEM-configurable; performance differs between laptops with the same GPU name. No performance estimate is assigned.']}),
    ('rx-7600m', 'Radeon RX 7600M · 8 GB', 'gpu', 'AMD', 'laptop', 'RDNA 3', 8, None, False, None, None, 'GDDR6', 'https://www.amd.com/en/newsroom/press-releases/2023-1-4-amd-unveils-suite-of-new-radeon-gpus-to-power-high.html', {'notes': ['Laptop GPU power limits and memory clocks are OEM-configurable; performance differs between laptops with the same GPU name. No performance estimate is assigned.']}),
    ('rx-7600m-xt', 'Radeon RX 7600M XT · 8 GB', 'gpu', 'AMD', 'laptop', 'RDNA 3', 8, None, False, None, None, 'GDDR6', 'https://www.amd.com/en/newsroom/press-releases/2023-1-4-amd-unveils-suite-of-new-radeon-gpus-to-power-high.html', {'notes': ['Laptop GPU power limits and memory clocks are OEM-configurable; performance differs between laptops with the same GPU name. No performance estimate is assigned.']}),
    ('rx-7600s', 'Radeon RX 7600S · 8 GB', 'gpu', 'AMD', 'laptop', 'RDNA 3', 8, None, False, None, None, 'GDDR6', 'https://www.amd.com/en/newsroom/press-releases/2023-1-4-amd-unveils-suite-of-new-radeon-gpus-to-power-high.html', {'notes': ['Laptop GPU power limits and memory clocks are OEM-configurable; performance differs between laptops with the same GPU name. No performance estimate is assigned.']}),
    ('rx-7700s', 'Radeon RX 7700S · 8 GB', 'gpu', 'AMD', 'laptop', 'RDNA 3', 8, None, False, None, None, 'GDDR6', 'https://www.amd.com/en/newsroom/press-releases/2023-1-4-amd-unveils-suite-of-new-radeon-gpus-to-power-high.html', {'notes': ['Laptop GPU power limits and memory clocks are OEM-configurable; performance differs between laptops with the same GPU name. No performance estimate is assigned.']}),
    ('rx-7900m', 'Radeon RX 7900M · 16 GB', 'gpu', 'AMD', 'laptop', 'RDNA 3', 16, None, False, None, None, 'GDDR6', 'https://www.amd.com/en/newsroom/press-releases/2023-10-19-amd-introduces-fastest-amd-radeon-laptop-graphics-.html', {'notes': ['Laptop GPU power limits and memory clocks are OEM-configurable; performance differs between laptops with the same GPU name. No performance estimate is assigned.']}),
    ('snapdragon-8-gen-3', 'Snapdragon 8 Gen 3 (mobile)', 'device', 'Qualcomm', 'mobile', 'arm64', None, None, False, None, None, None, 'https://www.qualcomm.com/smartphones/products/8-series/snapdragon-8-gen-3-mobile-platform', {'notes': ['Enter device RAM. Adreno and Hexagon do not add separate memory. Android runtime, operator coverage and device-specific memory limits require confirmation.']}),
    ('core-i3-1215u', 'Intel Core i3-1215U (UHD Graphics)', 'cpu', 'Intel', 'laptop', 'x86_64', None, None, False, None, None, None, 'https://www.intel.com/content/www/us/en/products/sku/226263/intel-core-i31215u-processor-10m-cache-up-to-4-40-ghz/specifications.html', {'notes': ['Integrated graphics share installed RAM. Graphics branding can depend on memory configuration. Use CPU estimates only unless the exact graphics backend is verified. No NPU allocation assumed.']}),
    ('core-i5-1135g7', 'Intel Core i5-1135G7 (Iris Xe eligible)', 'cpu', 'Intel', 'laptop', 'x86_64', None, None, False, None, None, None, 'https://www.intel.com/content/www/us/en/products/sku/208658/intel-core-i51135g7-processor-8m-cache-up-to-4-20-ghz/specifications.html', {'notes': ['Integrated graphics share installed RAM. Graphics branding can depend on memory configuration. Use CPU estimates only unless the exact graphics backend is verified. No NPU allocation assumed.']}),
    ('core-ultra-5-125h', 'Intel Core Ultra 5 125H (Arc eligible)', 'cpu', 'Intel', 'laptop', 'x86_64', None, None, False, None, None, None, 'https://www.intel.com/content/www/us/en/products/sku/236848/intel-core-ultra-5-processor-125h-18m-cache-up-to-4-50-ghz/specifications.html', {'notes': ['Integrated graphics share installed RAM. Graphics branding can depend on memory configuration. Use CPU estimates only unless the exact graphics backend is verified. No NPU allocation assumed.']}),
    ('snapdragon-8-gen-2', 'Snapdragon 8 Gen 2 (mobile)', 'device', 'Qualcomm', 'mobile', 'arm64', None, None, False, None, None, None, 'https://www.qualcomm.com/smartphones/products/8-series/snapdragon-8-gen-2-mobile-platform', {'notes': ['Enter device RAM. Adreno and Hexagon do not add separate memory. Android runtime, operator coverage and device-specific memory limits require confirmation.']}),
    ('snapdragon-7-gen-3', 'Snapdragon 7 Gen 3 (mobile)', 'device', 'Qualcomm', 'mobile', 'arm64', None, None, False, None, None, None, 'https://www.qualcomm.com/smartphones/products/7-series/snapdragon-7-gen-3-mobile-platform', {'notes': ['Enter device RAM. Adreno and Hexagon do not add separate memory. Android runtime, operator coverage and device-specific memory limits require confirmation.']}),
    ('ryzen-5-7640u', 'AMD Ryzen 5 7640U · Radeon 760M', 'cpu', 'AMD', 'laptop', 'x86_64', None, None, False, None, None, None, 'https://www.amd.com/en/products/processors/laptop/ryzen/7000-series/amd-ryzen-5-7640u.html', {'notes': ['Integrated Radeon 760M shares system RAM. Enter installed memory. Select CPU for a CPU estimate. No dedicated VRAM, NPU allocation or GPU backend is assumed.']}),
    ('ryzen-7-8840u', 'AMD Ryzen 7 8840U · Radeon 780M', 'cpu', 'AMD', 'laptop', 'x86_64', None, None, False, None, None, None, 'https://www.amd.com/en/products/processors/laptop/ryzen/8000-series/amd-ryzen-7-8840u.html', {'notes': ['Integrated Radeon 780M shares system RAM. Enter installed memory. Select CPU for a CPU estimate. No dedicated VRAM, NPU allocation or GPU backend is assumed.']}),
    ('ryzen-ai-7-350', 'AMD Ryzen AI 7 350 · Radeon 860M', 'cpu', 'AMD', 'laptop', 'x86_64', None, None, False, None, None, None, 'https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-7-350.html', {'notes': ['Integrated Radeon 860M shares system RAM. Enter installed memory. Select CPU for a CPU estimate. No dedicated VRAM, NPU allocation or GPU backend is assumed.']}),
    ('ryzen-ai-5-340', 'AMD Ryzen AI 5 340 · Radeon 840M', 'cpu', 'AMD', 'laptop', 'x86_64', None, None, False, None, None, None, 'https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-5-340.html', {'notes': ['Integrated Radeon 840M shares system RAM. Enter installed memory. Select CPU for a CPU estimate. No dedicated VRAM, NPU allocation or GPU backend is assumed.']}),
    ('ryzen-7-7735u', 'AMD Ryzen 7 7735U · Radeon 680M', 'cpu', 'AMD', 'laptop', 'x86_64', None, None, False, None, None, None, 'https://www.amd.com/en/products/processors/laptop/ryzen/7000-series/amd-ryzen-7-7735u.html', {'notes': ['Integrated Radeon 680M shares system RAM. Enter installed memory. Select CPU for a CPU estimate. No dedicated VRAM, NPU allocation or GPU backend is assumed.']}),
    ('ryzen-5-8540u', 'AMD Ryzen 5 8540U · Radeon 740M', 'cpu', 'AMD', 'laptop', 'x86_64', None, None, False, None, None, None, 'https://www.amd.com/en/products/processors/laptop/ryzen/8000-series/amd-ryzen-5-8540u.html', {'notes': ['Integrated Radeon 740M shares system RAM. Enter installed memory. Select CPU for a CPU estimate. No dedicated VRAM, NPU allocation or GPU backend is assumed.']}),
    ('ryzen-ai-9-365', 'AMD Ryzen AI 9 365 · Radeon 880M', 'cpu', 'AMD', 'laptop', 'x86_64', None, None, False, None, None, None, 'https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-9-365.html', {'notes': ['Integrated Radeon 880M uses shared system RAM. Enter installed memory. No dedicated GPU budget or NPU runtime support is inferred.']}),
    ('surface-pro-11-x-plus-16', 'Surface Pro 11 · Snapdragon X Plus · 16 GB', 'device', 'Microsoft', 'laptop', 'arm64', None, 16, False, None, None, 'LPDDR5x', 'https://learn.microsoft.com/en-us/surface/tech-specs/surface-pro-snapdragon-tech-specs', {'notes': ['Windows on Arm model with shared system memory. CPU estimate only by default. Adreno GPU and Hexagon NPU availability do not establish runtime support.']}),
    ('rx-6600m', 'Radeon RX 6600M · 8 GB', 'gpu', 'AMD', 'laptop', 'RDNA 2', 8, None, False, None, None, 'GDDR6', 'https://www.amd.com/en/newsroom/press-releases/2021-5-31-amd-unveils-rdna-2-based-mobile-graphics-new-amd-.html', {'notes': [LAPTOP_NOTE]}),
    ('rx-6700m', 'Radeon RX 6700M · 10 GB', 'gpu', 'AMD', 'laptop', 'RDNA 2', 10, None, False, None, None, 'GDDR6', 'https://www.amd.com/en/newsroom/press-releases/2021-5-31-amd-unveils-rdna-2-based-mobile-graphics-new-amd-.html', {'notes': [LAPTOP_NOTE]}),
    ('rx-6800m', 'Radeon RX 6800M · 12 GB', 'gpu', 'AMD', 'laptop', 'RDNA 2', 12, None, False, None, None, 'GDDR6', 'https://www.amd.com/en/newsroom/press-releases/2021-5-31-amd-unveils-rdna-2-based-mobile-graphics-new-amd-.html', {'notes': [LAPTOP_NOTE]}),
    ('arc-a350m', 'Intel Arc A350M · 4 GB', 'gpu', 'Intel', 'laptop', 'Xe-HPG (Alchemist)', 4, None, False, None, None, 'GDDR6', 'https://www.intel.com/content/www/us/en/support/articles/000091109/graphics.html', {'notes': [LAPTOP_NOTE]}),
    ('arc-a370m', 'Intel Arc A370M · 4 GB', 'gpu', 'Intel', 'laptop', 'Xe-HPG (Alchemist)', 4, None, False, None, None, 'GDDR6', 'https://www.intel.com/content/www/us/en/support/articles/000091109/graphics.html', {'notes': [LAPTOP_NOTE]}),
    ('arc-a550m', 'Intel Arc A550M · 8 GB', 'gpu', 'Intel', 'laptop', 'Xe-HPG (Alchemist)', 8, None, False, None, None, 'GDDR6', 'https://www.intel.com/content/www/us/en/support/articles/000091109/graphics.html', {'notes': [LAPTOP_NOTE]}),
    ('arc-a730m', 'Intel Arc A730M · 12 GB', 'gpu', 'Intel', 'laptop', 'Xe-HPG (Alchemist)', 12, None, False, None, None, 'GDDR6', 'https://www.intel.com/content/www/us/en/support/articles/000091109/graphics.html', {'notes': [LAPTOP_NOTE]}),
    ('arc-a770m', 'Intel Arc A770M · 16 GB', 'gpu', 'Intel', 'laptop', 'Xe-HPG (Alchemist)', 16, None, False, None, None, 'GDDR6', 'https://www.intel.com/content/www/us/en/support/articles/000091109/graphics.html', {'notes': [LAPTOP_NOTE]}),
    ('rtx-3050-ti-laptop', 'GeForce RTX 3050 Ti Laptop GPU · 4 GB', 'gpu', 'NVIDIA', 'laptop', 'Ampere', 4, None, False, None, None, 'GDDR6', 'https://www.nvidia.com/en-us/geforce/laptops/30-series/', {'notes': [LAPTOP_NOTE]}),
    ('rtx-3070-ti-laptop', 'GeForce RTX 3070 Ti Laptop GPU · 8 GB', 'gpu', 'NVIDIA', 'laptop', 'Ampere', 8, None, False, None, None, 'GDDR6', 'https://www.nvidia.com/en-us/geforce/laptops/30-series/', {'notes': [LAPTOP_NOTE]}),
    ('rtx-3080-laptop-8', 'GeForce RTX 3080 Laptop GPU · 8 GB', 'gpu', 'NVIDIA', 'laptop', 'Ampere', 8, None, False, None, None, 'GDDR6', 'https://www.nvidia.com/en-us/geforce/laptops/30-series/', {'notes': [LAPTOP_NOTE]}),
    ('rtx-3080-ti-laptop', 'GeForce RTX 3080 Ti Laptop GPU · 16 GB', 'gpu', 'NVIDIA', 'laptop', 'Ampere', 16, None, False, None, None, 'GDDR6', 'https://www.nvidia.com/en-us/geforce/laptops/30-series/', {'notes': [LAPTOP_NOTE]}),
    ('rtx-3070-ti', 'GeForce RTX 3070 Ti · 8 GB', 'gpu', 'NVIDIA', 'desktop', 'Ampere', 8, None, False, None, None, 'GDDR6X', 'https://www.nvidia.com/en-us/geforce/graphics-cards/30-series/rtx-3070-3070ti/', {}),
    ('rtx-3080-ti', 'GeForce RTX 3080 Ti · 12 GB', 'gpu', 'NVIDIA', 'desktop', 'Ampere', 12, None, False, None, None, 'GDDR6X', 'https://www.nvidia.com/en-us/geforce/graphics-cards/30-series/rtx-3080-3080ti/', {}),
    ('rtx-4070-ti', 'GeForce RTX 4070 Ti · 12 GB', 'gpu', 'NVIDIA', 'desktop', 'Ada Lovelace', 12, None, False, None, None, 'GDDR6X', 'https://www.nvidia.com/en-us/geforce/graphics-cards/40-series/rtx-4070-family/', {}),
    ('rtx-4070-super', 'GeForce RTX 4070 SUPER · 12 GB', 'gpu', 'NVIDIA', 'desktop', 'Ada Lovelace', 12, None, False, None, None, 'GDDR6X', 'https://www.nvidia.com/en-us/geforce/graphics-cards/40-series/rtx-4070-family/', {}),
    ('rx-7600-xt', 'Radeon RX 7600 XT · 16 GB', 'gpu', 'AMD', 'desktop', 'RDNA 3', 16, None, False, 288, 'up-to', 'GDDR6', 'https://www.amd.com/en/products/graphics/desktops/radeon/7000-series/amd-radeon-rx-7600-xt.html', {}),
    ('rx-6600-xt', 'Radeon RX 6600 XT · 8 GB', 'gpu', 'AMD', 'desktop', 'RDNA 2', 8, None, False, 256, 'up-to', 'GDDR6', 'https://www.amd.com/en/products/graphics/desktops/radeon/6000-series/amd-radeon-rx-6600-xt.html', {}),
    ('rx-6950-xt', 'Radeon RX 6950 XT · 16 GB', 'gpu', 'AMD', 'desktop', 'RDNA 2', 16, None, False, 576, 'up-to', 'GDDR6', 'https://www.amd.com/en/products/graphics/desktops/radeon/6000-series/amd-radeon-rx-6950-xt.html', {}),
    ('rx-6650-xt', 'Radeon RX 6650 XT MECH 2X 8G · 8 GB', G, 'AMD', 'desktop', 'RDNA 2', 8, None, False, None, None, 'GDDR6',
     'https://www.msi.com/Graphics-Card/Radeon-RX-6650-XT-MECH-2X-8G/Specification', {}),
    ('rtx-2070-super', 'GeForce RTX 2070 SUPER VENTUS OC · 8 GB', G, 'NVIDIA', 'desktop', 'Turing', 8, None, False, None, None, 'GDDR6',
     'https://www.msi.com/Graphics-Card/GeForce-RTX-2070-SUPER-VENTUS-OC/Specification', {}),
    ('rtx-2060-super', 'GeForce RTX 2060 SUPER VENTUS OC · 8 GB', G, 'NVIDIA', 'desktop', 'Turing', 8, None, False, None, None, 'GDDR6',
     'https://www.msi.com/Graphics-Card/geforce-rtx-2060-super-ventus-oc/Specification', {}),
    ('core-i5-12450hx', 'Intel Core i5-12450HX', 'cpu', 'Intel', 'laptop', 'x86_64', None, None, False, None, None, None,
     'https://www.intel.com/content/www/us/en/products/sku/228794/intel-core-i512450hx-processor-12m-cache-up-to-4-40-ghz/specifications.html', {}),
    ('gtx-1650-super', 'GeForce GTX 1650 SUPER Ventus XS · 4 GB', G, 'NVIDIA', 'desktop', 'Turing', 4, None, False, None, None, 'GDDR6',
     'https://www.msi.com/Graphics-Card/GeForce-GTX-1650-SUPER-VENTUS-XS/Specification', {}),
    ('gtx-1660', 'GeForce GTX 1660 Ventus XS OC · 6 GB', G, 'NVIDIA', 'desktop', 'Turing', 6, None, False, None, None, 'GDDR5',
     'https://www.msi.com/Graphics-Card/GeForce-GTX-1660-VENTUS-XS-6G-OC/Specification', {}),
    ('rtx-3050-6', 'GeForce RTX 3050 · 6 GB', G, 'NVIDIA', 'desktop', 'Ampere', 6, None, False, None, None, 'GDDR6', NV_30 + 'rtx-3050/', {}),
    ('rtx-5050', 'GeForce RTX 5050 · 8 GB', G, 'NVIDIA', 'desktop', 'Blackwell', 8, None, False, 320, None, 'GDDR6', NV_DESK, {}),
    ('rx-6400', 'Radeon RX 6400 · 4 GB', G, 'AMD', 'desktop', 'RDNA 2', 4, None, False, 128, 'up-to', 'GDDR6', 'https://www.amd.com/en/products/graphics/desktops/radeon/6000-series/amd-radeon-rx-6400.html', {}),
    ('rx-6500-xt-8', 'Radeon RX 6500 XT · 8 GB', G, 'AMD', 'desktop', 'RDNA 2', 8, None, False, 144, 'up-to', 'GDDR6', 'https://www.amd.com/en/products/graphics/desktops/radeon/6000-series/amd-radeon-rx-6500-xt.html', {'notes': ['This profile uses the published maximum capacity. Confirm installed VRAM before selection.']}),
    # NVIDIA GeForce desktop
    ('gtx-1060-6', 'GeForce GTX 1060 · 6 GB', G, 'NVIDIA', 'desktop', 'Pascal', 6, None, False, 192, None, 'GDDR5', 'https://www.nvidia.com/en-us/geforce/products/10series/geforce-gtx-1060/', {}),
    ('gtx-1070', 'GeForce GTX 1070 · 8 GB', G, 'NVIDIA', 'desktop', 'Pascal', 8, None, False, 256, None, 'GDDR5', 'https://www.nvidia.com/en-us/geforce/products/10series/geforce-gtx-1070/', {}),
    ('gtx-1080', 'GeForce GTX 1080 · 8 GB', G, 'NVIDIA', 'desktop', 'Pascal', 8, None, False, 320, None, 'GDDR5X', 'https://www.nvidia.com/en-us/geforce/products/10series/geforce-gtx-1080/', {}),
    ('gtx-1080-ti', 'GeForce GTX 1080 Ti · 11 GB', G, 'NVIDIA', 'desktop', 'Pascal', 11, None, False, 484, None, 'GDDR5X', 'https://www.nvidia.com/en-us/geforce/products/10series/geforce-gtx-1080-ti/', {}),
    ('gtx-1650', 'GeForce GTX 1650 · 4 GB', G, 'NVIDIA', 'desktop', 'Turing', 4, None, False, None, None, 'GDDR5/GDDR6', NV_16, {'notes': ['GDDR5 and GDDR6 board variants have different bandwidth; bandwidth is left unknown.']}),
    ('gtx-1660-super', 'GeForce GTX 1660 SUPER · 6 GB', G, 'NVIDIA', 'desktop', 'Turing', 6, None, False, 336, None, 'GDDR6', NV_16, {}),
    ('gtx-1660-ti', 'GeForce GTX 1660 Ti · 6 GB', G, 'NVIDIA', 'desktop', 'Turing', 6, None, False, 288, None, 'GDDR6', NV_16, {}),
    ('rtx-2060', 'GeForce RTX 2060 · 6 GB', G, 'NVIDIA', 'desktop', 'Turing', 6, None, False, 336, None, 'GDDR6', NV_DESK, {}),
    ('rtx-2070', 'GeForce RTX 2070 · 8 GB', G, 'NVIDIA', 'desktop', 'Turing', 8, None, False, 448, None, 'GDDR6', NV_DESK, {}),
    ('rtx-2080', 'GeForce RTX 2080 · 8 GB', G, 'NVIDIA', 'desktop', 'Turing', 8, None, False, 448, None, 'GDDR6', NV_DESK, {}),
    ('rtx-2080-ti', 'GeForce RTX 2080 Ti · 11 GB', G, 'NVIDIA', 'desktop', 'Turing', 11, None, False, 616, None, 'GDDR6', NV_DESK, {}),
    ('rtx-3050-8', 'GeForce RTX 3050 · 8 GB', G, 'NVIDIA', 'desktop', 'Ampere', 8, None, False, 224, None, 'GDDR6', NV_30 + 'rtx-3050/', {}),
    ('rtx-3060-ti', 'GeForce RTX 3060 Ti · 8 GB', G, 'NVIDIA', 'desktop', 'Ampere', 8, None, False, 448, None, 'GDDR6/GDDR6X', NV_30 + 'rtx-3060-3060ti/', {}),
    ('rtx-3070', 'GeForce RTX 3070 · 8 GB', G, 'NVIDIA', 'desktop', 'Ampere', 8, None, False, 448, None, 'GDDR6', NV_30 + 'rtx-3070-3070ti/', {}),
    ('rtx-3080-10', 'GeForce RTX 3080 · 10 GB', G, 'NVIDIA', 'desktop', 'Ampere', 10, None, False, 760, None, 'GDDR6X', NV_30 + 'rtx-3080-3080ti/', {}),
    ('rtx-3080-12', 'GeForce RTX 3080 · 12 GB', G, 'NVIDIA', 'desktop', 'Ampere', 12, None, False, 912, None, 'GDDR6X', NV_30 + 'rtx-3080-3080ti/', {}),
    ('rtx-3090', 'GeForce RTX 3090 · 24 GB', G, 'NVIDIA', 'desktop', 'Ampere', 24, None, False, 936, None, 'GDDR6X', NV_30 + 'rtx-3090-3090ti/', {}),
    ('rtx-3090-ti', 'GeForce RTX 3090 Ti · 24 GB', G, 'NVIDIA', 'desktop', 'Ampere', 24, None, False, 1008, None, 'GDDR6X', NV_30 + 'rtx-3090-3090ti/', {}),
    ('rtx-4060', 'GeForce RTX 4060 · 8 GB', G, 'NVIDIA', 'desktop', 'Ada Lovelace', 8, None, False, 272, None, 'GDDR6', NV_40 + 'rtx-4060-4060ti/', {}),
    ('rtx-4060-ti-8', 'GeForce RTX 4060 Ti · 8 GB', G, 'NVIDIA', 'desktop', 'Ada Lovelace', 8, None, False, 288, None, 'GDDR6', NV_40 + 'rtx-4060-4060ti/', {}),
    ('rtx-4060-ti-16', 'GeForce RTX 4060 Ti · 16 GB', G, 'NVIDIA', 'desktop', 'Ada Lovelace', 16, None, False, 288, None, 'GDDR6', NV_40 + 'rtx-4060-4060ti/', {}),
    ('rtx-4070', 'GeForce RTX 4070 · 12 GB', G, 'NVIDIA', 'desktop', 'Ada Lovelace', 12, None, False, 504, None, 'GDDR6X', NV_40 + 'rtx-4070-family/', {}),
    ('rtx-4070-ti-super', 'GeForce RTX 4070 Ti SUPER · 16 GB', G, 'NVIDIA', 'desktop', 'Ada Lovelace', 16, None, False, 672, None, 'GDDR6X', NV_40 + 'rtx-4070-family/', {}),
    ('rtx-4080', 'GeForce RTX 4080 · 16 GB', G, 'NVIDIA', 'desktop', 'Ada Lovelace', 16, None, False, 717, 'approximately', 'GDDR6X', NV_40 + 'rtx-4080-family/', {}),
    ('rtx-4080-super', 'GeForce RTX 4080 SUPER · 16 GB', G, 'NVIDIA', 'desktop', 'Ada Lovelace', 16, None, False, 736, None, 'GDDR6X', NV_40 + 'rtx-4080-family/', {}),
    ('rtx-5060', 'GeForce RTX 5060 · 8 GB', G, 'NVIDIA', 'desktop', 'Blackwell', 8, None, False, 448, None, 'GDDR7', NV_DESK, {}),
    ('rtx-5060-ti-8', 'GeForce RTX 5060 Ti · 8 GB', G, 'NVIDIA', 'desktop', 'Blackwell', 8, None, False, 448, None, 'GDDR7', NV_DESK, {}),
    ('rtx-5060-ti-16', 'GeForce RTX 5060 Ti · 16 GB', G, 'NVIDIA', 'desktop', 'Blackwell', 16, None, False, 448, None, 'GDDR7', NV_DESK, {}),
    ('rtx-5070', 'GeForce RTX 5070 · 12 GB', G, 'NVIDIA', 'desktop', 'Blackwell', 12, None, False, 672, None, 'GDDR7', NV_DESK, {}),
    ('rtx-5070-ti', 'GeForce RTX 5070 Ti · 16 GB', G, 'NVIDIA', 'desktop', 'Blackwell', 16, None, False, 896, None, 'GDDR7', NV_DESK, {}),
    ('rtx-5080', 'GeForce RTX 5080 · 16 GB', G, 'NVIDIA', 'desktop', 'Blackwell', 16, None, False, 960, None, 'GDDR7', NV_DESK, {}),
    # NVIDIA laptop GPUs: capacity only
    ('gtx-1650-laptop', 'GeForce GTX 1650 Laptop GPU · 4 GB', G, 'NVIDIA', 'laptop', 'Turing', 4, None, False, None, None, None, 'https://www.nvidia.com/en-us/geforce/gaming-laptops/gtx-1650/', {'notes': [LAPTOP_NOTE]}),
    ('rtx-2060-laptop', 'GeForce RTX 2060 Laptop GPU · 6 GB', G, 'NVIDIA', 'laptop', 'Turing', 6, None, False, None, None, 'GDDR6', NV_LAP, {'notes': [LAPTOP_NOTE]}),
    ('rtx-3050-laptop-4', 'GeForce RTX 3050 Laptop GPU · 4 GB', G, 'NVIDIA', 'laptop', 'Ampere', 4, None, False, None, None, 'GDDR6', 'https://www.nvidia.com/en-us/geforce/laptops/30-series/', {'notes': [LAPTOP_NOTE]}),
    ('rtx-3050-laptop-6', 'GeForce RTX 3050 Laptop GPU · 6 GB', G, 'NVIDIA', 'laptop', 'Ampere', 6, None, False, None, None, 'GDDR6', 'https://www.nvidia.com/en-us/geforce/laptops/30-series/', {'notes': [LAPTOP_NOTE, 'A 6 GB configuration was added after launch; confirm the installed capacity in your system information.']}),
    ('rtx-3060-laptop', 'GeForce RTX 3060 Laptop GPU · 6 GB', G, 'NVIDIA', 'laptop', 'Ampere', 6, None, False, None, None, 'GDDR6', 'https://www.nvidia.com/en-us/geforce/laptops/30-series/', {'notes': [LAPTOP_NOTE]}),
    ('rtx-3070-laptop', 'GeForce RTX 3070 Laptop GPU · 8 GB', G, 'NVIDIA', 'laptop', 'Ampere', 8, None, False, None, None, 'GDDR6', 'https://www.nvidia.com/en-us/geforce/laptops/30-series/', {'notes': [LAPTOP_NOTE]}),
    ('rtx-3080-laptop-16', 'GeForce RTX 3080 Laptop GPU · 16 GB', G, 'NVIDIA', 'laptop', 'Ampere', 16, None, False, None, None, 'GDDR6', 'https://www.nvidia.com/en-us/geforce/laptops/30-series/', {'notes': [LAPTOP_NOTE, '8 GB and 16 GB configurations share this name.']}),
    ('rtx-5050-laptop', 'GeForce RTX 5050 Laptop GPU · 8 GB', G, 'NVIDIA', 'laptop', 'Blackwell', 8, None, False, None, None, 'GDDR7', NV_LAP, {'notes': [LAPTOP_NOTE]}),
    ('rtx-5060-laptop', 'GeForce RTX 5060 Laptop GPU · 8 GB', G, 'NVIDIA', 'laptop', 'Blackwell', 8, None, False, None, None, 'GDDR7', NV_LAP, {'notes': [LAPTOP_NOTE]}),
    ('rtx-5070-laptop', 'GeForce RTX 5070 Laptop GPU · 8 GB', G, 'NVIDIA', 'laptop', 'Blackwell', 8, None, False, None, None, 'GDDR7', NV_LAP, {'notes': [LAPTOP_NOTE]}),
    ('rtx-5070-ti-laptop', 'GeForce RTX 5070 Ti Laptop GPU · 12 GB', G, 'NVIDIA', 'laptop', 'Blackwell', 12, None, False, None, None, 'GDDR7', NV_LAP, {'notes': [LAPTOP_NOTE]}),
    ('rtx-5080-laptop', 'GeForce RTX 5080 Laptop GPU · 16 GB', G, 'NVIDIA', 'laptop', 'Blackwell', 16, None, False, None, None, 'GDDR7', NV_LAP, {'notes': [LAPTOP_NOTE]}),
    ('rtx-5090-laptop', 'GeForce RTX 5090 Laptop GPU · 24 GB', G, 'NVIDIA', 'laptop', 'Blackwell', 24, None, False, None, None, 'GDDR7', NV_LAP, {'notes': [LAPTOP_NOTE]}),
    # NVIDIA professional, data-centre and embedded
    ('rtx-a4000', 'NVIDIA RTX A4000 · 16 GB', G, 'NVIDIA', 'workstation', 'Ampere', 16, None, False, 448, None, 'GDDR6 ECC', 'https://www.nvidia.com/en-us/design-visualization/rtx-a4000/', {}),
    ('rtx-a5000', 'NVIDIA RTX A5000 · 24 GB', G, 'NVIDIA', 'workstation', 'Ampere', 24, None, False, 768, None, 'GDDR6 ECC', 'https://www.nvidia.com/en-us/design-visualization/rtx-a5000/', {}),
    ('rtx-4000-ada', 'NVIDIA RTX 4000 Ada Generation · 20 GB', G, 'NVIDIA', 'workstation', 'Ada Lovelace', 20, None, False, 360, None, 'GDDR6 ECC', 'https://www.nvidia.com/en-us/design-visualization/rtx-4000/', {}),
    ('rtx-6000-ada', 'NVIDIA RTX 6000 Ada Generation · 48 GB', G, 'NVIDIA', 'workstation', 'Ada Lovelace', 48, None, False, 960, None, 'GDDR6 ECC', 'https://www.nvidia.com/en-us/design-visualization/rtx-6000/', {}),
    ('rtx-pro-6000-blackwell', 'NVIDIA RTX PRO 6000 Blackwell · 96 GB', G, 'NVIDIA', 'workstation', 'Blackwell', 96, None, False, 1792, None, 'GDDR7 ECC', 'https://www.nvidia.com/en-us/products/workstations/professional-desktop-gpus/rtx-pro-6000/', {}),
    ('t4', 'NVIDIA T4 · 16 GB', G, 'NVIDIA', 'datacenter', 'Turing', 16, None, False, 320, 'up-to', 'GDDR6', 'https://www.nvidia.com/en-us/data-center/tesla-t4/', {}),
    ('l4', 'NVIDIA L4 · 24 GB', G, 'NVIDIA', 'datacenter', 'Ada Lovelace', 24, None, False, 300, None, 'GDDR6', 'https://www.nvidia.com/en-us/data-center/l4/', {}),
    ('a10', 'NVIDIA A10 · 24 GB', G, 'NVIDIA', 'datacenter', 'Ampere', 24, None, False, 600, None, 'GDDR6', 'https://www.nvidia.com/en-us/data-center/products/a10-gpu/', {}),
    ('l40s', 'NVIDIA L40S · 48 GB', G, 'NVIDIA', 'datacenter', 'Ada Lovelace', 48, None, False, 864, None, 'GDDR6 ECC', 'https://www.nvidia.com/en-us/data-center/l40s/', {}),
    ('a100-40-pcie', 'NVIDIA A100 PCIe · 40 GB', G, 'NVIDIA', 'datacenter', 'Ampere', 40, None, False, 1555, None, 'HBM2', 'https://www.nvidia.com/en-us/data-center/a100/', {}),
    ('a100-80-sxm', 'NVIDIA A100 SXM · 80 GB', G, 'NVIDIA', 'datacenter', 'Ampere', 80, None, False, 2039, None, 'HBM2e', 'https://www.nvidia.com/en-us/data-center/a100/', {}),
    ('h100-pcie', 'NVIDIA H100 PCIe · 80 GB', G, 'NVIDIA', 'datacenter', 'Hopper', 80, None, False, 2000, None, 'HBM2e', 'https://www.nvidia.com/en-us/data-center/h100/', {}),
    ('dgx-spark', 'NVIDIA DGX Spark (GB10) · 128 GB unified', 'device', 'NVIDIA', 'unified', 'arm64', None, 128, True, 273, None, 'LPDDR5x', 'https://www.nvidia.com/en-us/products/workstations/dgx-spark/', {'notes': ['Coherent unified CPU+GPU memory. The estimator assesses it through the CPU path unless a validated unified CUDA budget is documented.']}),
    ('jetson-orin-nano-super', 'NVIDIA Jetson Orin Nano Super · 8 GB', 'device', 'NVIDIA', 'embedded', 'arm64', None, 8, True, 102, None, 'LPDDR5', 'https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/nano-super-developer-kit/', {}),
    ('jetson-agx-orin-64', 'NVIDIA Jetson AGX Orin · 64 GB', 'device', 'NVIDIA', 'embedded', 'arm64', None, 64, True, 204.8, None, 'LPDDR5', 'https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/', {}),
    # AMD Radeon desktop, laptop, pro and Instinct
    ('rx-5700-xt', 'Radeon RX 5700 XT · 8 GB', G, 'AMD', 'desktop', 'RDNA', 8, None, False, 448, 'up-to', 'GDDR6', 'https://www.amd.com/en/products/graphics/desktops/radeon/5000-series/amd-radeon-rx-5700xt.html', {}),
    ('rx-6600', 'Radeon RX 6600 · 8 GB', G, 'AMD', 'desktop', 'RDNA 2', 8, None, False, 224, 'up-to', 'GDDR6', 'https://www.amd.com/en/products/graphics/desktops/radeon/6000-series/amd-radeon-rx-6600.html', {}),
    ('rx-6700-xt', 'Radeon RX 6700 XT · 12 GB', G, 'AMD', 'desktop', 'RDNA 2', 12, None, False, 384, 'up-to', 'GDDR6', 'https://www.amd.com/en/products/graphics/desktops/radeon/6000-series/amd-radeon-rx-6700-xt.html', {}),
    ('rx-6800-xt', 'Radeon RX 6800 XT · 16 GB', G, 'AMD', 'desktop', 'RDNA 2', 16, None, False, 512, 'up-to', 'GDDR6', 'https://www.amd.com/en/products/graphics/desktops/radeon/6000-series/amd-radeon-rx-6800-xt.html', {}),
    ('rx-7600', 'Radeon RX 7600 · 8 GB', G, 'AMD', 'desktop', 'RDNA 3', 8, None, False, 288, 'up-to', 'GDDR6', 'https://www.amd.com/en/products/graphics/desktops/radeon/7000-series/amd-radeon-rx-7600.html', {}),
    ('rx-7700-xt', 'Radeon RX 7700 XT · 12 GB', G, 'AMD', 'desktop', 'RDNA 3', 12, None, False, 432, 'up-to', 'GDDR6', 'https://www.amd.com/en/products/graphics/desktops/radeon/7000-series/amd-radeon-rx-7700-xt.html', {}),
    ('rx-7800-xt', 'Radeon RX 7800 XT · 16 GB', G, 'AMD', 'desktop', 'RDNA 3', 16, None, False, 624, 'up-to', 'GDDR6', 'https://www.amd.com/en/products/graphics/desktops/radeon/7000-series/amd-radeon-rx-7800-xt.html', {}),
    ('rx-7900-xt', 'Radeon RX 7900 XT · 20 GB', G, 'AMD', 'desktop', 'RDNA 3', 20, None, False, 800, 'up-to', 'GDDR6', 'https://www.amd.com/en/products/graphics/desktops/radeon/7000-series/amd-radeon-rx-7900xt.html', {}),
    ('rx-9060-xt-16', 'Radeon RX 9060 XT · 16 GB', G, 'AMD', 'desktop', 'RDNA 4', 16, None, False, None, None, 'GDDR6', 'https://www.amd.com/en/products/graphics/desktops/radeon/9000-series/amd-radeon-rx-9060xt.html', {'notes': ['8 GB and 16 GB boards share this name.']}),
    ('rx-9070', 'Radeon RX 9070 · 16 GB', G, 'AMD', 'desktop', 'RDNA 4', 16, None, False, 640, 'up-to', 'GDDR6', 'https://www.amd.com/en/products/graphics/desktops/radeon/9000-series/amd-radeon-rx-9070.html', {}),
    ('rx-9070-xt', 'Radeon RX 9070 XT · 16 GB', G, 'AMD', 'desktop', 'RDNA 4', 16, None, False, 640, 'up-to', 'GDDR6', 'https://www.amd.com/en/products/graphics/desktops/radeon/9000-series/amd-radeon-rx-9070xt.html', {}),
    ('radeon-pro-w7800', 'Radeon PRO W7800 · 32 GB', G, 'AMD', 'workstation', 'RDNA 3', 32, None, False, 576, 'up-to', 'GDDR6 ECC', 'https://www.amd.com/en/products/graphics/workstations/radeon-pro/w7800.html', {}),
    ('mi250x', 'AMD Instinct MI250X · 128 GB', G, 'AMD', 'datacenter', 'CDNA 2', 128, None, False, 3277, 'approximately', 'HBM2e', 'https://www.amd.com/en/products/accelerators/instinct/mi200/mi250x.html', {'notes': ['Two graphics compute dies; runtimes may expose them as two devices.']}),
    ('mi325x', 'AMD Instinct MI325X · 256 GB', G, 'AMD', 'datacenter', 'CDNA 3', 256, None, False, 6000, None, 'HBM3E', 'https://www.amd.com/en/products/accelerators/instinct/mi300/mi325x.html', {}),
    ('mi355x', 'AMD Instinct MI355X · 288 GB', G, 'AMD', 'datacenter', 'CDNA 4', 288, None, False, 8000, None, 'HBM3E', 'https://www.amd.com/en/products/accelerators/instinct/mi350/mi355x.html', {}),
    ('ryzen-ai-max-plus-395-128', 'AMD Ryzen AI Max+ 395 · 128 GB unified', 'device', 'AMD', 'unified', 'x86_64', None, 128, True, None, None, 'LPDDR5x', 'https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-max-plus-395.html', {'notes': ['Integrated Radeon 8060S shares system memory. The GPU-visible allocation depends on firmware and driver settings; the estimator does not assume a unified GPU budget for this platform.']}),
    ('ryzen-ai-9-hx-370', 'AMD Ryzen AI 9 HX 370', 'cpu', 'AMD', 'laptop', 'x86_64', None, None, False, None, None, None, 'https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-9-hx-370.html', {'notes': ['Includes an integrated NPU and Radeon 890M graphics; LLM runtime support for the NPU is vendor-specific and is not assumed.']}),
    ('ryzen-9-7950x', 'AMD Ryzen 9 7950X', 'cpu', 'AMD', 'desktop', 'x86_64', None, None, False, None, None, None, 'https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-9-7950x.html', {}),
    ('ryzen-7-9700x', 'AMD Ryzen 7 9700X', 'cpu', 'AMD', 'desktop', 'x86_64', None, None, False, None, None, None, 'https://www.amd.com/en/products/processors/desktops/ryzen/9000-series/amd-ryzen-7-9700x.html', {}),
    # Intel
    ('arc-a380', 'Intel Arc A380 · 6 GB', G, 'Intel', 'desktop', 'Xe-HPG (Alchemist)', 6, None, False, 186, None, 'GDDR6', 'https://www.intel.com/content/www/us/en/products/sku/227959/intel-arc-a380-graphics/specifications.html', {}),
    ('arc-a750', 'Intel Arc A750 · 8 GB', G, 'Intel', 'desktop', 'Xe-HPG (Alchemist)', 8, None, False, 512, None, 'GDDR6', 'https://www.intel.com/content/www/us/en/products/sku/227954/intel-arc-a750-graphics/specifications.html', {}),
    ('arc-b570', 'Intel Arc B570 · 10 GB', G, 'Intel', 'desktop', 'Xe2-HPG (Battlemage)', 10, None, False, 380, None, 'GDDR6', 'https://www.intel.com/content/www/us/en/products/sku/241676/intel-arc-b570-graphics/specifications.html', {}),
    ('arc-b580', 'Intel Arc B580 · 12 GB', G, 'Intel', 'desktop', 'Xe2-HPG (Battlemage)', 12, None, False, 456, None, 'GDDR6', 'https://www.intel.com/content/www/us/en/products/sku/241598/intel-arc-b580-graphics/specifications.html', {}),
    ('gaudi-3', 'Intel Gaudi 3 · 128 GB', G, 'Intel', 'datacenter', 'Gaudi 3', 128, None, False, 3700, None, 'HBM2e', 'https://www.intel.com/content/www/us/en/products/details/processors/ai-accelerators/gaudi.html', {'notes': ['Requires the Intel Gaudi software stack; general GGUF runtimes do not target this accelerator.']}),
    ('core-i5-12400', 'Intel Core i5-12400', 'cpu', 'Intel', 'desktop', 'x86_64', None, None, False, None, None, None, 'https://www.intel.com/content/www/us/en/products/sku/134586/intel-core-i512400-processor-18m-cache-up-to-4-40-ghz/specifications.html', {}),
    ('core-ultra-7-155h', 'Intel Core Ultra 7 155H', 'cpu', 'Intel', 'laptop', 'x86_64', None, None, False, None, None, None, 'https://www.intel.com/content/www/us/en/products/sku/236847/intel-core-ultra-7-processor-155h-24m-cache-up-to-4-80-ghz/specifications.html', {'notes': ['Includes Intel Arc integrated graphics and an NPU; OpenVINO documents NPU execution, but model-specific LLM support must be confirmed.']}),
    ('core-ultra-7-258v-32', 'Intel Core Ultra 7 258V · 32 GB on-package', 'device', 'Intel', 'laptop', 'x86_64', None, 32, False, None, None, 'LPDDR5X', 'https://www.intel.com/content/www/us/en/products/sku/240957/intel-core-ultra-7-processor-258v-12m-cache-up-to-4-80-ghz/specifications.html', {'notes': ['Memory is on-package and not upgradeable. Integrated Arc 140V graphics share system memory.']}),
    ('core-ultra-9-285k', 'Intel Core Ultra 9 285K', 'cpu', 'Intel', 'desktop', 'x86_64', None, None, False, None, None, None, 'https://www.intel.com/content/www/us/en/products/sku/241060/intel-core-ultra-9-processor-285k-36m-cache-up-to-5-70-ghz/specifications.html', {}),
    # Qualcomm and mobile
    ('snapdragon-x-elite-32', 'Snapdragon X Elite · 32 GB', 'device', 'Qualcomm', 'laptop', 'arm64', None, 32, False, 135, None, 'LPDDR5x', 'https://www.qualcomm.com/laptops/products/snapdragon-x-elite', {'notes': ['Memory capacity is chosen by the laptop manufacturer. The Hexagon NPU is reachable through vendor runtimes (ONNX Runtime QNN); general GGUF runtimes use the CPU.']}),
    ('snapdragon-8-elite', 'Snapdragon 8 Elite (mobile)', 'device', 'Qualcomm', 'mobile', 'arm64', None, None, False, None, None, None, 'https://www.qualcomm.com/smartphones/products/8-series/snapdragon-8-elite-mobile-platform', {'notes': ['Phone RAM varies by handset; enter the installed memory. Mobile operating systems limit per-app memory below installed RAM.']}),
]

APPLE = [
    # (chip, generation newsroom URL, bandwidth or None, qualifier, configurations)
    ('M1', 'https://www.apple.com/newsroom/2020/11/apple-unleashes-m1/', None, None, [8, 16]),
    ('M1 Pro', 'https://www.apple.com/newsroom/2021/10/introducing-m1-pro-and-m1-max-the-most-powerful-chips-apple-has-ever-built/', 200, 'up-to', [16, 32]),
    ('M1 Max', 'https://www.apple.com/newsroom/2021/10/introducing-m1-pro-and-m1-max-the-most-powerful-chips-apple-has-ever-built/', 400, 'up-to', [32]),
    ('M1 Ultra', 'https://www.apple.com/newsroom/2022/03/apple-unveils-m1-ultra-the-worlds-most-powerful-chip-for-a-personal-computer/', 800, None, [64, 128]),
    ('M2', 'https://www.apple.com/newsroom/2022/06/apple-unveils-m2-with-breakthrough-performance-and-capabilities/', 100, None, [8, 16, 24]),
    ('M2 Pro', 'https://www.apple.com/newsroom/2023/01/apple-unveils-m2-pro-and-m2-max-next-generation-chips-for-next-level-workflows/', 200, None, [16, 32]),
    ('M2 Max', 'https://www.apple.com/newsroom/2023/01/apple-unveils-m2-pro-and-m2-max-next-generation-chips-for-next-level-workflows/', 400, None, [32, 64, 96]),
    ('M2 Ultra', 'https://www.apple.com/newsroom/2023/06/apple-introduces-m2-ultra/', 800, None, [64, 128, 192]),
    ('M3', 'https://www.apple.com/newsroom/2023/10/apple-unveils-m3-m3-pro-and-m3-max-the-most-advanced-chips-for-a-personal-computer/', None, None, [8, 16, 24]),
    ('M3 Pro', 'https://www.apple.com/newsroom/2023/10/apple-unveils-m3-m3-pro-and-m3-max-the-most-advanced-chips-for-a-personal-computer/', None, None, [18, 36]),
    ('M3 Max', 'https://www.apple.com/newsroom/2023/10/apple-unveils-m3-m3-pro-and-m3-max-the-most-advanced-chips-for-a-personal-computer/', None, None, [36, 48, 64, 128]),
    ('M3 Ultra', 'https://www.apple.com/newsroom/2025/03/apple-reveals-m3-ultra-taking-apple-silicon-to-a-new-extreme/', 800, 'more-than', [96, 256, 512]),
    ('M4', 'https://www.apple.com/newsroom/2024/05/apple-introduces-m4-chip/', 120, None, [16, 24, 32]),
    ('M4 Pro', 'https://www.apple.com/newsroom/2024/10/apple-introduces-m4-pro-and-m4-max/', 273, None, [24, 48, 64]),
    ('M4 Max', 'https://www.apple.com/newsroom/2024/10/apple-introduces-m4-pro-and-m4-max/', 546, 'up-to', [36, 48, 64]),
    ('M5 Pro', 'https://support.apple.com/en-us/148301', 307, None, [24, 48, 64]),
    ('M5 Max', 'https://support.apple.com/en-us/148301', None, None, [48, 64, 128]),
    ('M5', 'https://www.apple.com/newsroom/2025/10/apple-unleashes-m5-the-next-big-leap-in-ai-performance-for-apple-silicon/', 153, None, [16, 24, 32]),
]
APPLE_NOTE = ('Unified memory is shared by the CPU, GPU and operating system; RAM and VRAM are not added. '
              'Bandwidth is the chip family upper bound, not measured inference throughput.')

CLOUD = [
    *[(f'aws-g5-{size}xlarge', f'AWS g5.{size}xlarge - 1x A10G', 'AWS', None, 1, 24, ram,
       'https://aws.amazon.com/ec2/instance-types/g5/')
      for size, ram in [(2, 32), (4, 64), (8, 128), (16, 256)]],
    *[(f'aws-g4dn-{size}xlarge', f'AWS g4dn.{size}xlarge - 1x T4', 'AWS', 't4', 1, 16, ram,
       'https://aws.amazon.com/ec2/instance-types/g4/')
      for size, ram in [(2, 32), (4, 64), (8, 128), (16, 256)]],
    *[(f'aws-g6-{size}xlarge', f'AWS g6.{size}xlarge - 1x L4', 'AWS', 'l4', 1, 24, ram,
       'https://aws.amazon.com/ec2/instance-types/g6/')
      for size, ram in [(2, 32), (4, 64), (8, 128), (16, 256)]],
    # (id, name, provider, gpu id, gpu count, per-GPU GB, instance RAM GiB, source)
    ('aws-g4dn-xlarge', 'AWS g4dn.xlarge · 1× T4', 'AWS', 't4', 1, 16, 16, 'https://aws.amazon.com/ec2/instance-types/g4/'),
    ('aws-g5-xlarge', 'AWS g5.xlarge · 1× A10G', 'AWS', None, 1, 24, 16, 'https://aws.amazon.com/ec2/instance-types/g5/'),
    ('aws-g6-xlarge', 'AWS g6.xlarge · 1× L4', 'AWS', 'l4', 1, 24, 16, 'https://aws.amazon.com/ec2/instance-types/g6/'),
    ('aws-p5-48xlarge', 'AWS p5.48xlarge · 8× H100', 'AWS', 'h100-sxm', 8, 80, 2048, 'https://aws.amazon.com/ec2/instance-types/p5/'),
    ('gcp-g2-standard-8', 'Google Cloud g2-standard-8 · 1× L4', 'Google Cloud', 'l4', 1, 24, 32, 'https://cloud.google.com/compute/docs/gpus'),
    ('gcp-a2-highgpu-1g', 'Google Cloud a2-highgpu-1g · 1× A100 40 GB', 'Google Cloud', 'a100-40-pcie', 1, 40, 85, 'https://cloud.google.com/compute/docs/gpus'),
]

CPU_ISA = {
    'core-i5-12450hx': ['AVX2'],
    # Instruction-set facts are only published on vendor specification pages; unconfirmed values stay unknown.
    'ryzen-9-7950x': ['AVX2', 'AVX-512'], 'ryzen-7-9700x': ['AVX2', 'AVX-512'], 'ryzen-ai-9-hx-370': ['AVX2', 'AVX-512'],
    'core-i5-12400': ['AVX2'], 'core-ultra-7-155h': ['AVX2'], 'core-ultra-9-285k': ['AVX2'],
}


def fact(value, source, unit=None, qualifier=None):
    out = {'value': value, 'provenance': 'publisher-reported' if value is not None else 'unknown',
           'source': source if value is not None else None}
    if unit:
        out.update(unit=unit, qualifier=qualifier if value is not None else None)
    return out


def page_text(url, refresh=False):
    key = hashlib.sha256(url.encode()).hexdigest()[:24]
    path = ROOT / '.cache/hardware' / f'{key}.json'
    if path.exists() and not refresh:
        return json.loads(path.read_text())
    try:
        request = Request(url, headers={'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AbliteratedForge/0.2 hardware-source-check',
                                        'Accept': 'text/html', 'Accept-Language': 'en-US'})
        with urlopen(request, timeout=30) as response:
            body = response.read(8 * 1024 * 1024).decode('utf-8', errors='replace')
            status = response.status
    except HTTPError as exc:
        body, status = '', exc.code
    except (URLError, TimeoutError) as exc:
        body, status = '', str(exc)
    text = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', body)))
    # Many specification pages hold their values in embedded JSON, so keep raw text too.
    text = re.sub(r'\s+', ' ', text + ' ' + body)
    text = re.sub(r'(?<=\d),(?=\d{3})', '', text)
    result = {'status': status, 'text': text}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result))
    time.sleep(0.4)
    return result


def number(value):
    return f'{value:g}'.replace('.', r'\.')


def mentions(text, value, units):
    if value is None:
        return None
    pattern = rf'(?<![\d.]){number(value)}\s?(?:{units})'
    if units.startswith('GB/s') and value >= 1000:
        pattern += rf'|(?<![\d.]){number(round(value / 1000, 2))}\s?TB/s'
    return bool(re.search(pattern, text, re.I))


def record(ident, name, kind, maker, variant, arch, vram, ram, unified, bandwidth, qualifier, memory, source, extra, page, today):
    checks = {}
    text = page['text']
    if vram is not None:
        checks['vram_gib'] = mentions(text, vram, r'GB|GiB')
    if ram is not None:
        checks['ram_gib'] = mentions(text, ram, r'GB|GiB')
    if bandwidth is not None:
        checks['bandwidth_gbps'] = mentions(text, bandwidth, r'GB/s|GB/sec|GBps|GB per second')
        if not checks['bandwidth_gbps']:
            bandwidth = None  # unconfirmed throughput is not published as fact
    isa = CPU_ISA.get(ident)
    if isa:
        checks['instruction_sets'] = all(re.search(re.escape(i), text, re.I) for i in isa)
        if not checks['instruction_sets']:
            isa = None
    is_arch_label = kind == 'gpu'
    notes = [NOMINAL] + extra.get('notes', [])
    unconfirmed = [k for k, ok in checks.items() if ok is False and k in ('vram_gib', 'ram_gib')]
    if unconfirmed:
        notes.append('Capacity not machine-confirmed in the cited page text (client-rendered or blocked); flagged for manual source review.')
    out = {
        'id': ident, 'name': name, 'kind': kind, 'manufacturer': maker,
        'architecture': fact(arch, source), 'ram_gib': fact(ram, source), 'vram_gib': fact(vram, source),
        'unified_memory': unified, 'variant': variant,
        'bandwidth_gbps': fact(bandwidth, source, 'GB/s', qualifier),
        'instruction_sets': fact(isa, source), 'backend_support': fact(None, None),
        'memory_type': memory, 'source': source, 'checked_at': today,
        'source_check': {'http_status': page['status'], 'confirmed': sorted(k for k, ok in checks.items() if ok),
                         'unconfirmed': sorted(k for k, ok in checks.items() if ok is False),
                         'manual_review_required': bool(unconfirmed)},
        'notes': notes,
    }
    if is_arch_label and arch in ('x86_64', 'arm64'):
        out['architecture'] = fact(None, None)
    for key in ('gpu_count', 'gpu_id', 'provider'):
        if key in extra:
            out[key] = extra[key]
    return out


def rows():
    out = list(SEED)
    for chip, url, bandwidth, qualifier, sizes in APPLE:
        for size in sizes:
            slug = chip.lower().replace(' ', '-')
            out.append((f'{slug}-{size}', f'Apple {chip} · {size} GB unified', 'device', 'Apple', 'unified', 'arm64',
                        None, size, True, bandwidth, qualifier, 'Unified LPDDR', url, {'notes': [APPLE_NOTE]}))
    for ident, name, provider, gpu, count, per_gpu, ram, url in CLOUD:
        notes = [f'{count} separate GPU memory pools; VRAM is not pooled unless the runtime splits the model across devices.',
                 'Instance memory and GPU counts come from the provider instance-type page. Pricing and availability vary by region.']
        out.append((ident, name, 'cloud', provider, 'cloud', 'x86_64', per_gpu, ram, False, None, None, None, url,
                    {'notes': notes, 'gpu_count': count, 'gpu_id': gpu, 'provider': provider}))
    return out


def build(refresh=False, today=None):
    today = today or date.today().isoformat()
    existing = {r['id']: r for r in read(OUT, [])}
    report = []
    for row in rows():
        page = page_text(row[12], refresh)
        built = record(*row, page, today)
        existing[built['id']] = built
        report.append({'id': built['id'], 'source': built['source'], **built['source_check']})
    for r in existing.values():
        r.setdefault('source_check', {'http_status': None, 'confirmed': [], 'unconfirmed': [],
                                      'manual_review_required': False, 'note': 'Hand-reviewed record from an earlier phase.'})
        r.setdefault('memory_type', None)
        if r['kind'] == 'gpu' and r['variant'] == 'laptop':
            if LAPTOP_NOTE not in r['notes']:
                r['notes'].append(LAPTOP_NOTE)
            # Same-name laptop GPUs ship at different power limits; no shared throughput figure.
            r['bandwidth_gbps'] = fact(None, None, 'GB/s')
    records = sorted(existing.values(), key=lambda r: (r['kind'], r['manufacturer'], r['id']))
    write(OUT, records)
    write(CHECKS, {'checked_at': today, 'records': len(records), 'seeded': len(report),
                   'manual_review_required': sum(r['manual_review_required'] for r in report),
                   'checks': report})
    print(json.dumps({'records': len(records), 'seeded': len(report),
                      'manual_review_required': [r['id'] for r in report if r['manual_review_required']],
                      'bandwidth_dropped': [r['id'] for r in report if 'bandwidth_gbps' in r['unconfirmed']]}, indent=1))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--refresh', action='store_true', help='Re-fetch every cited page')
    args = parser.parse_args()
    build(args.refresh)
