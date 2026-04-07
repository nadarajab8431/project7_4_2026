 # ════════════════════════════════════════════════════════════════
# استيراد جميع المكتبات المطلوبة
# ════════════════════════════════════════════════════════════════
import streamlit as st
import geopandas as gpd
import pandas as pd
import json
import zipfile
import tempfile
import os
import io
import folium
from streamlit_folium import st_folium
 
 
# ════════════════════════════════════════════════════════════════
# إعداد صفحة Streamlit — العنوان والأيقونة وتخطيط الصفحة الكامل
# ════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="GeoJoin Studio",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"   # الشريط الجانبي مفتوح بالبداية
)
 
 
# ════════════════════════════════════════════════════════════════
# CSS الإبداعي الكامل — ثيم الزيتي والسماوي
#
# لوحة الألوان:
#   --olive      : #4A5C3A  أخضر زيتي داكن (اللون السائد)
#   --olive-mid  : #6B7C4E  زيتي متوسط
#   --olive-lt   : #C8D5A8  زيتي فاتح للخلفيات
#   --sky        : #2E86C1  أزرق سماوي (لون التمييز)
#   --sky-lt     : #AED6F1  سماوي فاتح
#   --sky-dk     : #1B4F72  سماوي داكن
#   --ink        : #1C2526  لون الكتابة الداكن
#   --parchment  : #F5F2E8  خلفية بيضاء دافئة (كالرق القديم)
#
# الفكرة البصرية: خريطة عسكرية قديمة × تقنية حديثة
# الخط: Libre Baskerville (عرائس) + Source Sans 3 (نص)
# ════════════════════════════════════════════════════════════════
st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Libre+Baskerville:ital,wght@0,400;0,700;1,400&family=Source+Sans+3:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
 
<style>
/* ══════════════════════════════════════
   متغيرات الألوان — لوحة الزيتي والسماوي
   ══════════════════════════════════════ */
:root {
    --olive:        #4A5C3A;
    --olive-mid:    #6B7C4E;
    --olive-lt:     #D4DEC0;
    --olive-xlt:    #EDF2E0;
    --olive-dk:     #2E3D24;
    --sky:          #2E86C1;
    --sky-mid:      #5DADE2;
    --sky-lt:       #D6EAF8;
    --sky-xlt:      #EBF5FB;
    --sky-dk:       #1B4F72;
    --ink:          #1C2526;
    --ink-mid:      #2C3E50;
    --ink-lt:       #566573;
    --parchment:    #F5F2E8;
    --parchment-dk: #EBE7D8;
    --white:        #FFFFFF;
    --border:       rgba(74,92,58,0.18);
    --border-sky:   rgba(46,134,193,0.22);
    --shadow-sm:    0 2px 8px rgba(28,37,38,0.08);
    --shadow-md:    0 4px 20px rgba(28,37,38,0.13);
    --shadow-lg:    0 8px 40px rgba(28,37,38,0.18);
    --radius-sm:    8px;
    --radius-md:    12px;
    --radius-lg:    18px;
}
 
/* ══════════════════════════════════════
   إعادة تعيين الخط والخلفية العامة
   ══════════════════════════════════════ */
html, body, [class*="css"], .stApp {
    font-family: 'Source Sans 3', sans-serif !important;
    background-color: var(--parchment) !important;
    color: var(--ink) !important;
}
 
/* ══════════════════════════════════════
   الشريط الجانبي — خلفية زيتية داكنة عميقة
   مع نمط خطوط شبكية خفيفة تشبه ورق الخريطة
   ══════════════════════════════════════ */
[data-testid="stSidebar"] {
    background:
        linear-gradient(rgba(46,61,36,0.95), rgba(46,61,36,0.95)),
        repeating-linear-gradient(
            0deg,
            transparent,
            transparent 39px,
            rgba(200,213,168,0.07) 40px
        ),
        repeating-linear-gradient(
            90deg,
            transparent,
            transparent 39px,
            rgba(200,213,168,0.07) 40px
        ) !important;
    border-right: 2px solid rgba(107,124,78,0.4) !important;
    box-shadow: 4px 0 24px rgba(0,0,0,0.2) !important;
}
 
/* ── لون النصوص داخل الشريط الجانبي ── */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stMarkdown {
    color: #C8D5A8 !important;
}
 
/* ── رافع الملفات في الشريط الجانبي ── */
[data-testid="stSidebar"] [data-testid="stFileUploader"] {
    background: rgba(200,213,168,0.07) !important;
    border: 1.5px dashed rgba(200,213,168,0.35) !important;
    border-radius: var(--radius-md) !important;
    transition: border-color 0.3s ease !important;
}
 
[data-testid="stSidebar"] [data-testid="stFileUploader"]:hover {
    border-color: rgba(93,173,226,0.5) !important;
}
 
/* ── قوائم الاختيار في الشريط الجانبي ── */
[data-testid="stSidebar"] .stSelectbox [data-baseweb="select"] > div {
    background: rgba(200,213,168,0.1) !important;
    border: 1.5px solid rgba(200,213,168,0.25) !important;
    border-radius: var(--radius-sm) !important;
    color: #EDF2E0 !important;
    font-family: 'Source Sans 3', sans-serif !important;
}
 
/* ── الخيارات في القائمة المنسدلة ── */
[data-testid="stSidebar"] .stSelectbox [data-baseweb="select"] svg {
    fill: #C8D5A8 !important;
}
 
/* ── خيارات الـ radio في الشريط الجانبي ── */
[data-testid="stSidebar"] .stRadio label {
    color: #C8D5A8 !important;
    font-size: 13px !important;
}
 
