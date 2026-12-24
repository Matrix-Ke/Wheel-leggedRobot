#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate futuristic wheel-legged quadruped robot concept sheets (SVG/HTML)."""
import math
import os
import random
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRATCH = os.environ.get("ORCA_CHAT_SCRATCH_DIR", "")

# ----------------------------------------------------------------------------
# Concept definitions
# ----------------------------------------------------------------------------
CONCEPTS = [
    {
        "key": "noctis", "num": "01", "code": "NOCTIS W1", "cn": "夜隼",
        "variant": "stealth", "en": "NIGHT STALKER", "theme": "暗黑装甲 · 冷青能量线",
        "tagline": "暗夜潜行的低趴轮足猎手",
        "bg": "#04070D", "bg2": "#0C1626",
        "accent": "#22E6FF", "accent2": "#0E9CBF",
        "body_top": "#2E3B50", "body_mid": "#151D2B", "body_dark": "#0A0F18", "edge": "#5A6E8E",
        "panel_top": "#394B63", "panel_bot": "#1A2434", "inset": "#070B12",
        "limb_outer": "#070B12", "limb": "#1E2A3B", "limb_hi": "#6680A2", "limb_edge": "#3F5170",
        "joint": "#2C3B53", "joint_hi": "#7791B2",
        "tire": "#080B10", "tire_edge": "#1A212B", "tread": "#303B4A",
        "rim_hi": "#46566D", "rim_lo": "#0F151E", "rim_edge": "#62758F", "metal": "#8196B0",
        "glass": "#082531", "glass_hi": "#1F7C94", "hud": "#8498B3",
        "keywords": ["暗黑复合装甲", "冷青能量灯带", "隐藏式轮毂电机", "低趴楔形姿态"],
        "desc": "以哑光黑复合装甲包裹低矮的楔形机身，冷青色能量灯带贯穿侧裙与轮圈，前倾式激光雷达桅杆和刀锋前灯构成锐利的视觉重心。整机像一台贴地潜行、随时弹射的夜行猎手。",
        "highlights": [
            "前倾式 360° 激光雷达桅杆，顶部带扫描光环",
            "三段式侧裙能量灯带 + 轮圈发光环，夜间辨识度拉满",
            "刀锋前灯与双目深度相机集成于楔形鼻锥",
            "外露式摆臂关节，哑光黑与枪灰双色分件",
        ],
        "palette": [("#0A0F18", "曜石黑"), ("#2E3B50", "装甲蓝灰"), ("#22E6FF", "冷青"), ("#8196B0", "钛钢灰")],
        "specs": [("960 × 500 × 420 mm", "整机尺寸"), ("600 / 460 mm", "轴距 / 轮距"), ("Ø160 mm", "轮径"), ("LiDAR + 双目 + IMU", "感知套件")],
    },
    {
        "key": "aether", "num": "02", "code": "AETHER W2", "cn": "凌风",
        "variant": "smooth", "en": "FLOWING FORM", "theme": "陶瓷白 · 冰蓝光环",
        "tagline": "流线全包覆的仿生轮足体",
        "bg": "#050A11", "bg2": "#0E1C2B",
        "accent": "#8FD3FF", "accent2": "#3B82F6",
        "body_top": "#FFFFFF", "body_mid": "#DCE6F0", "body_dark": "#B7C5D3", "edge": "#8BA0B5",
        "panel_top": "#EEF3F8", "panel_bot": "#232D3A", "inset": "#10161E",
        "limb_outer": "#18212D", "limb": "#DCE6F0", "limb_hi": "#FFFFFF", "limb_edge": "#8BA0B5",
        "joint": "#C4D1E0", "joint_hi": "#FFFFFF",
        "tire": "#080B10", "tire_edge": "#1B222C", "tread": "#2B3440",
        "rim_hi": "#E8EEF5", "rim_lo": "#6E8096", "rim_edge": "#C3D0DD", "metal": "#A9BACD",
        "glass": "#0C1C2C", "glass_hi": "#2B6A9E", "hud": "#8AA2BA",
        "keywords": ["陶瓷白机身", "全包覆流线轮罩", "圆顶激光雷达", "隐藏关节缝隙"],
        "desc": "陶瓷白外壳与石墨色侧裙形成干净的上下分色，圆润的一体化轮罩把四个车轮完整包覆，圆形激光雷达穹顶外悬浮一圈冰蓝光环。整体气质更接近面向公共服务与家庭场景的未来消费级机器人。",
        "highlights": [
            "圆形激光雷达穹顶 + 悬浮光环，替代传统外露桅杆",
            "全包覆流线轮罩，一体式 Aero 轮毂减少运动部件外露",
            "环绕式冰蓝腰线灯带，从前脸延伸到尾部",
            "圆角曲面外壳，陶瓷白 / 石墨双色分件",
        ],
        "palette": [("#FFFFFF", "陶瓷白"), ("#232D3A", "石墨灰"), ("#8FD3FF", "冰蓝"), ("#3B82F6", "电光蓝")],
        "specs": [("900 × 480 × 410 mm", "整机尺寸"), ("580 / 440 mm", "轴距 / 轮距"), ("Ø160 mm", "轮径"), ("穹顶 LiDAR + 环视相机", "感知套件")],
    },
    {
        "key": "vulcan", "num": "03", "code": "VULCAN W3", "cn": "熔岩",
        "variant": "rugged", "en": "HEAVY RESCUE", "theme": "重装防滚架 · 琥珀警示灯",
        "tagline": "全地形重装救援轮足平台",
        "bg": "#0B0805", "bg2": "#1C130A",
        "accent": "#FF9A2E", "accent2": "#FF5A1F",
        "body_top": "#4A515B", "body_mid": "#2A3038", "body_dark": "#14181D", "edge": "#77828F",
        "panel_top": "#3A424C", "panel_bot": "#20252C", "inset": "#0D1014",
        "limb_outer": "#0C1014", "limb": "#2E353D", "limb_hi": "#8A95A3", "limb_edge": "#5C6774",
        "joint": "#3A434D", "joint_hi": "#93A0AF",
        "tire": "#0A0B0D", "tire_edge": "#22262C", "tread": "#3C434D",
        "rim_hi": "#5A6572", "rim_lo": "#1A1F25", "rim_edge": "#7C8794", "metal": "#9AA6B4",
        "glass": "#3A1F08", "glass_hi": "#B85A12", "hud": "#A79683",
        "keywords": ["外露防滚架", "越野块状胎", "琥珀警示灯条", "模块化载荷箱"],
        "desc": "枪灰色装甲配外露钢管防滚架与车顶警示灯排，越野块状胎、加粗摆臂与前置防撞杠强调力量感。琥珀色灯带像流动的熔岩，整体是一台为消防、巡检和野外救援准备的重装轮足平台。",
        "highlights": [
            "外露钢管防滚架 + 车顶五联琥珀警示灯排",
            "越野块状胎纹与加粗摆臂、护膝装甲",
            "前置防撞杠与模块化后部载荷箱",
            "铆钉外露的装甲拼接，重工机械质感",
        ],
        "palette": [("#2A3038", "枪灰"), ("#4A515B", "装甲钢"), ("#FF9A2E", "熔岩橙"), ("#9AA6B4", "亮钢")],
        "specs": [("1020 × 560 × 520 mm", "整机尺寸"), ("620 / 500 mm", "轴距 / 轮距"), ("Ø180 mm", "轮径"), ("LiDAR + 热成像 + 气体传感", "感知套件")],
    },
    {
        "key": "phantom", "num": "04", "code": "PHANTOM W4", "cn": "幻影",
        "variant": "phantom", "en": "HALO DRIVE", "theme": "半透外壳 · 悬浮轮舱",
        "tagline": "半透能量外壳的分体式轮足",
        "bg": "#06050F", "bg2": "#150D2B",
        "accent": "#C084FC", "accent2": "#FF4FD8",
        "body_top": "#4B3A7A", "body_mid": "#2A2050", "body_dark": "#140E2A", "edge": "#8C77C4",
        "panel_top": "#5A468F", "panel_bot": "#221A44", "inset": "#0B0818",
        "limb_outer": "#0B0818", "limb": "#2C2350", "limb_hi": "#A48CE0", "limb_edge": "#6E5C9E",
        "joint": "#3B2F66", "joint_hi": "#C4B0F5",
        "tire": "#08070F", "tire_edge": "#1D1830", "tread": "#352C58",
        "rim_hi": "#6E5CA8", "rim_lo": "#1B1438", "rim_edge": "#9582CC", "metal": "#B8A6E8",
        "glass": "#2A1238", "glass_hi": "#8B2E84", "hud": "#9C8FC2",
        "keywords": ["半透能量外壳", "前后分体舱", "悬浮光环轮圈", "纤细高亮摆臂"],
        "desc": "前后两个半透明舱体由一根发光脊梁连接，透过烟紫色外壳隐约可见内部骨架；四个车轮外悬浮着虚线光环，搭配纤细摆臂和霓虹紫光带，呈现出轻盈、近乎概念车的未来感。",
        "highlights": [
            "半透烟紫外壳，内部骨架与发光脊梁若隐若现",
            "前后分体舱 + 中央能量脊梁，打破整块机身",
            "车轮悬浮虚线光环与底部弧形光带",
            "纤细摆臂与高亮关节，整体视觉更轻盈",
        ],
        "palette": [("#140E2A", "深空紫黑"), ("#4B3A7A", "星云紫"), ("#C084FC", "霓虹紫"), ("#FF4FD8", "品红")],
        "specs": [("930 × 470 × 400 mm", "整机尺寸"), ("600 / 450 mm", "轴距 / 轮距"), ("Ø160 mm", "轮径"), ("固态 LiDAR + 视觉融合", "感知套件")],
    },
]


# ----------------------------------------------------------------------------
# SVG helpers
# ----------------------------------------------------------------------------
def arc_path(cx, cy, r, a1, a2):
    x1 = cx + r * math.cos(math.radians(a1))
    y1 = cy + r * math.sin(math.radians(a1))
    x2 = cx + r * math.cos(math.radians(a2))
    y2 = cy + r * math.sin(math.radians(a2))
    large = 1 if abs(a2 - a1) > 180 else 0
    return f"M{x1:.1f} {y1:.1f} A{r:.1f} {r:.1f} 0 {large} 1 {x2:.1f} {y2:.1f}"


def wheel(cx, cy, r, p, k, far=False, style="spoke"):
    a = p["accent"]
    s = []
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{p["tire"]}" stroke="{p["tire_edge"]}" stroke-width="{r*0.07:.1f}"/>')
    if style == "knobby":
        for i in range(16):
            ang = math.radians(i * 22.5 + 8)
            x1 = cx + math.cos(ang) * r * 0.86
            y1 = cy + math.sin(ang) * r * 0.86
            x2 = cx + math.cos(ang) * r * 1.02
            y2 = cy + math.sin(ang) * r * 1.02
            s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{p["tread"]}" stroke-width="{r*0.115:.1f}" stroke-linecap="round"/>')
        s.append(f'<circle cx="{cx}" cy="{cy}" r="{r*0.83:.1f}" fill="none" stroke="{p["tread"]}" stroke-width="{r*0.075:.1f}" stroke-dasharray="{r*0.2:.1f} {r*0.14:.1f}" opacity="0.8"/>')
    else:
        s.append(f'<circle cx="{cx}" cy="{cy}" r="{r*0.9:.1f}" fill="none" stroke="{p["tread"]}" stroke-width="{r*0.075:.1f}" stroke-dasharray="{r*0.2:.1f} {r*0.14:.1f}" opacity="0.85"/>')
        s.append(f'<circle cx="{cx}" cy="{cy}" r="{r*0.79:.1f}" fill="none" stroke="{p["rim_edge"]}" stroke-width="1.4" opacity="0.45"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{r*0.72:.1f}" fill="url(#{k}-rim)" stroke="{p["rim_edge"]}" stroke-width="2"/>')
    if style == "aero":
        s.append(f'<circle cx="{cx}" cy="{cy}" r="{r*0.56:.1f}" fill="url(#{k}-rim)" stroke="{p["rim_edge"]}" stroke-width="1.5"/>')
        for i in range(5):
            ang = math.radians(i * 72 - 90)
            sx = cx + math.cos(ang) * r * 0.36
            sy = cy + math.sin(ang) * r * 0.36
            s.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{r*0.075:.1f}" fill="{p["inset"]}" stroke="{p["rim_edge"]}" stroke-width="1"/>')
        if not far:
            s.append(f'<circle cx="{cx}" cy="{cy}" r="{r*0.65:.1f}" fill="none" stroke="{a}" stroke-width="{r*0.05:.1f}" opacity="0.9" filter="url(#{k}-glow)"/>')
    else:
        for i in range(6):
            ang = math.radians(i * 60 + 20)
            x1 = cx + math.cos(ang) * r * 0.26
            y1 = cy + math.sin(ang) * r * 0.26
            x2 = cx + math.cos(ang) * r * 0.52
            y2 = cy + math.sin(ang) * r * 0.52
            s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{p["metal"]}" stroke-width="{r*0.085:.1f}" stroke-linecap="round" opacity="0.9"/>')
        if not far:
            s.append(f'<circle cx="{cx}" cy="{cy}" r="{r*0.6:.1f}" fill="none" stroke="{a}" stroke-width="{r*0.055:.1f}" filter="url(#{k}-glow)" opacity="0.95"/>')
        s.append(f'<circle cx="{cx}" cy="{cy}" r="{r*0.44:.1f}" fill="none" stroke="{p["rim_edge"]}" stroke-width="1.4" opacity="0.6"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{r*0.2:.1f}" fill="url(#{k}-hub)" stroke="{p["rim_edge"]}" stroke-width="2"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{r*0.075:.1f}" fill="{a}" filter="url(#{k}-glow)"/>')
    return "".join(s)