[data-testid="stSidebar"] .stRadio [data-testid="stMarkdownContainer"] p {
    color: #C8D5A8 !important;
}
 
/* ══════════════════════════════════════
   زر فتح/إغلاق الشريط الجانبي
   نجعله بارزاً وواضحاً بلون سماوي
   ══════════════════════════════════════ */
[data-testid="collapsedControl"] {
    background: var(--olive-dk) !important;
    border-right: 2px solid rgba(107,124,78,0.5) !important;
    color: #C8D5A8 !important;
}
 
[data-testid="collapsedControl"]:hover {
    background: var(--olive) !important;
}
 
/* زر السهم لإخفاء/إظهار الشريط الجانبي */
button[data-testid="baseButton-header"] {
    background: rgba(46,134,193,0.15) !important;
    border: 1px solid rgba(46,134,193,0.3) !important;
    border-radius: 6px !important;
    color: var(--sky-mid) !important;
    transition: all 0.25s ease !important;
}
 
button[data-testid="baseButton-header"]:hover {
    background: rgba(46,134,193,0.28) !important;
    border-color: var(--sky-mid) !important;
    transform: scale(1.05) !important;
}
 
/* ══════════════════════════════════════
   زر التنفيذ الرئيسي — سماوي مع تأثير
   ══════════════════════════════════════ */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, var(--sky) 0%, var(--sky-dk) 100%) !important;
    border: none !important;
    border-radius: var(--radius-md) !important;
    font-family: 'Source Sans 3', sans-serif !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    letter-spacing: 0.4px !important;
    padding: 12px 0 !important;
    box-shadow: 0 4px 16px rgba(46,134,193,0.4) !important;
    transition: all 0.3s cubic-bezier(0.34,1.56,0.64,1) !important;
    color: white !important;
}
 
.stButton > button[kind="primary"]:hover {
    transform: translateY(-3px) !important;
    box-shadow: 0 8px 24px rgba(46,134,193,0.5) !important;
}
 
.stButton > button[kind="primary"]:active {
    transform: translateY(0) !important;
}
 
/* ══════════════════════════════════════
   الـ Hero Banner — البانر الرئيسي في الأعلى
   خلفية زيتية داكنة مع خطوط عرض وطول مائلة
   ══════════════════════════════════════ */
.hero-wrap {
    background:
        linear-gradient(135deg, var(--olive-dk) 0%, #3D5228 45%, var(--sky-dk) 100%);
    border-radius: var(--radius-lg);
    padding: 28px 36px 24px;
    margin-bottom: 24px;
    position: relative;
    overflow: hidden;
    border: 1px solid rgba(200,213,168,0.12);
    box-shadow: var(--shadow-lg);
}
 
/* خطوط خريطة (latitudes/longitudes) زخرفية في الخلفية */
.hero-wrap::before {
    content: '';
    position: absolute;
    inset: 0;
    background:
        repeating-linear-gradient(
            0deg,
            transparent, transparent 48px,
            rgba(200,213,168,0.05) 49px
        ),
        repeating-linear-gradient(
            90deg,
            transparent, transparent 60px,
            rgba(93,173,226,0.04) 61px
        );
    pointer-events: none;
}
 
/* دائرة زخرفية تشبه نجمة القطب في الخرائط القديمة */
.hero-wrap::after {
    content: '✦';
    position: absolute;
    font-size: 200px;
    color: rgba(200,213,168,0.04);
    top: -40px;
    right: -20px;
    pointer-events: none;
    line-height: 1;
}
 
.hero-title {
    font-family: 'Libre Baskerville', serif !important;
    font-size: 32px;
    font-weight: 700;
    color: #EDF2E0;
    margin: 0 0 6px;
    letter-spacing: -0.5px;
    position: relative;
}
 
.hero-title span {
    color: var(--sky-mid);
}
 
.hero-subtitle {
    font-size: 14px;
    color: rgba(200,213,168,0.75);
    margin: 0 0 18px;
    font-weight: 300;
    max-width: 600px;
    line-height: 1.6;
    position: relative;
}
 
.hero-pills {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    position: relative;
}
 
.hero-pill {
    background: rgba(200,213,168,0.1);
    border: 1px solid rgba(200,213,168,0.2);
    border-radius: 20px;
    padding: 4px 14px;
    font-size: 11px;
    font-weight: 500;
    color: rgba(200,213,168,0.85);
    letter-spacing: 0.3px;
    backdrop-filter: blur(4px);
}
 
.hero-pill.sky {
    background: rgba(46,134,193,0.15);
    border-color: rgba(93,173,226,0.3);
    color: var(--sky-lt);
}
 
/* ══════════════════════════════════════
   بطاقات الأقسام — واضحة الحدود والمناطق
   ══════════════════════════════════════ */
.panel {
    background: var(--white);
    border-radius: var(--radius-lg);
    border: 1.5px solid var(--border);
    box-shadow: var(--shadow-sm);
    padding: 20px 22px;
    margin-bottom: 18px;
    position: relative;
    overflow: hidden;
}
 
/* خط علوي ملوّن يميّز كل بطاقة */
.panel::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, var(--olive), var(--olive-mid));
    border-radius: var(--radius-lg) var(--radius-lg) 0 0;
}
 
.panel.sky-accent::before {
    background: linear-gradient(90deg, var(--sky), var(--sky-mid));
}
 
.panel.dual-accent::before {
    background: linear-gradient(90deg, var(--olive), var(--sky));
}
 
/* ── عنوان البطاقة ── */
.panel-title {
    font-family: 'Libre Baskerville', serif !important;
    font-size: 16px;
    font-weight: 700;
    color: var(--ink);
    margin: 0 0 3px;
    display: flex;
    align-items: center;
    gap: 8px;
}
 