def wheel_extra(cx, cy, r, p, k, variant, far=False):
    """Fender / halo ring drawn on top of the wheel."""
    a = p["accent"]
    a2 = p["accent2"]
    s = []
    if variant == "stealth":
        s.append(f'<path d="{arc_path(cx, cy, r + 11, 203, 337)}" fill="none" stroke="{p["body_mid"]}" stroke-width="9" stroke-linecap="round"/>')
        s.append(f'<path d="{arc_path(cx, cy, r + 11, 203, 337)}" fill="none" stroke="{p["edge"]}" stroke-width="1.6" stroke-linecap="round" opacity="0.8"/>')
        if not far:
            s.append(f'<path d="{arc_path(cx, cy, r + 19, 246, 294)}" fill="none" stroke="{a}" stroke-width="2.6" stroke-linecap="round" filter="url(#{k}-glow)"/>')
    elif variant == "smooth":
        s.append(f'<path d="{arc_path(cx, cy, r + 17, 186, 354)}" fill="none" stroke="{p["panel_bot"]}" stroke-width="21" stroke-linecap="round"/>')
        s.append(f'<path d="{arc_path(cx, cy, r + 17, 186, 354)}" fill="none" stroke="{p["panel_top"]}" stroke-width="17" stroke-linecap="round"/>')
        s.append(f'<path d="{arc_path(cx, cy, r + 17, 190, 350)}" fill="none" stroke="{p["edge"]}" stroke-width="1.5" stroke-linecap="round" opacity="0.55"/>')
        if not far:
            s.append(f'<path d="{arc_path(cx, cy, r + 28, 230, 310)}" fill="none" stroke="{a}" stroke-width="3.2" stroke-linecap="round" filter="url(#{k}-glow)"/>')
    elif variant == "rugged":
        s.append(f'<path d="{arc_path(cx, cy, r + 15, 196, 344)}" fill="none" stroke="{p["limb_outer"]}" stroke-width="21" stroke-linecap="round"/>')
        s.append(f'<path d="{arc_path(cx, cy, r + 15, 196, 344)}" fill="none" stroke="{p["body_mid"]}" stroke-width="14" stroke-linecap="round"/>')
        s.append(f'<path d="{arc_path(cx, cy, r + 15, 198, 342)}" fill="none" stroke="{p["edge"]}" stroke-width="1.8" stroke-linecap="round" opacity="0.7"/>')
        for ang in (205, 270, 335):
            bx = cx + (r + 15) * math.cos(math.radians(ang))
            by = cy + (r + 15) * math.sin(math.radians(ang))
            s.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="3" fill="{p["metal"]}" stroke="{p["limb_outer"]}" stroke-width="1"/>')
        if not far:
            s.append(f'<path d="{arc_path(cx, cy, r + 26, 226, 314)}" fill="none" stroke="{a}" stroke-width="3.4" stroke-linecap="round" filter="url(#{k}-glow)"/>')
    elif variant == "phantom":
        if not far:
            s.append(f'<circle cx="{cx}" cy="{cy}" r="{r + 19}" fill="none" stroke="{a}" stroke-width="1.8" stroke-dasharray="42 16" opacity="0.85" filter="url(#{k}-glow)"/>')
            s.append(f'<path d="{arc_path(cx, cy, r + 11, 212, 328)}" fill="none" stroke="{a2}" stroke-width="4" stroke-linecap="round" filter="url(#{k}-glow)"/>')
            s.append(f'<path d="{arc_path(cx, cy, r + 11, 25, 140)}" fill="none" stroke="{a}" stroke-width="2.4" stroke-linecap="round" opacity="0.7"/>')
    return "".join(s)


def leg(hx, hy, kx, ky, ax, ay, p, k, wo, wi, wh, accent=True, accent_color=None):
    a = accent_color or p["accent"]
    s = []
    # upper limb
    s.append(f'<line x1="{hx}" y1="{hy}" x2="{kx}" y2="{ky}" stroke="{p["limb_outer"]}" stroke-width="{wo}" stroke-linecap="round"/>')
    s.append(f'<line x1="{hx}" y1="{hy}" x2="{kx}" y2="{ky}" stroke="{p["limb"]}" stroke-width="{wi}" stroke-linecap="round"/>')
    s.append(f'<line x1="{hx-3}" y1="{hy-5}" x2="{kx-3}" y2="{ky-5}" stroke="{p["limb_hi"]}" stroke-width="{wh}" stroke-linecap="round" opacity="0.42"/>')
    # lower limb
    s.append(f'<line x1="{kx}" y1="{ky}" x2="{ax}" y2="{ay}" stroke="{p["limb_outer"]}" stroke-width="{wo*0.82:.1f}" stroke-linecap="round"/>')
    s.append(f'<line x1="{kx}" y1="{ky}" x2="{ax}" y2="{ay}" stroke="{p["limb"]}" stroke-width="{wi*0.82:.1f}" stroke-linecap="round"/>')
    s.append(f'<line x1="{kx-3}" y1="{ky-5}" x2="{ax-3}" y2="{ay-5}" stroke="{p["limb_hi"]}" stroke-width="{wh}" stroke-linecap="round" opacity="0.42"/>')
    if accent:
        dx, dy = ax - kx, ay - ky
        ln = math.hypot(dx, dy)
        ux, uy = dx / ln, dy / ln
        px, py = -uy, ux
        sign = 1 if ax >= kx else -1
        off = sign * (wi * 0.82) * 0.24
        x1 = kx + dx * 0.34 + px * off
        y1 = ky + dy * 0.34 + py * off
        x2 = kx + dx * 0.8 + px * off
        y2 = ky + dy * 0.8 + py * off
        s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{a}" stroke-width="3.2" stroke-linecap="round" filter="url(#{k}-glow)"/>')
    return "".join(s)


def joint(x, y, r, p, k, glow=True, color=None):
    col = color or p["accent"]
    s = [
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#{k}-joint)" stroke="{p["limb_edge"]}" stroke-width="2.4"/>',
        f'<circle cx="{x}" cy="{y}" r="{r*0.62:.1f}" fill="none" stroke="{p["joint_hi"]}" stroke-width="1.5" opacity="0.75"/>',
    ]
    if glow:
        s.append(f'<circle cx="{x}" cy="{y}" r="{r*0.28:.1f}" fill="{col}" filter="url(#{k}-glow)"/>')
    s.append(f'<circle cx="{x}" cy="{y}" r="{r*0.14:.1f}" fill="{p["inset"]}"/>')
    return "".join(s)


# ----------------------------------------------------------------------------
# Body shells (one per design language)
# ----------------------------------------------------------------------------
def body_stealth(p, k):
    a = p["accent"]
    s = []
    s.append(f'<rect x="432" y="254" width="28" height="40" rx="8" fill="{p["body_mid"]}" stroke="{p["edge"]}" stroke-width="2"/>')
    s.append(f'<line x1="439" y1="264" x2="439" y2="284" stroke="{a}" stroke-width="3" stroke-linecap="round" filter="url(#{k}-glow)"/>')
    s.append(f'<path d="M452 258 L474 216 L524 198 L742 198 L806 216 L846 248 L852 272 L828 296 L780 304 L492 304 L456 286 Z" fill="url(#{k}-body)" stroke="{p["edge"]}" stroke-width="2.5" stroke-linejoin="round"/>')
    s.append(f'<path d="M524 198 L742 198 L780 216 L502 216 Z" fill="{p["panel_top"]}" stroke="{p["edge"]}" stroke-width="1.5"/>')
    s.append(f'<path d="M478 214 L524 199 L742 199 L804 215" fill="none" stroke="#FFFFFF" stroke-width="2.5" opacity="0.22" stroke-linecap="round"/>')
    s.append(f'<path d="M492 222 L786 222 L820 244 L806 272 L486 272 L460 246 Z" fill="url(#{k}-panel)" stroke="{p["edge"]}" stroke-width="1.5"/>')
    s.append(f'<path d="M520 234 L770 234 L792 250 L784 264 L506 264 L486 250 Z" fill="{p["inset"]}" stroke="{p["edge"]}" stroke-width="1" opacity="0.92"/>')
    for x1, x2 in ((520, 600), (616, 690), (706, 782)):
        s.append(f'<line x1="{x1}" y1="258" x2="{x2}" y2="258" stroke="{a}" stroke-width="5" stroke-linecap="round" filter="url(#{k}-glow)"/>')
    for i in range(4):
        x = 476 + i * 9
        s.append(f'<line x1="{x}" y1="236" x2="{x-7}" y2="252" stroke="{p["limb_hi"]}" stroke-width="3" stroke-linecap="round" opacity="0.6"/>')
    s.append(f'<line x1="502" y1="216" x2="492" y2="222" stroke="{p["edge"]}" stroke-width="1.5" opacity="0.7"/>')
    s.append(f'<line x1="780" y1="216" x2="786" y2="222" stroke="{p["edge"]}" stroke-width="1.5" opacity="0.7"/>')
    s.append(f'<line x1="640" y1="198" x2="640" y2="216" stroke="{p["edge"]}" stroke-width="1.5" opacity="0.6"/>')
    # sensor mast + lidar
    s.append(f'<path d="M690 198 L700 180 L764 180 L774 198 Z" fill="{p["body_mid"]}" stroke="{p["edge"]}" stroke-width="2"/>')
    s.append(f'<rect x="700" y="158" width="64" height="23" rx="7" fill="url(#{k}-lidar)" stroke="{p["edge"]}" stroke-width="2"/>')
    s.append(f'<line x1="705" y1="172" x2="759" y2="172" stroke="{a}" stroke-width="3.5" filter="url(#{k}-glow)"/>')
    s.append(f'<ellipse cx="732" cy="158" rx="32" ry="9" fill="{p["glass"]}" stroke="{a}" stroke-width="2"/>')
    s.append(f'<ellipse cx="732" cy="157" rx="17" ry="4.5" fill="{p["glass_hi"]}" opacity="0.8"/>')
    # antennas
    s.append(f'<line x1="486" y1="214" x2="466" y2="150" stroke="{p["limb_hi"]}" stroke-width="4" stroke-linecap="round"/>')
    s.append(f'<circle cx="466" cy="148" r="6" fill="{a}" filter="url(#{k}-glow)"/>')
    s.append(f'<line x1="504" y1="212" x2="492" y2="168" stroke="{p["limb_hi"]}" stroke-width="4" stroke-linecap="round"/>')
    s.append(f'<circle cx="492" cy="166" r="4" fill="{a}" filter="url(#{k}-glow)"/>')
    # nose
    s.append(f'<path d="M846 248 L884 252 L900 266 L892 286 L852 294 L828 296 L852 272 Z" fill="url(#{k}-body2)" stroke="{p["edge"]}" stroke-width="2.5" stroke-linejoin="round"/>')
    s.append(f'<line x1="874" y1="270" x2="896" y2="268" stroke="{a}" stroke-width="6" stroke-linecap="round" filter="url(#{k}-glow)"/>')
    s.append(f'<circle cx="866" cy="258" r="9" fill="{p["glass"]}" stroke="{a}" stroke-width="2"/>')
    s.append(f'<circle cx="866" cy="258" r="3.5" fill="{a}" filter="url(#{k}-glow)"/>')
    # chevron mark + indicator
    s.append(f'<path d="M594 244 L604 244 L609 250 L604 256 L594 256 L599 250 Z" fill="{a}" opacity="0.9"/>')
    s.append(f'<circle cx="462" cy="264" r="3.5" fill="#FFB454" filter="url(#{k}-glow)"/>')
    return "".join(s)


def body_smooth(p, k):
    a = p["accent"]
    s = []
    s.append(f'<rect x="436" y="254" width="26" height="38" rx="10" fill="{p["panel_top"]}" stroke="{p["edge"]}" stroke-width="2"/>')
    s.append(f'<path d="M462 270 C456 240 486 212 532 202 L724 198 C786 196 834 222 860 252 C872 266 866 290 846 298 L786 306 L492 304 C468 300 454 288 462 270 Z" fill="url(#{k}-body)" stroke="{p["edge"]}" stroke-width="2.5"/>')
    s.append(f'<path d="M474 256 L820 238 L842 262 L826 286 L492 292 C480 288 472 274 474 256 Z" fill="{p["panel_bot"]}" stroke="{p["edge"]}" stroke-width="1.5" opacity="0.96"/>')
    s.append(f'<path d="M488 224 C524 208 604 204 700 204" fill="none" stroke="#FFFFFF" stroke-width="3" opacity="0.8"/>')
    s.append(f'<path d="M492 270 L812 258" stroke="{a}" stroke-width="5" stroke-linecap="round" filter="url(#{k}-glow)"/>')
    # lidar dome
    s.append(f'<circle cx="748" cy="176" r="30" fill="url(#{k}-dome)" stroke="{p["edge"]}" stroke-width="2.5"/>')
    s.append(f'<circle cx="748" cy="176" r="18" fill="{p["glass"]}" stroke="{a}" stroke-width="2"/>')
    s.append(f'<circle cx="748" cy="176" r="7" fill="{a}" opacity="0.95" filter="url(#{k}-glow)"/>')
    s.append(f'<ellipse cx="741" cy="167" rx="9" ry="4" fill="{p["glass_hi"]}" opacity="0.85" transform="rotate(-28 741 167)"/>')
    s.append(f'<circle cx="748" cy="176" r="39" fill="none" stroke="{a}" stroke-width="2" stroke-dasharray="26 10" opacity="0.75" filter="url(#{k}-glow)" transform="rotate(-20 748 176)"/>')
    # low sensor bar
    s.append(f'<rect x="606" y="182" width="74" height="17" rx="8.5" fill="{p["body_mid"]}" stroke="{p["edge"]}" stroke-width="1.5"/>')
    s.append(f'<line x1="618" y1="191" x2="668" y2="191" stroke="{a}" stroke-width="2.6" stroke-linecap="round" opacity="0.85" filter="url(#{k}-glow)"/>')
    # nose light + camera
    s.append(f'<path d="M844 250 C860 254 872 260 878 270" fill="none" stroke="{a}" stroke-width="6" stroke-linecap="round" filter="url(#{k}-glow)"/>')
    s.append(f'<circle cx="848" cy="280" r="8" fill="{p["glass"]}" stroke="{p["edge"]}" stroke-width="2"/>')
    s.append(f'<circle cx="848" cy="280" r="3" fill="{a}" filter="url(#{k}-glow)"/>')
    for i in range(3):
        s.append(f'<line x1="{500+i*10}" y1="246" x2="{494+i*10}" y2="260" stroke="{p["edge"]}" stroke-width="2" opacity="0.55"/>')
    s.append(f'<circle cx="600" cy="266" r="8" fill="none" stroke="{a}" stroke-width="2.6" opacity="0.9"/>')
    s.append(f'<circle cx="600" cy="266" r="2.6" fill="{a}" filter="url(#{k}-glow)"/>')
    return "".join(s)


def body_rugged(p, k):
    a = p["accent"]
    s = []
    s.append(f'<rect x="424" y="244" width="34" height="52" rx="6" fill="{p["panel_bot"]}" stroke="{p["edge"]}" stroke-width="2"/>')
    s.append(f'<line x1="432" y1="254" x2="432" y2="286" stroke="{p["edge"]}" stroke-width="2"/>')
    s.append(f'<rect x="446" y="216" width="16" height="30" rx="4" fill="{p["limb"]}" stroke="{p["edge"]}" stroke-width="1.5"/>')
    s.append(f'<path d="M446 262 L460 216 L510 194 L754 194 L814 208 L854 238 L862 270 L840 300 L780 312 L486 312 L448 288 Z" fill="url(#{k}-body)" stroke="{p["edge"]}" stroke-width="2.5" stroke-linejoin="round"/>')
    s.append(f'<path d="M510 194 L754 194 L790 212 L492 212 Z" fill="{p["panel_top"]}" stroke="{p["edge"]}" stroke-width="1.5"/>')
    s.append(f'<path d="M462 216 L510 195 L754 195 L812 207" fill="none" stroke="#FFFFFF" stroke-width="2.5" opacity="0.2" stroke-linecap="round"/>')
    s.append(f'<path d="M480 224 L800 224 L828 248 L818 274 L470 274 L458 248 Z" fill="url(#{k}-panel)" stroke="{p["edge"]}" stroke-width="1.5"/>')
    s.append(f'<path d="M506 236 L782 236 L798 250 L790 264 L494 264 L480 250 Z" fill="{p["inset"]}" stroke="{p["edge"]}" stroke-width="1"/>')
    for x1, x2 in ((520, 600), (620, 700), (720, 780)):
        s.append(f'<line x1="{x1}" y1="258" x2="{x2}" y2="258" stroke="{a}" stroke-width="5" stroke-linecap="round" filter="url(#{k}-glow)"/>')
    for bx, by in ((476, 232), (486, 220), (756, 212), (816, 232), (828, 250), (472, 268), (812, 272), (502, 286), (760, 294)):
        s.append(f'<circle cx="{bx}" cy="{by}" r="3" fill="{p["metal"]}" stroke="{p["edge"]}" stroke-width="1"/>')
    # roll cage
    cage = "M486 198 L520 148 L756 148 L798 202"
    s.append(f'<path d="{cage}" fill="none" stroke="{p["limb_outer"]}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>')
    s.append(f'<path d="{cage}" fill="none" stroke="{p["limb_hi"]}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" opacity="0.7"/>')
    s.append(f'<line x1="548" y1="148" x2="548" y2="194" stroke="{p["limb_outer"]}" stroke-width="10"/>')
    s.append(f'<line x1="720" y1="148" x2="720" y2="194" stroke="{p["limb_outer"]}" stroke-width="10"/>')
    # roof light bar
    s.append(f'<rect x="580" y="128" width="150" height="22" rx="7" fill="{p["body_dark"]}" stroke="{p["edge"]}" stroke-width="2"/>')
    for i in range(5):
        s.append(f'<circle cx="{598+i*28}" cy="139" r="5.5" fill="{a}" filter="url(#{k}-glow)"/>')
    # front bull bar
    bull = "M856 228 L900 228 Q918 228 918 248 L918 292 Q918 310 898 310 L850 310"
    s.append(f'<path d="{bull}" fill="none" stroke="{p["limb_outer"]}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>')
    s.append(f'<path d="{bull}" fill="none" stroke="{p["limb_hi"]}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" opacity="0.55"/>')
    # headlight module
    s.append(f'<rect x="836" y="240" width="22" height="13" rx="4" fill="{p["glass"]}" stroke="{a}" stroke-width="2"/>')
    s.append(f'<circle cx="847" cy="246" r="3" fill="{a}" filter="url(#{k}-glow)"/>')
    # rear antenna + rooftop payload
    s.append(f'<line x1="464" y1="214" x2="450" y2="152" stroke="{p["limb_hi"]}" stroke-width="4" stroke-linecap="round"/>')
    s.append(f'<circle cx="450" cy="150" r="5" fill="{a}" filter="url(#{k}-glow)"/>')
    s.append(f'<rect x="706" y="160" width="46" height="34" rx="5" fill="{p["panel_bot"]}" stroke="{p["edge"]}" stroke-width="2"/>')
    s.append(f'<line x1="714" y1="170" x2="744" y2="170" stroke="{a}" stroke-width="2.5" opacity="0.85"/>')
    s.append(f'<path d="M590 244 l10 -8 l10 8 v12 h-20 Z" fill="none" stroke="{a}" stroke-width="2.5" opacity="0.9"/>')
    return "".join(s)


def body_phantom(p, k):
    a = p["accent"]
    a2 = p["accent2"]
    s = []
    # rear pod
    s.append(f'<path d="M448 262 L462 226 L502 212 L592 212 L616 236 L610 272 L586 296 L490 302 L454 288 Z" fill="url(#{k}-body)" fill-opacity="0.72" stroke="{p["edge"]}" stroke-width="2.5" stroke-linejoin="round"/>')
    # front pod
    s.append(f'<path d="M684 226 L764 208 L826 216 L860 248 L862 274 L838 298 L780 306 L700 298 L672 276 Z" fill="url(#{k}-body)" fill-opacity="0.72" stroke="{p["edge"]}" stroke-width="2.5" stroke-linejoin="round"/>')
    s.append(f'<path d="M462 226 L502 213 L592 213" fill="none" stroke="#FFFFFF" stroke-width="2.2" opacity="0.22" stroke-linecap="round"/>')
    s.append(f'<path d="M684 227 L764 209 L824 217" fill="none" stroke="#FFFFFF" stroke-width="2.2" opacity="0.22" stroke-linecap="round"/>')
    # spine
    s.append(f'<line x1="606" y1="252" x2="686" y2="246" stroke="{p["limb_outer"]}" stroke-width="18" stroke-linecap="round"/>')
    s.append(f'<line x1="606" y1="252" x2="686" y2="246" stroke="{p["limb"]}" stroke-width="10" stroke-linecap="round"/>')
    s.append(f'<line x1="606" y1="252" x2="686" y2="246" stroke="{a}" stroke-width="3" stroke-linecap="round" filter="url(#{k}-glow)"/>')
    s.append(f'<circle cx="646" cy="249" r="12" fill="{p["inset"]}" stroke="{a}" stroke-width="2.5" filter="url(#{k}-glow)"/>')
    # inner frame rear
    s.append(f'<path d="M470 270 L480 236 L530 224 L580 228 L596 250 L590 276 L548 290 L492 288 Z" fill="none" stroke="{a}" stroke-width="1.5" opacity="0.5"/>')
    s.append(f'<line x1="500" y1="224" x2="512" y2="288" stroke="{a}" stroke-width="1.2" opacity="0.4"/>')
    s.append(f'<line x1="548" y1="220" x2="548" y2="292" stroke="{a}" stroke-width="1.2" opacity="0.4"/>')
    # inner frame front
    s.append(f'<path d="M700 244 L764 226 L818 230 L844 252 L842 274 L792 290 L722 288 L694 270 Z" fill="none" stroke="{a}" stroke-width="1.5" opacity="0.45"/>')
    s.append(f'<line x1="748" y1="220" x2="748" y2="294" stroke="{a}" stroke-width="1.2" opacity="0.4"/>')
    s.append(f'<line x1="792" y1="213" x2="792" y2="298" stroke="{a}" stroke-width="1.2" opacity="0.4"/>')
    # visor
    s.append(f'<path d="M806 244 L850 250 L854 262 L812 260 Z" fill="{p["glass"]}" stroke="{a}" stroke-width="2"/>')
    s.append(f'<line x1="818" y1="252" x2="844" y2="255" stroke="{a}" stroke-width="4" stroke-linecap="round" filter="url(#{k}-glow)"/>')
    # energy seams
    s.append(f'<path d="M466 274 L490 292 L560 296" fill="none" stroke="{a}" stroke-width="4" stroke-linecap="round" filter="url(#{k}-glow)"/>')
    s.append(f'<path d="M700 290 L780 300 L832 290" fill="none" stroke="{a2}" stroke-width="4" stroke-linecap="round" filter="url(#{k}-glow)"/>')
    # top fin
    s.append(f'<path d="M724 214 L744 172 L780 170 L786 210 Z" fill="url(#{k}-body)" fill-opacity="0.82" stroke="{p["edge"]}" stroke-width="2"/>')
    s.append(f'<circle cx="760" cy="192" r="10" fill="{p["glass"]}" stroke="{a}" stroke-width="2"/>')
    s.append(f'<circle cx="760" cy="192" r="3.5" fill="{a}" filter="url(#{k}-glow)"/>')
    s.append(f'<line x1="744" y1="176" x2="778" y2="174" stroke="{a}" stroke-width="3" stroke-linecap="round" filter="url(#{k}-glow)"/>')
    # rear antenna
    s.append(f'<line x1="510" y1="212" x2="498" y2="158" stroke="{p["limb_hi"]}" stroke-width="3.5" stroke-linecap="round"/>')
    s.append(f'<circle cx="498" cy="156" r="4.5" fill="{a2}" filter="url(#{k}-glow)"/>')
    return "".join(s)


BODIES = {"stealth": body_stealth, "smooth": body_smooth, "rugged": body_rugged, "phantom": body_phantom}


# ----------------------------------------------------------------------------
# Full poster SVG
# ----------------------------------------------------------------------------
def make_svg(c, compact=False):
    k = c["key"]
    p = c
    v = c["variant"]
    a = c["accent"]
    a2 = c["accent2"]
    W, H = 1200, 640
    GY = 548
    R = 80

    # ids / defs
    defs = f"""
<defs>
  <linearGradient id="{k}-bg" x1="0" y1="0" x2="0.35" y2="1">
    <stop offset="0" stop-color="{p['bg']}"/>
    <stop offset="0.55" stop-color="{p['bg2']}"/>
    <stop offset="1" stop-color="{p['bg']}"/>
  </linearGradient>
  <radialGradient id="{k}-halo" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{a}" stop-opacity="0.22"/>
    <stop offset="0.55" stop-color="{a}" stop-opacity="0.055"/>
    <stop offset="1" stop-color="{a}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="{k}-floorhalo" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{a}" stop-opacity="0.14"/>
    <stop offset="0.7" stop-color="{a}" stop-opacity="0.04"/>
    <stop offset="1" stop-color="{a}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="{k}-body" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{p['body_top']}"/>
    <stop offset="0.5" stop-color="{p['body_mid']}"/>
    <stop offset="1" stop-color="{p['body_dark']}"/>
  </linearGradient>
  <linearGradient id="{k}-body2" x1="0" y1="0" x2="0.3" y2="1">
    <stop offset="0" stop-color="{p['body_mid']}"/>
    <stop offset="1" stop-color="{p['body_dark']}"/>
  </linearGradient>
  <linearGradient id="{k}-panel" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{p['panel_top']}"/>
    <stop offset="1" stop-color="{p['panel_bot']}"/>
  </linearGradient>
  <linearGradient id="{k}-rim" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{p['rim_hi']}"/>
    <stop offset="0.55" stop-color="{p['rim_lo']}"/>
    <stop offset="1" stop-color="{p['rim_hi']}"/>
  </linearGradient>
  <radialGradient id="{k}-hub" cx="0.35" cy="0.3" r="0.8">
    <stop offset="0" stop-color="{p['metal']}"/>
    <stop offset="0.6" stop-color="{p['rim_lo']}"/>
    <stop offset="1" stop-color="{p['tire']}"/>
  </radialGradient>
  <radialGradient id="{k}-joint" cx="0.35" cy="0.3" r="0.85">
    <stop offset="0" stop-color="{p['joint_hi']}"/>
    <stop offset="0.55" stop-color="{p['joint']}"/>
    <stop offset="1" stop-color="{p['limb_outer']}"/>
  </radialGradient>
  <linearGradient id="{k}-lidar" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{p['glass_hi']}"/>
    <stop offset="0.5" stop-color="{p['glass']}"/>
    <stop offset="1" stop-color="{p['glass_hi']}"/>
  </linearGradient>
  <radialGradient id="{k}-dome" cx="0.35" cy="0.28" r="0.85">
    <stop offset="0" stop-color="{p['glass_hi']}"/>
    <stop offset="0.55" stop-color="{p['body_mid']}"/>
    <stop offset="1" stop-color="{p['body_dark']}"/>
  </radialGradient>
  <filter id="{k}-glow" filterUnits="userSpaceOnUse" x="-40" y="-40" width="1280" height="720">
    <feGaussianBlur stdDeviation="5" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="{k}-soft" x="-40%" y="-300%" width="180%" height="700%">
    <feGaussianBlur stdDeviation="10"/>
  </filter>
  <clipPath id="{k}-floorclip"><rect x="0" y="472" width="{W}" height="{H-472}"/></clipPath>
</defs>
"""

    bg = []
    bg.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#{k}-bg)"/>')
    bg.append(f'<ellipse cx="630" cy="330" rx="560" ry="290" fill="url(#{k}-halo)"/>')

    # radar rings + ticks
    cx0, cy0 = 630, 336
    bg.append(f'<circle cx="{cx0}" cy="{cy0}" r="305" fill="none" stroke="{a}" stroke-opacity="0.1" stroke-width="1.2" stroke-dasharray="3 10"/>')
    bg.append(f'<circle cx="{cx0}" cy="{cy0}" r="382" fill="none" stroke="{a}" stroke-opacity="0.06" stroke-width="1.2"/>')
    for deg in range(0, 360, 10):
        ang = math.radians(deg)
        x1 = cx0 + math.cos(ang) * 372
        y1 = cy0 + math.sin(ang) * 372
        x2 = cx0 + math.cos(ang) * 382
        y2 = cy0 + math.sin(ang) * 382
        bg.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{a}" stroke-opacity="0.22" stroke-width="1.2"/>')
    # horizon + floor perspective grid
    bg.append(f'<line x1="0" y1="470" x2="{W}" y2="470" stroke="{a}" stroke-opacity="0.16" stroke-width="1.2"/>')
    floor = []
    vp = (630, 468)
    for xb in range(-240, 1441, 120):
        floor.append(f'<line x1="{vp[0]}" y1="{vp[1]}" x2="{xb}" y2="640" stroke="{a}" stroke-width="1" stroke-opacity="0.10"/>')
    for yb, op in ((490, 0.06), (512, 0.08), (542, 0.10), (582, 0.12), (628, 0.13)):
        floor.append(f'<line x1="0" y1="{yb}" x2="{W}" y2="{yb}" stroke="{a}" stroke-width="1" stroke-opacity="{op}"/>')
    bg.append(f'<g clip-path="url(#{k}-floorclip)">{"".join(floor)}</g>')

    # particles
    rng = random.Random(sum(ord(ch) * (i + 3) for i, ch in enumerate(k)))
    for _ in range(28):
        x = rng.uniform(30, W - 30)
        y = rng.uniform(30, 460)
        r = rng.choice([0.9, 1.0, 1.3, 1.7, 2.2])
        op = rng.uniform(0.12, 0.42)
        bg.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{a}" opacity="{op:.2f}"/>')
    for _ in range(4):
        x = rng.uniform(120, W - 120)
        y = rng.uniform(110, 420)
        r = rng.uniform(12, 26)
        bg.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="none" stroke="{a}" stroke-opacity="0.13" stroke-width="1.2"/>')

    # ground glow + shadows
    ground = []
    ground.append(f'<ellipse cx="630" cy="552" rx="520" ry="62" fill="url(#{k}-floorhalo)"/>')
    ground.append(f'<ellipse cx="630" cy="552" rx="468" ry="48" fill="none" stroke="{a}" stroke-opacity="0.35" stroke-width="1.6"/>')
    ground.append(f'<ellipse cx="630" cy="552" rx="500" ry="55" fill="none" stroke="{a}" stroke-opacity="0.14" stroke-width="1.2" stroke-dasharray="20 10"/>')

    # robot
    hips = [(470, 270), (790, 270)]
    knees = [(368, 340), (892, 340)]
    axles = [(330, GY - R), (930, GY - R)]
    fdx, fdy = 34, -4
    if v == "rugged":
        wo, wi, wh = 48, 36, 6
    elif v == "phantom":
        wo, wi, wh = 32, 23, 4
    elif v == "smooth":
        wo, wi, wh = 40, 30, 5
    else:
        wo, wi, wh = 40, 30, 5
    wstyle = {"stealth": "spoke", "smooth": "aero", "rugged": "knobby", "phantom": "spoke"}[v]

    ground.append(f'<ellipse cx="630" cy="552" rx="360" ry="28" fill="#000" opacity="0.38" filter="url(#{k}-soft)"/>')
    for ax, ay in axles:
        ground.append(f'<ellipse cx="{ax}" cy="550" rx="92" ry="13" fill="#000" opacity="0.55" filter="url(#{k}-soft)"/>')

    robot = []
    # far legs + far wheels
    far = []
    for (hx, hy), (kx, ky), (ax, ay) in zip(hips, knees, axles):
        far.append(leg(hx + fdx, hy + fdy, kx + fdx, ky + fdy, ax + fdx, ay + fdy, p, k, wo, wi, wh, accent=(v != "stealth")))
        far.append(joint(kx + fdx, ky + fdy, 16, p, k, glow=False))
        far.append(wheel(ax + fdx, ay + fdy, R, p, k, True, wstyle))
        far.append(wheel_extra(ax + fdx, ay + fdy, R, p, k, v, True))
    robot.append(f'<g opacity="0.42">{"".join(far)}</g>')

    # near legs
    for i, ((hx, hy), (kx, ky), (ax, ay)) in enumerate(zip(hips, knees, axles)):
        ac = a2 if (v == "phantom" and i == 1) else a
        robot.append(leg(hx, hy, kx, ky, ax, ay, p, k, wo, wi, wh, accent=True, accent_color=ac))
    for i, ((kx, ky), (ax, ay)) in enumerate(zip(knees, axles)):
        jc = a2 if (v == "phantom" and i == 1) else a
        robot.append(joint(kx, ky, 18, p, k, True, jc))

    # near wheels
    for i, (ax, ay) in enumerate(axles):
        robot.append(wheel(ax, ay, R, p, k, False, wstyle))
        robot.append(wheel_extra(ax, ay, R, p, k, v, False))

    # body
    robot.append(BODIES[v](p, k))

    # HUD overlay
    hud = []
    if not compact:
        hud.append(f'<g fill="none" stroke="{a}" stroke-opacity="0.55" stroke-width="2">'
                   f'<path d="M26 52 L26 26 L52 26"/><path d="M1148 26 L1174 26 L1174 52"/>'
                   f'<path d="M26 588 L26 614 L52 614"/><path d="M1148 614 L1174 614 L1174 588"/></g>')
        hud.append(f'<g font-family="ui-monospace, Menlo, Consolas, monospace">'
                   f'<text x="46" y="54" font-size="13" letter-spacing="3" fill="{a}">CONCEPT {c["num"]} / 04</text>'
                   f'<text x="46" y="76" font-size="10.5" letter-spacing="2.2" fill="{p["hud"]}" opacity="0.8">WHEEL-LEGGED QUADRUPED · {c["en"]}</text>'
                   f'<text x="1154" y="54" text-anchor="end" font-size="13" letter-spacing="3" fill="{a}">{c["code"]}</text>'
                   f'<text x="1154" y="76" text-anchor="end" font-size="10.5" letter-spacing="2.2" fill="{p["hud"]}" opacity="0.8">DESIGN STUDY · 2025</text>'
                   f'<text x="1150" y="330" text-anchor="end" font-size="160" font-weight="700" fill="none" stroke="{a}" stroke-opacity="0.2" stroke-width="1.6" letter-spacing="4">{c["num"]}</text>'
                   f'<text x="46" y="628" font-size="10.5" letter-spacing="2" fill="{p["hud"]}" opacity="0.8">WHEELBASE 600 · WHEEL Ø160 · CLEARANCE 244</text>'
                   f'<text x="1154" y="628" text-anchor="end" font-size="10.5" letter-spacing="2" fill="{p["hud"]}" opacity="0.8">CONCEPT SHEET · {c["num"]}/04</text>'
                   f'</g>')
        # dimension line under the robot
        hud.append(f'<g stroke="{a}" stroke-opacity="0.5" stroke-width="1.4">'
                   f'<line x1="330" y1="606" x2="930" y2="606"/>'
                   f'<line x1="330" y1="597" x2="330" y2="615"/><line x1="930" y1="597" x2="930" y2="615"/>'
                   f'<line x1="352" y1="599" x2="330" y2="606"/><line x1="352" y1="613" x2="330" y2="606"/>'
                   f'<line x1="908" y1="599" x2="930" y2="606"/><line x1="908" y1="613" x2="930" y2="606"/></g>')
        hud.append(f'<g font-family="ui-monospace, Menlo, Consolas, monospace">'
                   f'<rect x="584" y="594" width="92" height="20" rx="5" fill="{p["bg"]}" opacity="0.85"/>'
                   f'<text x="630" y="608" text-anchor="middle" font-size="10.5" letter-spacing="2" fill="{a}">600 mm</text></g>')

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{c["code"]} {c["cn"]} 轮式四足机器人概念外观" style="display:block;width:100%;height:auto">'
        + defs
        + "".join(bg)
        + "".join(ground)
        + "".join(robot)
        + "".join(hud)
        + "</svg>"
    )
    return svg