.panel-desc {
    font-size: 12px;
    color: var(--ink-lt);
    margin: 0 0 16px;
    font-weight: 300;
    font-style: italic;
}
 
/* ══════════════════════════════════════
   ملصقات الخرائط — تمييز بصري واضح
   ══════════════════════════════════════ */
.map-tag {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 13px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.3px;
    margin-bottom: 8px;
}
 
.map-tag-olive {
    background: var(--olive-xlt);
    color: var(--olive-dk);
    border: 1.5px solid var(--olive-lt);
}
 
.map-tag-sky {
    background: var(--sky-xlt);
    color: var(--sky-dk);
    border: 1.5px solid var(--sky-lt);
}
 
.map-tag-result {
    background: #FDF6E3;
    color: #7D6608;
    border: 1.5px solid #F9E79F;
}
 
/* ══════════════════════════════════════
   بطاقات الإشعارات — نجاح وخطأ وإرشاد
   الحدود اليسرى العريضة تجعلها واضحة
   ══════════════════════════════════════ */
.alert {
    border-radius: var(--radius-md);
    padding: 12px 16px;
    margin: 8px 0;
    font-size: 13px;
    font-weight: 500;
    display: flex;
    align-items: flex-start;
    gap: 10px;
    border: 1px solid;
    line-height: 1.5;
}
 
.alert-ok {
    background: var(--olive-xlt);
    border-color: var(--olive-lt);
    border-left: 4px solid var(--olive);
    color: var(--olive-dk);
}
 
.alert-err {
    background: #FEF9F0;
    border-color: #FAD7A0;
    border-left: 4px solid #E59866;
    color: #784212;
}
 
.alert-info {
    background: var(--sky-xlt);
    border-color: var(--sky-lt);
    border-left: 4px solid var(--sky);
    color: var(--sky-dk);
}
 
/* ══════════════════════════════════════
   بطاقات الإحصائيات — ثلاثة مقاييس واضحة
   ══════════════════════════════════════ */
.stats-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    margin-bottom: 20px;
}
 
.stat-box {
    background: linear-gradient(145deg, var(--parchment) 0%, var(--parchment-dk) 100%);
    border: 1.5px solid var(--border);
    border-radius: var(--radius-md);
    padding: 16px;
    text-align: center;
    position: relative;
    overflow: hidden;
}
 
/* نبضة زخرفية في زاوية بطاقة الإحصائية */
.stat-box::after {
    content: '';
    position: absolute;
    width: 60px; height: 60px;
    background: radial-gradient(circle, rgba(74,92,58,0.08), transparent 70%);
    top: -10px; right: -10px;
    border-radius: 50%;
}
 
.stat-big {
    font-family: 'Libre Baskerville', serif !important;
    font-size: 38px;
    font-weight: 700;
    color: var(--olive-dk);
    line-height: 1;
    margin-bottom: 4px;
}
 
.stat-big.sky { color: var(--sky-dk); }
 
.stat-lbl {
    font-size: 10px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.9px;
    color: var(--ink-lt);
}
 
.stat-val {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 14px;
    font-weight: 500;
    color: var(--sky-dk);
    margin-bottom: 4px;
}
 
/* ══════════════════════════════════════
   خط الفصل الزخرفي بين الأقسام
   يشبه خطوط الكنتور في الخرائط الطبوغرافية
   ══════════════════════════════════════ */
.map-divider {
    height: 1px;
    background: repeating-linear-gradient(
        90deg,
        var(--olive-lt) 0px,
        var(--olive-lt) 6px,
        transparent 6px,
        transparent 12px
    );
    margin: 20px 0;
    opacity: 0.6;
}
 
/* ══════════════════════════════════════
   منطقة التنزيل — بارزة ومميّزة
   ══════════════════════════════════════ */
.export-zone {
    background: linear-gradient(135deg, var(--sky-xlt) 0%, #EBF5FB 100%);
    border: 1.5px solid var(--sky-lt);
    border-radius: var(--radius-md);
    padding: 16px 20px;
    display: flex;
    align-items: center;
    gap: 16px;
    flex-wrap: wrap;
    margin-top: 16px;
}
 
.export-label {
    font-size: 13px;
    font-weight: 600;
    color: var(--sky-dk);
}
 
.format-badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    background: white;
    border: 1.5px solid var(--sky-lt);
    border-radius: 20px;
    padding: 4px 12px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 500;
    color: var(--sky-dk);
}
 
/* ══════════════════════════════════════
   تخصيص جداول البيانات في streamlit
   ══════════════════════════════════════ */
.stDataFrame {
    border-radius: var(--radius-md) !important;
    border: 1.5px solid var(--border) !important;
    overflow: hidden !important;
}
 
/* ══════════════════════════════════════
   الشريط الجانبي — عناوين الأقسام
   ══════════════════════════════════════ */
.sb-heading {
    font-size: 9px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1.4px;
    color: rgba(200,213,168,0.55) !important;
    padding: 4px 0 5px;
    border-bottom: 1px solid rgba(200,213,168,0.1);
    margin-bottom: 8px;
}
 
/* ── كروت الملفات المرفوعة في الشريط الجانبي ── */
.sb-file-card {
    background: rgba(200,213,168,0.08);
    border: 1px solid rgba(200,213,168,0.2);
    border-radius: 9px;
    padding: 9px 12px;
    margin-bottom: 8px;
}
 
.sb-file-name {
    font-size: 11px;
    font-weight: 600;
    color: #C8D5A8;
    margin-bottom: 2px;
}
 
.sb-file-name.sky { color: #AED6F1; }
 
.sb-file-meta {
    font-size: 9px;
    color: rgba(148,163,184,0.6);
}
 
/* ══════════════════════════════════════
   إخفاء عناصر Streamlit الافتراضية غير المرغوبة
   ══════════════════════════════════════ */
#MainMenu, footer, header { visibility: hidden; }
 
/* ══════════════════════════════════════
   أنيميشن ظهور البطاقات عند التحميل
   ══════════════════════════════════════ */
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(14px); }
    to   { opacity: 1; transform: translateY(0); }
}
 
.panel {
    animation: fadeUp 0.4s ease both;
}
 
.panel:nth-child(2) { animation-delay: 0.06s; }
.panel:nth-child(3) { animation-delay: 0.12s; }
.panel:nth-child(4) { animation-delay: 0.18s; }
</style>
""", unsafe_allow_html=True)
 
 
# ════════════════════════════════════════════════════════════════
# ── دوال تحميل الملفات ──
# ════════════════════════════════════════════════════════════════
 
def load_shapefile_from_zip(zip_bytes: bytes) -> gpd.GeoDataFrame | None:
    """
    تحميل Shapefile من ملف ZIP مضغوط:
    1. نكتب البايتات في ملف مؤقت على القرص
    2. نفك الضغط ونبحث عن أي ملف .shp بشكل متكرر
    3. نقرأه بـ geopandas ونعيد GeoDataFrame
    """
    try:
        with tempfile.TemporaryDirectory() as tmp:
            # حفظ الـ ZIP مؤقتاً ثم فك ضغطه
            zp = os.path.join(tmp, "upload.zip")
            with open(zp, "wb") as f:
                f.write(zip_bytes)
            with zipfile.ZipFile(zp, "r") as zf:
                zf.extractall(tmp)
 
            # البحث التكراري عن ملف .shp في كل المجلدات الفرعية
            shp_list = [
                os.path.join(r, fn)
                for r, _, files in os.walk(tmp)
                for fn in files
                if fn.lower().endswith(".shp")
            ]
 
            if not shp_list:
                st.markdown('<div class="alert alert-err">🗂 No <code>.shp</code> file found inside the ZIP — include .shp · .dbf · .shx files.</div>', unsafe_allow_html=True)
                return None
 
            return gpd.read_file(shp_list[0])
 
    except zipfile.BadZipFile:
        st.markdown('<div class="alert alert-err">📦 Not a valid ZIP archive — please re-upload a proper .zip file.</div>', unsafe_allow_html=True)
        return None
    except Exception as e:
        st.markdown(f'<div class="alert alert-err">⚠️ Shapefile load error: {e}</div>', unsafe_allow_html=True)
        return None
 
 
def load_geojson_file(geojson_bytes: bytes) -> gpd.GeoDataFrame | None:
    """
    تحميل ملف GeoJSON وتحويله إلى GeoDataFrame:
    - يتحقق من ترميز UTF-8
    - يتحقق من صحة بنية JSON
    - يحوّل النص إلى GeoDataFrame عبر io.StringIO
    """
    try:
        # فك الترميز والتحقق من صحة JSON
        text = geojson_bytes.decode("utf-8")
        json.loads(text)
        return gpd.read_file(io.StringIO(text))
    except json.JSONDecodeError:
        st.markdown('<div class="alert alert-err">🔴 Invalid GeoJSON — file contains malformed JSON.</div>', unsafe_allow_html=True)
        return None
    except UnicodeDecodeError:
        st.markdown('<div class="alert alert-err">🔡 Encoding error — please re-save the file as UTF-8.</div>', unsafe_allow_html=True)
        return None
    except Exception as e:
        st.markdown(f'<div class="alert alert-err">⚠️ GeoJSON load error: {e}</div>', unsafe_allow_html=True)
        return None
 
 
# ════════════════════════════════════════════════════════════════
# ── دالة توحيد نظام الإحداثيات بين الطبقتين ──
# تُعيّن EPSG:4326 إذا لم يكن هناك CRS، ثم تُعيد الإسقاط
# ════════════════════════════════════════════════════════════════
def unify_crs(
    gdf_left: gpd.GeoDataFrame,
    gdf_right: gpd.GeoDataFrame
) -> tuple[gpd.GeoDataFrame, gpd.GeoDataFrame]:
    """
    توحيد نظام الإحداثيات:
    - WGS84 الافتراضي للطبقات عديمة الـ CRS
    - إعادة إسقاط الطبقة اليمنى لتطابق اليسرى
    """
    if gdf_left.crs is None:
        gdf_left = gdf_left.set_crs("EPSG:4326")
    if gdf_right.crs is None:
        gdf_right = gdf_right.set_crs("EPSG:4326")
    if gdf_left.crs != gdf_right.crs:
        gdf_right = gdf_right.to_crs(gdf_left.crs)
    return gdf_left, gdf_right
 
 
# ════════════════════════════════════════════════════════════════
# ── دالة إنشاء خريطة Folium التفاعلية ──
# ثيم الألوان الزيتية والسماوية يمتد إلى الخرائط أيضاً
# ════════════════════════════════════════════════════════════════
def make_folium_map(
    gdf: gpd.GeoDataFrame,
    fill: str = "#4A5C3A",
    stroke: str = "#2E3D24",
    tiles: str = "CartoDB Voyager"
) -> folium.Map:
    """
    بناء خريطة Folium:
    - تتمركز تلقائياً على الـ bounding box للطبقة
    - تعرض tooltip بأول 3 حقول وصفية
    - تستخدم CartoDB Voyager كخريطة خلفية نظيفة
    """
    # تحويل إلى WGS84 لضمان التوافق مع Folium
    gdf_4326 = gdf.to_crs("EPSG:4326") if gdf.crs and gdf.crs.to_epsg() != 4326 else gdf
    b = gdf_4326.total_bounds  # [minx, miny, maxx, maxy]
    center = [(b[1] + b[3]) / 2, (b[0] + b[2]) / 2]
 
    # إنشاء الخريطة الأساسية
    m = folium.Map(location=center, zoom_start=11,
                   tiles=tiles, prefer_canvas=True)
 
    # اختيار أعمدة الـ tooltip (أول 3 حقول وصفية)
    tip_cols = [c for c in gdf_4326.columns if c != "geometry"][:3]
 
    # إضافة الطبقة الجغرافية مع التصميم اللوني
    folium.GeoJson(
        gdf_4326.__geo_interface__,
        style_function=lambda _: {
            "fillColor": fill,
            "color": stroke,
            "weight": 1.8,
            "fillOpacity": 0.42,
        },
        highlight_function=lambda _: {
            "fillOpacity": 0.7,
            "weight": 2.8,
            "color": stroke,
        },
        tooltip=folium.GeoJsonTooltip(
            fields=tip_cols, localize=True, sticky=False
        ),
    ).add_to(m)
 
    # ضبط الإطار ليشمل كل المعالم
    m.fit_bounds([[b[1], b[0]], [b[3], b[2]]])
    return m
 
 
# ════════════════════════════════════════════════════════════════
# ── دالة الربط المكاني ──
# تغليف geopandas.sjoin مع معالجة الأخطاء وتنظيف الأعمدة
# ════════════════════════════════════════════════════════════════
def run_spatial_join(
    gdf_l: gpd.GeoDataFrame,
    gdf_r: gpd.GeoDataFrame,
    predicate: str,
    how: str,
) -> gpd.GeoDataFrame | None:
    """
    الربط المكاني:
    - توحيد CRS أولاً
    - تنفيذ gpd.sjoin بالعلاقة والنوع المحددين
    - إزالة أعمدة index_* الزائدة من الناتج
    """
    try:
        gdf_l, gdf_r = unify_crs(gdf_l, gdf_r)
        result = gpd.sjoin(
            gdf_l, gdf_r,
            how=how,
            predicate=predicate,
            lsuffix="left",
            rsuffix="right",
        )
        # تنظيف الأعمدة الزائدة من sjoin
        drop = [c for c in result.columns if c.startswith("index_")]
        return result.drop(columns=drop, errors="ignore")
    except Exception as e:
        st.markdown(f'<div class="alert alert-err">⚠️ Spatial join failed: {e}</div>', unsafe_allow_html=True)
        return None
 
 
# ════════════════════════════════════════════════════════════════
# ── دالة الربط الوصفي ──
# نحذف الهندسة من الطبقة الثانوية ثم نُدمج جدولياً
# ════════════════════════════════════════════════════════════════
def run_attribute_join(
    gdf_l: gpd.GeoDataFrame,
    gdf_r: gpd.GeoDataFrame,
    left_field: str,
    right_field: str,
    how: str,
) -> gpd.GeoDataFrame | None:
    """
    الربط الوصفي:
    - نزيل geometry من الطبقة اليمنى (نعمل merge جدولي بحت)
    - نستعيد نوع GeoDataFrame بعد الدمج
    """
    try:
        gdf_l, gdf_r = unify_crs(gdf_l, gdf_r)
        # نحذف عمود الهندسة للدمج الجدولي
        df_r = pd.DataFrame(gdf_r.drop(columns="geometry", errors="ignore"))
        merged = gdf_l.merge(
            df_r,
            left_on=left_field,
            right_on=right_field,
            how=how,
            suffixes=("_base", "_join"),
        )
        # إعادة تحويل الناتج إلى GeoDataFrame
        if not isinstance(merged, gpd.GeoDataFrame):
            merged = gpd.GeoDataFrame(merged, geometry="geometry")
        return merged
    except KeyError as e:
        st.markdown(f'<div class="alert alert-err">🔑 Field {e} not found — check your join field selection.</div>', unsafe_allow_html=True)
        return None
    except Exception as e:
        st.markdown(f'<div class="alert alert-err">⚠️ Attribute join failed: {e}</div>', unsafe_allow_html=True)
        return None
 
 
# ════════════════════════════════════════════════════════════════
# ── دالة التصدير كـ GeoJSON ──
# تُعيد الإسقاط إلى WGS84 وتُسلسل كـ UTF-8 bytes
# ════════════════════════════════════════════════════════════════
def to_geojson_bytes(gdf: gpd.GeoDataFrame) -> bytes:
    """
    تصدير GeoDataFrame إلى GeoJSON bytes:
    - إعادة الإسقاط إلى EPSG:4326 (معيار GeoJSON الدولي)
    - ترميز الناتج كـ UTF-8
    """
    out = gdf.to_crs("EPSG:4326") if gdf.crs else gdf
    return out.to_json(ensure_ascii=False).encode("utf-8")
 
 
# ════════════════════════════════════════════════════════════════
#
#   ▓▓▓  بناء واجهة المستخدم — الشريط الجانبي  ▓▓▓
#
# ════════════════════════════════════════════════════════════════
with st.sidebar:
 
    # ── شعار التطبيق في رأس الشريط الجانبي ──
    st.markdown("""
    <div style="text-align:center;padding:20px 8px 14px;">
      <div style="font-size:36px;line-height:1;margin-bottom:8px;">🌿</div>
      <div style="font-family:'Libre Baskerville',serif;font-size:17px;
                  font-weight:700;color:#C8D5A8;letter-spacing:0.2px;">
        GeoJoin Studio
      </div>
      <div style="font-size:9px;color:rgba(148,163,184,0.55);
                  letter-spacing:1.2px;margin-top:3px;font-weight:400;">
        SPATIAL &amp; ATTRIBUTE JOIN
      </div>
    </div>
    <div style="height:1px;background:linear-gradient(90deg,
         transparent,rgba(200,213,168,0.25),transparent);margin-bottom:14px;"></div>
    """, unsafe_allow_html=True)
 
    # ════════════════════════════
    # الخطوة ① — رفع الملفين
    # ════════════════════════════
    st.markdown('<div class="sb-heading">📁 Step 1 — Upload Layers</div>', unsafe_allow_html=True)
 
    # رافع ملف Shapefile المضغوط
    left_file = st.file_uploader(
        "🌿 Base Layer — Shapefile (.zip)",
        type=["zip"],
        help="ZIP containing .shp · .dbf · .shx",
        key="sb_left",
    )
 
    # رافع ملف GeoJSON
    right_file = st.file_uploader(
        "🌊 Join Layer — GeoJSON",
        type=["geojson", "json"],
        help="UTF-8 encoded GeoJSON file",
        key="sb_right",
    )
 
    st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
 
    # ════════════════════════════
    # الخطوة ② — نوع الربط
    # ════════════════════════════
    st.markdown('<div class="sb-heading">⚙️ Step 2 — Join Method</div>', unsafe_allow_html=True)
 
    # اختيار نوع الربط: مكاني أو وصفي
    join_type = st.radio(
        "Join type",
        options=["🗺️  Spatial Join", "🔗  Attribute Join"],
        label_visibility="collapsed",
    )
 
    st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
 
    # ════════════════════════════
    # الخطوة ③ — معاملات الربط
    # ════════════════════════════
    st.markdown('<div class="sb-heading">🎛️ Step 3 — Parameters</div>', unsafe_allow_html=True)
 
    # تهيئة المتغيرات الافتراضية للمعاملات
    spatial_predicate = None
    join_how = "left"
    left_field = right_field = None
 
    if "Spatial" in join_type:
        # معاملات خاصة بالربط المكاني
        spatial_predicate = st.selectbox(
            "Spatial Predicate",
            ["intersects", "contains", "within",
             "touches", "crosses", "overlaps"],
            help="Geometric relationship to match features",
        )
        join_how = st.selectbox(
            "Join How",
            ["left", "inner", "right"],
            help="left = keep all base features",
        )
    else:
        # تنبيه: حقول الربط الوصفي ستظهر في المنطقة الرئيسية
        st.markdown(
            '<div style="font-size:11px;color:rgba(93,173,226,0.8);'
            'background:rgba(93,173,226,0.08);border:1px solid rgba(93,173,226,0.2);'
            'border-radius:8px;padding:8px 10px;line-height:1.5">'
            '💡 Join field selectors will appear in the main area once both files are loaded.</div>',
            unsafe_allow_html=True
        )
        join_how = st.selectbox(
            "Join How",
            ["left", "right", "inner", "outer"],
        )
 
    st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
 
    # ════════════════════════════
    # الخطوة ④ — زر التنفيذ
    # ════════════════════════════
    st.markdown('<div class="sb-heading">🚀 Step 4 — Run</div>', unsafe_allow_html=True)
 
    # الزر الرئيسي لتشغيل عملية الربط
    run_btn = st.button(
        "✦ Run Join Analysis",
        use_container_width=True,
        type="primary",
    )
 
    # ── تذييل الشريط الجانبي ──
    st.markdown("""
    <div style="margin-top:auto;padding-top:20px;
                border-top:1px solid rgba(200,213,168,0.1);
                text-align:center;font-size:9px;
                color:rgba(148,163,184,0.4);line-height:1.7;">
      🌿 GeoPandas · Streamlit · Folium<br>
      GIS Spatial Analysis Tool
    </div>
    """, unsafe_allow_html=True)
 
 
# ════════════════════════════════════════════════════════════════
#
#   ▓▓▓  بناء واجهة المستخدم — المنطقة الرئيسية  ▓▓▓
#
# ════════════════════════════════════════════════════════════════
 
# ── البانر الرئيسي Hero ──
st.markdown("""
<div class="hero-wrap">
  <div class="hero-title">🌿 GeoJoin <span>Studio</span></div>
  <div class="hero-subtitle">
    Upload two geographic layers, choose your join method,
    and export a production-ready GeoJSON — all in one place.
  </div>
  <div class="hero-pills">
    <span class="hero-pill">📐 Spatial Predicates</span>
    <span class="hero-pill">🔗 Attribute Join</span>
    <span class="hero-pill sky">🗺️ Shapefile + GeoJSON</span>
    <span class="hero-pill sky">⬇️ GeoJSON Export</span>
    <span class="hero-pill">🌐 Interactive Maps</span>
  </div>