# ----------------------------------------------------------------------------
# HTML pages
# ----------------------------------------------------------------------------
CSS = """
html,body{margin:0;padding:0}
body{background:var(--background,#fff);color:var(--foreground,#171717);
  font-family:var(--font-sans,-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif);
  -webkit-font-smoothing:antialiased}
.wrap{display:flex;flex-direction:column;gap:12px}
.head{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 14px}
.tag{font-family:var(--font-mono,ui-monospace,Menlo,Consolas,monospace);font-size:11.5px;letter-spacing:.14em;color:var(--muted-foreground,#666)}
.title{margin:0;font-size:21px;font-weight:700;letter-spacing:.02em}
.title small{font-family:var(--font-mono,ui-monospace,Menlo,Consolas,monospace);font-size:12.5px;font-weight:500;letter-spacing:.12em;color:var(--muted-foreground,#666);margin-left:6px}
.tagline{font-size:13.5px;color:var(--muted-foreground,#666)}
.poster{margin:0;border-radius:var(--radius,14px);overflow:hidden;border:1px solid var(--border,#e4e4e7);line-height:0;background:#05080f}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px}
.card{background:var(--card,#fafafa);color:var(--card-foreground,#171717);border:1px solid var(--border,#e4e4e7);border-radius:var(--radius,14px);padding:16px 18px}
.card h4{margin:0 0 9px;font-size:11px;letter-spacing:.12em;font-weight:600;color:var(--muted-foreground,#666);text-transform:uppercase}
.card p{margin:0 0 10px;font-size:13.5px;line-height:1.7}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{font-size:12px;line-height:1.4;padding:3px 9px;border-radius:999px;border:1px solid var(--border,#e4e4e7);background:var(--secondary,#f4f4f5);color:var(--secondary-foreground,#3f3f46);white-space:nowrap}
.swatches{display:flex;flex-wrap:wrap;gap:12px}
.sw{display:flex;flex-direction:column;gap:5px;font-family:var(--font-mono,ui-monospace,Menlo,Consolas,monospace);font-size:10.5px;line-height:1.45;color:var(--muted-foreground,#666)}
.sw i{display:block;width:52px;height:30px;border-radius:8px;border:1px solid rgba(0,0,0,.14);box-shadow:inset 0 1px 0 rgba(255,255,255,.18)}
ul.dots{margin:0;padding-left:17px;font-size:13px;line-height:1.75}
ul.dots li::marker{color:var(--muted-foreground,#888)}
.specs{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.spec{display:flex;flex-direction:column;gap:2px;padding:10px 12px;border-radius:10px;background:var(--secondary,#f4f4f5);border:1px solid var(--border,#e4e4e7)}
.spec b{font-size:13.5px;font-weight:650;letter-spacing:.01em}
.spec span{font-size:11px;color:var(--muted-foreground,#666)}
.lineup{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
@media (max-width:620px){.lineup{grid-template-columns:1fr}}
.cell{display:flex;flex-direction:column;gap:8px}
.cap{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px;font-size:13px;padding:0 2px}
.cap b{font-weight:650}
.cap .en{font-family:var(--font-mono,ui-monospace,Menlo,Consolas,monospace);font-size:10.5px;letter-spacing:.12em;color:var(--muted-foreground,#666)}
.cap span.d{font-size:12px;color:var(--muted-foreground,#666)}
.note{font-size:11.5px;color:var(--muted-foreground,#666);line-height:1.6;margin:0}
"""


def page_html(c):
    svg = make_svg(c)
    swatches = "".join(
        f'<div class="sw"><i style="background:{hx}"></i><span>{name}<br>{hx}</span></div>'
        for hx, name in c["palette"]
    )
    chips = "".join(f'<span class="chip">{kw}</span>' for kw in c["keywords"])
    bullets = "".join(f"<li>{h}</li>" for h in c["highlights"])
    specs = "".join(f'<div class="spec"><b>{val}</b><span>{name}</span></div>' for val, name in c["specs"])
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{c['cn']} {c['code']} · 轮式四足机器人概念外观</title>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
  <div class="head">
    <span class="tag">CONCEPT {c['num']} / 04</span>
    <h2 class="title">{c['cn']} <small>{c['code']}</small></h2>
    <span class="tagline">{c['tagline']}</span>
  </div>
  <figure class="poster">{svg}</figure>
  <div class="grid">
    <section class="card">
      <h4>设计语言 · Design DNA</h4>
      <p>{c['desc']}</p>
      <div class="chips">{chips}</div>
    </section>
    <section class="card">
      <h4>配色方案 · Colorway</h4>
      <div class="swatches">{swatches}</div>
      <p class="note" style="margin-top:12px">主题：{c['theme']}</p>
    </section>
    <section class="card">
      <h4>细节亮点 · Details</h4>
      <ul class="dots">{bullets}</ul>
    </section>
  </div>
  <section class="card">
    <h4>概念参数（示意）· Specs</h4>
    <div class="specs">{specs}</div>
  </section>