</div>
""", unsafe_allow_html=True)
 
 
# ════════════════════════════════════════════════════════════════
# ── تحميل الملفات وعرض إشعارات الحالة ──
# ════════════════════════════════════════════════════════════════
 
# متغيرات الطبقات تبدأ فارغة
gdf_left = gdf_right = None
 
# تحميل الطبقة الأساسية (Shapefile)
if left_file is not None:
    with st.spinner("🌿 Loading base layer…"):
        gdf_left = load_shapefile_from_zip(left_file.read())
    if gdf_left is not None:
        crs_info = gdf_left.crs.to_epsg() if gdf_left.crs else "unknown"
        st.markdown(
            f'<div class="alert alert-ok">'
            f'✅ <b>Base layer ready</b> — '
            f'{len(gdf_left):,} features · '
            f'{len(gdf_left.columns)-1} fields · '
            f'CRS: EPSG:{crs_info}</div>',
            unsafe_allow_html=True
        )
 
# تحميل الطبقة الثانوية (GeoJSON)
if right_file is not None:
    with st.spinner("🌊 Loading join layer…"):
        gdf_right = load_geojson_file(right_file.read())
    if gdf_right is not None:
        crs_info2 = gdf_right.crs.to_epsg() if gdf_right.crs else "unknown"
        st.markdown(
            f'<div class="alert alert-ok">'
            f'✅ <b>Join layer ready</b> — '
            f'{len(gdf_right):,} features · '
            f'{len(gdf_right.columns)-1} fields · '
            f'CRS: EPSG:{crs_info2}</div>',
            unsafe_allow_html=True
        )
 
 
# ════════════════════════════════════════════════════════════════
# ── معاينة الطبقتين — خريطة + جدول ──
# ════════════════════════════════════════════════════════════════
 
if gdf_left is not None or gdf_right is not None:
 
    # خط فاصل زخرفي
    st.markdown('<div class="map-divider"></div>', unsafe_allow_html=True)
 
    # بطاقة قسم معاينة الطبقتين
    st.markdown("""
    <div class="panel dual-accent">
      <div class="panel-title">🗂 Layer Preview</div>
      <div class="panel-desc">Interactive map and attribute table for each uploaded layer</div>
    </div>
    """, unsafe_allow_html=True)
 
    # عمودان جانبيان لعرض الطبقتين معاً
    c1, c2 = st.columns(2, gap="medium")
 
    with c1:
        # ── معاينة الطبقة الأساسية (زيتي) ──
        st.markdown('<div class="map-tag map-tag-olive">🌿 Base Layer — Left</div>', unsafe_allow_html=True)
 
        if gdf_left is not None:
            # رسم الخريطة بألوان زيتية
            try:
                m_left = make_folium_map(
                    gdf_left,
                    fill="#4A5C3A",
                    stroke="#2E3D24"
                )
                st_folium(m_left, width="100%", height=290, key="map_l")
            except Exception:
                st.warning("⚠️ Map preview unavailable")
 
            # جدول معاينة البيانات
            st.markdown("**Attributes — first 5 rows**")
            st.dataframe(
                gdf_left.drop(columns="geometry").head(5),
                use_container_width=True,
                height=190,
            )
            st.caption(f"📊 {len(gdf_left):,} features · {len(gdf_left.columns)-1} columns")
        else:
            st.markdown('<div class="alert alert-info">⬆️ Upload a Shapefile ZIP to preview the base layer.</div>', unsafe_allow_html=True)
 
    with c2:
        # ── معاينة الطبقة الثانوية (سماوي) ──
        st.markdown('<div class="map-tag map-tag-sky">🌊 Join Layer — Right</div>', unsafe_allow_html=True)
 
        if gdf_right is not None:
            # رسم الخريطة بألوان سماوية
            try:
                m_right = make_folium_map(
                    gdf_right,
                    fill="#2E86C1",
                    stroke="#1B4F72"
                )
                st_folium(m_right, width="100%", height=290, key="map_r")
            except Exception:
                st.warning("⚠️ Map preview unavailable")
 
            # جدول معاينة البيانات
            st.markdown("**Attributes — first 5 rows**")
            st.dataframe(
                gdf_right.drop(columns="geometry").head(5),
                use_container_width=True,
                height=190,
            )
            st.caption(f"📊 {len(gdf_right):,} features · {len(gdf_right.columns)-1} columns")
        else:
            st.markdown('<div class="alert alert-info">⬆️ Upload a GeoJSON file to preview the join layer.</div>', unsafe_allow_html=True)
 
 
# ════════════════════════════════════════════════════════════════
# ── إعدادات الربط الوصفي — تظهر فقط عند اختيار Attribute Join ──
# ════════════════════════════════════════════════════════════════
 
if "Attribute" in join_type and gdf_left is not None and gdf_right is not None:
 
    st.markdown('<div class="map-divider"></div>', unsafe_allow_html=True)
 
    # بطاقة اختيار حقول الربط الوصفي
    st.markdown("""
    <div class="panel sky-accent">
      <div class="panel-title">🔗 Attribute Join — Field Selection</div>
      <div class="panel-desc">Choose the matching field from each layer</div>
    </div>
    """, unsafe_allow_html=True)
 
    # استخراج قوائم الأعمدة من كل طبقة
    left_cols  = [c for c in gdf_left.columns  if c != "geometry"]
    right_cols = [c for c in gdf_right.columns if c != "geometry"]
 
    # ثلاثة أعمدة: حقل اليسار، حقل اليمين، ملخص الإعداد
    fa, fb, fc = st.columns(3)
    with fa:
        left_field  = st.selectbox("🌿 Base layer field",  left_cols,  key="attr_lf")
    with fb:
        right_field = st.selectbox("🌊 Join layer field", right_cols, key="attr_rf")
    with fc:
        # عرض ملخص الإعداد المختار
        st.markdown(
            f'<div style="padding:8px 12px;background:var(--sky-xlt);'
            f'border:1.5px solid var(--sky-lt);border-radius:10px;'
            f'font-size:12px;color:var(--sky-dk);margin-top:28px">'
            f'Join mode: <b>{join_how}</b><br>'
            f'<span style="font-size:10px;opacity:0.7">Change in sidebar ↩</span></div>',
            unsafe_allow_html=True
        )
 
 
# ════════════════════════════════════════════════════════════════
# ── تنفيذ الربط وعرض النتائج ──
# ════════════════════════════════════════════════════════════════
 
if run_btn:
 
    # التحقق من اكتمال الملفين قبل التشغيل
    if gdf_left is None or gdf_right is None:
        st.markdown(
            '<div class="alert alert-err">'
            '🚫 Please upload <b>both layers</b> before running the join.</div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown('<div class="map-divider"></div>', unsafe_allow_html=True)
 
        # ── عنوان قسم النتائج ──
        st.markdown("""
        <div class="panel dual-accent">
          <div class="panel-title">✦ Join Results</div>
          <div class="panel-desc">Output layer — statistics, interactive map, full table and GeoJSON export</div>
        </div>
        """, unsafe_allow_html=True)
 
        result_gdf = None
 
        # تشغيل نوع الربط المختار
        with st.spinner("⚙️ Running join analysis…"):
            if "Spatial" in join_type:
                result_gdf = run_spatial_join(
                    gdf_left.copy(), gdf_right.copy(),
                    predicate=spatial_predicate,
                    how=join_how,
                )
            else:
                if left_field and right_field:
                    result_gdf = run_attribute_join(
                        gdf_left.copy(), gdf_right.copy(),
                        left_field=left_field,
                        right_field=right_field,
                        how=join_how,
                    )
                else:
                    st.markdown(
                        '<div class="alert alert-err">'
                        '🔑 Please select join fields for the Attribute Join.</div>',
                        unsafe_allow_html=True
                    )
 
        if result_gdf is not None:
 
            n_rows = len(result_gdf)
            n_cols = len(result_gdf.columns) - 1  # بدون عمود الهندسة
 
            # ── حالة لا تطابق ──
            if n_rows == 0:
                st.markdown("""
                <div class="alert alert-err">
                  🔍 <b>No matching features found.</b><br>
                  Try switching the spatial predicate (e.g. <i>intersects</i> instead of <i>within</i>),
                  or verify that both layers cover the same geographic area.
                </div>
                """, unsafe_allow_html=True)
 
            else:
                # ── بطاقات الإحصائيات الثلاث ──
                predicate_display = (
                    spatial_predicate if "Spatial" in join_type
                    else f"{left_field} ↔ {right_field}"
                )
 
                st.markdown(f"""
                <div class="stats-grid">
                  <div class="stat-box">
                    <div class="stat-big">{n_rows:,}</div>
                    <div class="stat-lbl">🎯 Matched Features</div>
                  </div>
                  <div class="stat-box">
                    <div class="stat-big sky">{n_cols}</div>
                    <div class="stat-lbl">📌 Result Columns</div>
                  </div>
                  <div class="stat-box">
                    <div class="stat-val">{predicate_display}</div>
                    <div class="stat-lbl">🔮 Join Predicate</div>
                  </div>
                </div>
                """, unsafe_allow_html=True)
 
                # ── خريطة طبقة النتيجة ──
                st.markdown(
                    '<div class="map-tag map-tag-result">✦ Result Layer</div>',
                    unsafe_allow_html=True
                )
 
                try:
                    # الخريطة الناتجة بلون ذهبي دافئ ليتميّز عن الطبقتين
                    m_res = make_folium_map(
                        result_gdf,
                        fill="#9B7950",
                        stroke="#5D4037",
                        tiles="CartoDB Voyager"
                    )
                    st_folium(m_res, width="100%", height=400, key="map_res")
                except Exception:
                    st.info("Map preview not available for this geometry type.")
 
                st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
 
                # ── جدول النتائج الكامل ──
                st.markdown("**📋 Full Result Attribute Table**")
                display_df = result_gdf.drop(columns="geometry", errors="ignore")
                st.dataframe(display_df, use_container_width=True, height=320)
 
                # ── منطقة التصدير ──
                geojson_bytes = to_geojson_bytes(result_gdf)
 
                st.markdown(f"""
                <div class="export-zone">
                  <div>
                    <div class="export-label">⬇️ Export Result</div>
                    <div style="font-size:11px;color:var(--sky-dk);opacity:0.7;margin-top:2px">
                      Projected to EPSG:4326 · ~{len(geojson_bytes)//1024} KB
                    </div>
                  </div>
                  <span class="format-badge">📄 GeoJSON</span>
                </div>
                """, unsafe_allow_html=True)
 
                # زر تنزيل GeoJSON
                st.download_button(
                    label="⬇️  Download geojoin_result.geojson",
                    data=geojson_bytes,
                    file_name="geojoin_result.geojson",
                    mime="application/geo+json",
                    use_container_width=True,
                )
 
# ════════════════════════════════════════════════════════════════
# ── رسالة الترحيب عند فتح التطبيق لأول مرة ──
# ════════════════════════════════════════════════════════════════
else:
    if gdf_left is None and gdf_right is None:
        st.markdown("""
        <div class="alert alert-info" style="font-size:14px;line-height:1.8;">
          <div>
            <b>👋 Welcome to GeoJoin Studio!</b><br><br>
            Get started in four steps:<br>
            &nbsp;&nbsp;① Upload your <b>Base Layer</b> (Shapefile ZIP) from the sidebar<br>
            &nbsp;&nbsp;② Upload your <b>Join Layer</b> (GeoJSON) from the sidebar<br>
            &nbsp;&nbsp;③ Select your join method and parameters<br>
            &nbsp;&nbsp;④ Click <b>✦ Run Join Analysis</b> — then export your result as GeoJSON 🌿
          </div>
        </div>
        """, unsafe_allow_html=True)
        