</div>
</body>
</html>
"""


def overview_html():
    cells = []
    for c in CONCEPTS:
        cells.append(f"""<div class="cell">
      <figure class="poster">{make_svg(c, compact=True)}</figure>
      <div class="cap"><b>{c['num']} · {c['cn']} {c['code']}</b><span class="en">{c['en']}</span><span class="d">{c['theme']}</span></div>
    </div>""")
    dna = "".join(
        f'<span class="chip">{t}</span>'
        for t in ["四轮毂电机 + 四足摆臂", "轮腿复合构型", "激光雷达 + 视觉感知", "贯穿式能量灯带", "模块化装甲外壳", "轮圈发光识别环"]
    )
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>轮式四足机器人 · 四款未来感概念外观</title>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
  <div class="head">
    <h2 class="title">轮式四足机器人 · 四款未来感概念外观</h2>
    <span class="tagline">同一套轮足平台基因，四种截然不同的气质</span>
  </div>
  <div class="lineup">
    {''.join(cells)}
  </div>
  <section class="card">
    <h4>共性设计基因 · Common DNA</h4>
    <div class="chips">{dna}</div>
    <p class="note" style="margin-top:10px">四款方案均基于「四足 + 四轮」轮腿复合构型：摆臂末端集成轮毂电机，车身顶部布置激光雷达，侧裙与轮圈使用发光灯带强化科技感。所有参数为概念示意值，用于外观方向讨论。</p>
  </section>
</div>
</body>
</html>
"""


def main():
    out_files = []
    for c in CONCEPTS:
        name = f"concept-{c['num']}-{c['key']}.html"
        path = os.path.join(HERE, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(page_html(c))
        out_files.append((name, path, f"{c['cn']} {c['code']} · 轮式四足机器人概念外观"))
    ov = os.path.join(HERE, "overview.html")
    with open(ov, "w", encoding="utf-8") as f:
        f.write(overview_html())
    out_files.append(("overview.html", ov, "轮式四足机器人 · 四款未来感概念外观总览"))

    if SCRATCH and not os.environ.get("SKIP_SCRATCH"):
        import hashlib
        for name, path, _ in out_files:
            h = hashlib.md5((name + "v1").encode()).hexdigest()[:6]
            base = name.replace(".html", "")
            dst = os.path.join(SCRATCH, f"wlegged-{base}-{h}.html")
            try:
                shutil.copyfile(path, dst)
                print("wrote", dst)
            except OSError as exc:
                print("skip scratch copy:", exc, file=sys.stderr)
    for name, path, _ in out_files:
        print("wrote", path)


if __name__ == "__main__":
    main()
