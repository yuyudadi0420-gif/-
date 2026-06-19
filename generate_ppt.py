"""生成智慧零售交易系统需求分析 PPT"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import copy

# ── 配色方案 ──────────────────────────────────────────────────
PRIMARY     = RGBColor(0x4F, 0x46, 0xE5)   # 靛蓝
PRIMARY_DK  = RGBColor(0x37, 0x30, 0xA3)   # 深靛蓝
ACCENT      = RGBColor(0x06, 0xB6, 0xD4)   # 青色
SUCCESS     = RGBColor(0x16, 0xA3, 0x4A)   # 绿色
WARNING     = RGBColor(0xD9, 0x77, 0x06)   # 橙色
DANGER      = RGBColor(0xDC, 0x26, 0x26)   # 红色
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)
DARK        = RGBColor(0x1F, 0x29, 0x37)
GRAY        = RGBColor(0x6B, 0x72, 0x80)
LIGHT_BG    = RGBColor(0xF0, 0xF4, 0xFF)
CARD_BG     = RGBColor(0xEE, 0xF2, 0xFF)

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)

W = prs.slide_width
H = prs.slide_height

# ── 工具函数 ──────────────────────────────────────────────────

def add_rect(slide, x, y, w, h, fill=None, line=None, line_w=Pt(0)):
    from pptx.util import Emu
    shape = slide.shapes.add_shape(1, x, y, w, h)  # MSO_SHAPE_TYPE.RECTANGLE=1
    if fill:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    else:
        shape.fill.background()
    shape.line.width = line_w
    if line:
        shape.line.color.rgb = line
    else:
        shape.line.fill.background()
    return shape


def add_text(slide, text, x, y, w, h, size=18, bold=False, color=DARK,
             align=PP_ALIGN.LEFT, wrap=True, italic=False):
    txb = slide.shapes.add_textbox(x, y, w, h)
    txb.word_wrap = wrap
    tf = txb.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = "微软雅黑"
    return txb


def add_para(tf, text, size=14, bold=False, color=DARK, align=PP_ALIGN.LEFT,
             space_before=Pt(4), bullet=None):
    from pptx.util import Pt
    p = tf.add_paragraph()
    p.alignment = align
    p.space_before = space_before
    if bullet:
        p.text = bullet + " " + text
    else:
        p.text = text
    for run in p.runs:
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
        run.font.name = "微软雅黑"
    return p


def slide_bg(slide, color=WHITE):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_slide(prs, layout_idx=6):
    layout = prs.slide_layouts[layout_idx]  # blank
    return prs.slides.add_slide(layout)


def header_bar(slide, title, subtitle=None):
    """蓝色顶部标题栏"""
    add_rect(slide, 0, 0, W, Inches(1.2), fill=PRIMARY)
    add_text(slide, title, Inches(0.4), Inches(0.18), Inches(10), Inches(0.6),
             size=28, bold=True, color=WHITE)
    if subtitle:
        add_text(slide, subtitle, Inches(0.4), Inches(0.72), Inches(9), Inches(0.4),
                 size=14, color=RGBColor(0xC7, 0xD2, 0xFE))
    # 右侧装饰线
    add_rect(slide, W - Inches(0.08), 0, Inches(0.08), Inches(1.2), fill=ACCENT)


def footer(slide, page_no, total=14):
    add_rect(slide, 0, H - Inches(0.35), W, Inches(0.35), fill=PRIMARY_DK)
    add_text(slide, "智慧零售交易系统  |  需求分析报告",
             Inches(0.3), H - Inches(0.32), Inches(8), Inches(0.3),
             size=9, color=RGBColor(0xC7, 0xD2, 0xFE))
    add_text(slide, f"{page_no} / {total}",
             W - Inches(1.2), H - Inches(0.32), Inches(1.0), Inches(0.3),
             size=9, color=RGBColor(0xC7, 0xD2, 0xFE), align=PP_ALIGN.RIGHT)


def icon_card(slide, x, y, w, h, icon, title, body_lines, bg=CARD_BG, title_color=PRIMARY):
    add_rect(slide, x, y, w, h, fill=bg, line=PRIMARY, line_w=Pt(1))
    add_text(slide, icon, x + Inches(0.12), y + Inches(0.1), Inches(0.5), Inches(0.5), size=22)
    add_text(slide, title, x + Inches(0.55), y + Inches(0.12), w - Inches(0.65),
             Inches(0.38), size=13, bold=True, color=title_color)
    ty = y + Inches(0.55)
    for line in body_lines:
        add_text(slide, line, x + Inches(0.2), ty, w - Inches(0.3),
                 Inches(0.3), size=11, color=GRAY)
        ty += Inches(0.28)


# ═══════════════════════════════════════════════════════════════
# SLIDE 1 — 封面
# ═══════════════════════════════════════════════════════════════
slide = add_slide(prs)
slide_bg(slide, PRIMARY_DK)

# 顶部渐变装饰带
add_rect(slide, 0, 0, W, Inches(0.12), fill=ACCENT)

# 主标题背景卡片
add_rect(slide, Inches(0.8), Inches(1.2), Inches(11.7), Inches(4.5),
         fill=RGBColor(0x31, 0x2E, 0x81))

# Logo 图标
add_text(slide, "🏪", Inches(1.4), Inches(1.4), Inches(1.2), Inches(1.0), size=54)

# 主标题
add_text(slide, "智慧零售交易系统", Inches(2.6), Inches(1.5), Inches(9), Inches(0.9),
         size=40, bold=True, color=WHITE)

# 副标题
add_text(slide, "需求分析报告  ·  Software Requirements Specification",
         Inches(2.6), Inches(2.5), Inches(9), Inches(0.5),
         size=16, color=RGBColor(0xC7, 0xD2, 0xFE))

# 分割线
add_rect(slide, Inches(2.6), Inches(3.15), Inches(8), Inches(0.04), fill=ACCENT)

# 要点
items = [("🎯 系统定位", "面向中小型零售门店的一体化智能管理平台"),
         ("💻 技术架构", "FastAPI + React + SQLite  全栈实现"),
         ("📋 文档版本", "V1.0   2026年6月")]
for i, (k, v) in enumerate(items):
    add_text(slide, k, Inches(2.6), Inches(3.4 + i * 0.55),
             Inches(2.4), Inches(0.4), size=13, bold=True, color=ACCENT)
    add_text(slide, v, Inches(5.0), Inches(3.4 + i * 0.55),
             Inches(6.5), Inches(0.4), size=13, color=RGBColor(0xE0, 0xE7, 0xFF))

# 底部条
add_rect(slide, 0, H - Inches(0.5), W, Inches(0.5), fill=RGBColor(0x1E, 0x1B, 0x6B))
add_text(slide, "CONFIDENTIAL  ·  智慧零售团队  ·  2026",
         Inches(0.4), H - Inches(0.42), Inches(12), Inches(0.35),
         size=10, color=RGBColor(0x81, 0x8C, 0xF8), align=PP_ALIGN.CENTER)


# ═══════════════════════════════════════════════════════════════
# SLIDE 2 — 目录
# ═══════════════════════════════════════════════════════════════
slide = add_slide(prs)
slide_bg(slide, WHITE)
header_bar(slide, "目  录", "CONTENTS")
footer(slide, 2)

toc = [
    ("01", "项目背景与目标",    "行业痛点 · 建设目标 · 预期收益"),
    ("02", "用户角色分析",      "角色定义 · 使用场景 · 权限划分"),
    ("03", "功能需求总览",      "六大核心模块功能清单"),
    ("04", "收银台模块",        "POS 流程 · 支付方式 · 操作规范"),
    ("05", "商品与库存管理",    "商品 CRUD · 库存预警 · 盘点流程"),
    ("06", "报表与数据分析",    "销售报表 · 利润分析 · 图表看板"),
    ("07", "非功能性需求",      "性能 · 安全 · 可用性 · 扩展性"),
    ("08", "技术架构与选型",    "前后端分离 · 数据库 · 部署方案"),
    ("09", "数据流与接口规范",  "API 设计 · 数据模型 · 接口清单"),
    ("10", "开发计划与里程碑",  "阶段划分 · 时间线 · 验收标准"),
]

cols = [toc[:5], toc[5:]]
for ci, col in enumerate(cols):
    cx = Inches(0.5 + ci * 6.5)
    for ri, (num, title, desc) in enumerate(col):
        ry = Inches(1.5 + ri * 1.1)
        add_rect(slide, cx, ry, Inches(0.55), Inches(0.55),
                 fill=PRIMARY)
        add_text(slide, num, cx + Inches(0.05), ry + Inches(0.08),
                 Inches(0.45), Inches(0.4), size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_text(slide, title, cx + Inches(0.65), ry + Inches(0.05),
                 Inches(5.2), Inches(0.3), size=13, bold=True, color=DARK)
        add_text(slide, desc, cx + Inches(0.65), ry + Inches(0.35),
                 Inches(5.2), Inches(0.25), size=10, color=GRAY)


# ═══════════════════════════════════════════════════════════════
# SLIDE 3 — 项目背景与目标
# ═══════════════════════════════════════════════════════════════
slide = add_slide(prs)
slide_bg(slide, WHITE)
header_bar(slide, "01  项目背景与目标", "Project Background & Objectives")
footer(slide, 3)

# 左列：痛点
add_rect(slide, Inches(0.4), Inches(1.35), Inches(3.8), Inches(5.7), fill=RGBColor(0xFF, 0xF7, 0xED))
add_text(slide, "⚠️  行业痛点", Inches(0.55), Inches(1.45), Inches(3.5), Inches(0.4),
         size=14, bold=True, color=WARNING)
pains = [
    "手工记账效率低、易出错",
    "库存信息滞后，频繁缺货或积压",
    "缺乏销售数据，经营决策凭感觉",
    "多人收银账目混乱，难以核对",
    "促销优惠管理混乱，利润不透明",
]
for i, p in enumerate(pains):
    add_text(slide, f"✗  {p}", Inches(0.6), Inches(1.95 + i * 0.72),
             Inches(3.5), Inches(0.6), size=12, color=RGBColor(0x92, 0x40, 0x0E))

# 中列：目标
add_rect(slide, Inches(4.45), Inches(1.35), Inches(4.2), Inches(5.7), fill=LIGHT_BG)
add_text(slide, "🎯  建设目标", Inches(4.6), Inches(1.45), Inches(3.8), Inches(0.4),
         size=14, bold=True, color=PRIMARY)
goals = [
    ("数字化收银", "取代手工流程，支持多种支付"),
    ("实时库存", "自动扣减，低库存预警提醒"),
    ("数据驱动", "日/月报表，辅助采购决策"),
    ("多角色管理", "收银员/管理员权限分离"),
    ("利润可视", "进销差价实时计算与展示"),
]
for i, (t, d) in enumerate(goals):
    add_text(slide, f"✓  {t}", Inches(4.65), Inches(1.92 + i * 0.72),
             Inches(3.8), Inches(0.3), size=12, bold=True, color=PRIMARY)
    add_text(slide, f"    {d}", Inches(4.65), Inches(2.2 + i * 0.72),
             Inches(3.8), Inches(0.3), size=10, color=GRAY)

# 右列：收益
add_rect(slide, Inches(8.9), Inches(1.35), Inches(4.0), Inches(5.7), fill=RGBColor(0xF0, 0xFD, 0xF4))
add_text(slide, "📈  预期收益", Inches(9.05), Inches(1.45), Inches(3.6), Inches(0.4),
         size=14, bold=True, color=SUCCESS)
benefits = [
    ("收银效率", "↑ 60%", "扫码+自动算价"),
    ("库存差错", "↓ 80%", "实时同步扣减"),
    ("对账时间", "↓ 90%", "系统自动汇总"),
    ("利润透明度", "↑ 100%", "进销价全程可视"),
    ("决策准确度", "↑ 40%", "数据报表支撑"),
]
for i, (label, val, note) in enumerate(benefits):
    add_text(slide, label, Inches(9.05), Inches(1.92 + i * 0.72),
             Inches(1.5), Inches(0.3), size=11, color=DARK)
    add_text(slide, val, Inches(10.55), Inches(1.88 + i * 0.72),
             Inches(1.0), Inches(0.38), size=14, bold=True, color=SUCCESS)
    add_text(slide, note, Inches(9.05), Inches(2.22 + i * 0.72),
             Inches(2.5), Inches(0.28), size=9, color=GRAY)


# ═══════════════════════════════════════════════════════════════
# SLIDE 4 — 用户角色分析
# ═══════════════════════════════════════════════════════════════
slide = add_slide(prs)
slide_bg(slide, WHITE)
header_bar(slide, "02  用户角色分析", "User Role Analysis")
footer(slide, 4)

roles = [
    ("👨‍💼", "店长 / 管理员", PRIMARY,
     ["管理所有商品信息及价格", "查看全部销售报表与利润",
      "库存盘点与调整审批", "管理员工账号权限", "系统数据导出与备份"]),
    ("🧑‍💻", "收银员", SUCCESS,
     ["操作 POS 收银台结账", "查看当班销售汇总",
      "处理退款与优惠", "打印小票（可选）", "查询商品库存"]),
    ("📦", "仓库管理员", WARNING,
     ["录入入库单与出库单", "查看库存预警列表",
      "执行库存盘点操作", "查看库存变动记录", "商品条码打印"]),
    ("👤", "供应商（外部）", GRAY,
     ["接收采购订单通知", "确认发货信息",
      "查看历史合作订单", "（未来版本扩展）", ""]),
]

for i, (icon, name, color, perms) in enumerate(roles):
    x = Inches(0.3 + i * 3.25)
    # 卡片
    add_rect(slide, x, Inches(1.4), Inches(3.1), Inches(5.65), fill=CARD_BG, line=color, line_w=Pt(1.5))
    # 顶部色条
    add_rect(slide, x, Inches(1.4), Inches(3.1), Inches(0.45), fill=color)
    add_text(slide, name, x + Inches(0.08), Inches(1.44), Inches(2.9), Inches(0.38),
             size=13, bold=True, color=WHITE)
    add_text(slide, icon, x + Inches(1.1), Inches(1.95), Inches(1.0), Inches(0.75), size=36, align=PP_ALIGN.CENTER)
    for j, perm in enumerate(perms):
        if perm:
            add_text(slide, f"• {perm}", x + Inches(0.15), Inches(2.85 + j * 0.72),
                     Inches(2.8), Inches(0.6), size=11, color=DARK)


# ═══════════════════════════════════════════════════════════════
# SLIDE 5 — 功能需求总览
# ═══════════════════════════════════════════════════════════════
slide = add_slide(prs)
slide_bg(slide, WHITE)
header_bar(slide, "03  功能需求总览", "Functional Requirements Overview")
footer(slide, 5)

modules = [
    ("📊", "仪表盘",   PRIMARY,  ["今日/月度销售额统计", "库存预警提示", "近7天趋势折线图", "热销商品排行"]),
    ("🛒", "收银台POS", SUCCESS,  ["商品快速搜索/扫码", "购物车管理", "多种支付方式", "折扣优惠处理"]),
    ("📦", "商品管理", WARNING,  ["商品新增/编辑/下架", "条码绑定", "分类管理", "批量导入（规划）"]),
    ("🏬", "库存管理", DANGER,   ["实时库存查看", "入库/出库操作", "低库存预警", "变动记录追踪"]),
    ("📋", "交易记录", ACCENT,   ["历史订单列表", "交易明细查看", "支付方式统计", "今日汇总"]),
    ("📈", "数据报表", PRIMARY_DK,["销售趋势图表", "分类占比饼图", "商品利润分析", "毛利率计算"]),
]

for i, (icon, name, color, feats) in enumerate(modules):
    row, col = divmod(i, 3)
    x = Inches(0.3 + col * 4.35)
    y = Inches(1.4 + row * 2.95)
    add_rect(slide, x, y, Inches(4.15), Inches(2.75), fill=WHITE, line=color, line_w=Pt(1.2))
    add_rect(slide, x, y, Inches(4.15), Inches(0.5), fill=color)
    add_text(slide, f"{icon}  {name}", x + Inches(0.12), y + Inches(0.08),
             Inches(3.8), Inches(0.38), size=14, bold=True, color=WHITE)
    for j, f in enumerate(feats):
        add_text(slide, f"✓ {f}", x + Inches(0.15), y + Inches(0.62 + j * 0.5),
                 Inches(3.8), Inches(0.44), size=11, color=DARK)


# ═══════════════════════════════════════════════════════════════
# SLIDE 6 — 收银台模块详细需求
# ═══════════════════════════════════════════════════════════════
slide = add_slide(prs)
slide_bg(slide, WHITE)
header_bar(slide, "04  收银台模块（POS）", "Point of Sale Module")
footer(slide, 6)

# 流程图
steps = ["选择商品", "加入购物车", "确认数量", "输入优惠", "选择支付", "完成结账"]
colors_step = [PRIMARY, PRIMARY, SUCCESS, WARNING, ACCENT, SUCCESS]
for i, (s, c) in enumerate(zip(steps, colors_step)):
    sx = Inches(0.35 + i * 2.15)
    add_rect(slide, sx, Inches(1.45), Inches(1.8), Inches(0.65), fill=c)
    add_text(slide, f"{i+1}. {s}", sx + Inches(0.05), Inches(1.52),
             Inches(1.7), Inches(0.5), size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    if i < len(steps) - 1:
        add_text(slide, "→", Inches(0.35 + i * 2.15 + 1.82), Inches(1.52),
                 Inches(0.28), Inches(0.5), size=16, bold=True, color=PRIMARY, align=PP_ALIGN.CENTER)

# 详细需求
reqs = [
    ("商品检索",    "支持商品名称模糊搜索；支持条码扫描快速定位商品"),
    ("购物车",      "支持调整数量（+/-）；单品删除；一键清空购物车"),
    ("价格计算",    "自动计算小计与合计；输入优惠金额后实时更新应付"),
    ("支付方式",    "现金 / 微信 / 支付宝 / 银行卡，支持混合支付（规划）"),
    ("库存联动",    "结账成功后自动扣减对应商品库存数量"),
    ("交易记录",    "生成唯一交易单号，记录商品、金额、收银员、时间"),
    ("异常处理",    "库存不足时实时提示；网络断开时本地缓存（规划）"),
    ("操作权限",    "收银员仅可操作当班交易，退款需管理员确认"),
]
for i, (title, desc) in enumerate(reqs):
    row, col = divmod(i, 2)
    x = Inches(0.3 + col * 6.5)
    y = Inches(2.35 + row * 1.2)
    add_rect(slide, x, y, Inches(6.2), Inches(1.05), fill=CARD_BG, line=PRIMARY, line_w=Pt(0.8))
    add_text(slide, title, x + Inches(0.15), y + Inches(0.08), Inches(5.8), Inches(0.32),
             size=12, bold=True, color=PRIMARY)
    add_text(slide, desc, x + Inches(0.15), y + Inches(0.42), Inches(5.8), Inches(0.55),
             size=11, color=DARK)


# ═══════════════════════════════════════════════════════════════
# SLIDE 7 — 商品与库存管理
# ═══════════════════════════════════════════════════════════════
slide = add_slide(prs)
slide_bg(slide, WHITE)
header_bar(slide, "05  商品与库存管理", "Product & Inventory Management")
footer(slide, 7)

# 商品管理
add_rect(slide, Inches(0.3), Inches(1.4), Inches(6.1), Inches(5.6), fill=LIGHT_BG)
add_rect(slide, Inches(0.3), Inches(1.4), Inches(6.1), Inches(0.48), fill=PRIMARY)
add_text(slide, "📦  商品管理需求", Inches(0.45), Inches(1.47), Inches(5.8), Inches(0.38),
         size=15, bold=True, color=WHITE)
prod_reqs = [
    ("新增商品", "名称、条码、分类、售价、进价、单位、库存初始值"),
    ("编辑商品", "支持修改所有字段；条码唯一性校验"),
    ("下架商品", "软删除，保留历史销售记录"),
    ("商品分类", "新增/修改/删除分类；按分类筛选"),
    ("条码支持", "绑定 EAN-13/Code128 条码；扫码快速检索"),
    ("批量导入", "（规划）Excel 模板批量录入商品信息"),
    ("价格管理", "售价与进价独立维护；价格变更历史记录"),
    ("库存初始", "建档时录入初始库存；与库存模块联动"),
]
for i, (t, d) in enumerate(prod_reqs):
    y = Inches(2.02 + i * 0.62)
    add_text(slide, f"▸ {t}", Inches(0.45), y, Inches(1.5), Inches(0.3),
             size=11, bold=True, color=PRIMARY_DK)
    add_text(slide, d, Inches(1.95), y, Inches(4.3), Inches(0.52), size=10, color=DARK)

# 库存管理
add_rect(slide, Inches(6.6), Inches(1.4), Inches(6.4), Inches(5.6), fill=RGBColor(0xF0, 0xFD, 0xF4))
add_rect(slide, Inches(6.6), Inches(1.4), Inches(6.4), Inches(0.48), fill=SUCCESS)
add_text(slide, "🏬  库存管理需求", Inches(6.75), Inches(1.47), Inches(6.0), Inches(0.38),
         size=15, bold=True, color=WHITE)
inv_reqs = [
    ("库存查看", "实时展示所有商品当前库存量"),
    ("入库操作", "录入数量、供应商、备注；自动累加库存"),
    ("出库操作", "录入出库数量与原因；库存自动扣减"),
    ("盘点调整", "直接设置实际库存，系统记录差异"),
    ("低库存预警", "库存 ≤ 预警线时标红显示，仪表盘提示"),
    ("变动记录", "完整记录每次库存变化的时间、类型、操作人"),
    ("库存价值", "按进价计算当前库存总价值"),
    ("预警设置", "每个商品可单独设置最低库存预警线"),
]
for i, (t, d) in enumerate(inv_reqs):
    y = Inches(2.02 + i * 0.62)
    add_text(slide, f"▸ {t}", Inches(6.75), y, Inches(1.5), Inches(0.3),
             size=11, bold=True, color=SUCCESS)
    add_text(slide, d, Inches(8.25), y, Inches(4.6), Inches(0.52), size=10, color=DARK)


# ═══════════════════════════════════════════════════════════════
# SLIDE 8 — 数据报表需求
# ═══════════════════════════════════════════════════════════════
slide = add_slide(prs)
slide_bg(slide, WHITE)
header_bar(slide, "06  报表与数据分析", "Reports & Data Analytics")
footer(slide, 8)

reports = [
    ("📈", "销售趋势图", PRIMARY,
     "展示近7/14/30/90天每日销售额与订单数，折线图可视化，支持区间切换。",
     ["每日销售额 · 订单量折线", "时间区间快速切换", "数据导出（规划）"]),
    ("🥧", "分类占比分析", ACCENT,
     "按商品分类统计销售额占比，饼图展示，识别核心品类贡献度。",
     ["饼图 / 环形图展示", "各分类销售额排名", "占比百分比标注"]),
    ("🏆", "热销商品榜", WARNING,
     "按周期内销售额或销量排名，展示 TOP 10 热销商品，支持横向柱状图。",
     ["销售额/销量双维排名", "支持时间区间过滤", "商品图表对比展示"]),
    ("💹", "利润分析", SUCCESS,
     "逐商品计算销售额、成本与毛利润，展示毛利率，识别高低利润品。",
     ["逐商品毛利润明细", "毛利率百分比计算", "亏损商品红色预警"]),
    ("📋", "交易汇总", DANGER,
     "今日/本月交易总数、总金额、优惠合计、客单价等关键指标一览。",
     ["今日 / 本月双周期", "客单价自动计算", "支付方式分布统计"]),
    ("🔍", "库存价值报表", PRIMARY_DK,
     "按品类统计当前库存的账面价值（进价），辅助资产核查与采购预算。",
     ["按分类汇总库存价值", "缺货/低库商品清单", "库存周转率（规划）"]),
]

for i, (icon, title, color, desc, points) in enumerate(reports):
    row, col = divmod(i, 3)
    x = Inches(0.25 + col * 4.35)
    y = Inches(1.4 + row * 2.95)
    add_rect(slide, x, y, Inches(4.1), Inches(2.75), fill=WHITE, line=color, line_w=Pt(1.2))
    add_rect(slide, x, y, Inches(4.1), Inches(0.5), fill=color)
    add_text(slide, f"{icon} {title}", x + Inches(0.12), y + Inches(0.08),
             Inches(3.8), Inches(0.38), size=13, bold=True, color=WHITE)
    add_text(slide, desc, x + Inches(0.12), y + Inches(0.58),
             Inches(3.8), Inches(0.75), size=10, color=DARK)
    for j, pt in enumerate(points):
        add_text(slide, f"• {pt}", x + Inches(0.12), y + Inches(1.38 + j * 0.42),
                 Inches(3.8), Inches(0.38), size=10, color=GRAY)


# ═══════════════════════════════════════════════════════════════
# SLIDE 9 — 非功能性需求
# ═══════════════════════════════════════════════════════════════
slide = add_slide(prs)
slide_bg(slide, WHITE)
header_bar(slide, "07  非功能性需求", "Non-Functional Requirements")
footer(slide, 9)

nfrs = [
    ("⚡", "性能",   PRIMARY,  [
        "页面首屏加载 < 2 秒",
        "API 接口响应 < 500ms",
        "支持 10 个并发用户",
        "SQLite 支持 100 万条记录",
    ]),
    ("🔒", "安全性", DANGER,   [
        "用户密码加密存储（规划）",
        "API 接口权限校验",
        "操作日志完整记录",
        "数据库文件访问控制",
    ]),
    ("🖥️", "易用性", SUCCESS,  [
        "零培训上手，界面简洁",
        "中文全界面，无语言障碍",
        "键盘快捷操作支持",
        "移动端响应式布局（规划）",
    ]),
    ("🔧", "可维护性", WARNING, [
        "前后端分离，独立部署",
        "API 文档自动生成（/docs）",
        "数据库迁移脚本化",
        "模块化代码结构",
    ]),
    ("📦", "可扩展性", ACCENT,  [
        "分类/商品无上限扩展",
        "支持切换 PostgreSQL",
        "插件式功能模块设计",
        "RESTful API 开放集成",
    ]),
    ("💾", "可靠性", PRIMARY_DK,[
        "数据库自动事务保护",
        "操作失败自动回滚",
        "本地文件备份机制",
        "每日数据导出（规划）",
    ]),
]

for i, (icon, title, color, items) in enumerate(nfrs):
    row, col = divmod(i, 3)
    x = Inches(0.25 + col * 4.35)
    y = Inches(1.4 + row * 2.95)
    add_rect(slide, x, y, Inches(4.1), Inches(2.75), fill=CARD_BG, line=color, line_w=Pt(1.5))
    add_text(slide, f"{icon}  {title}", x + Inches(0.15), y + Inches(0.12),
             Inches(3.8), Inches(0.45), size=16, bold=True, color=color)
    for j, item in enumerate(items):
        add_text(slide, f"✓  {item}", x + Inches(0.2), y + Inches(0.7 + j * 0.5),
                 Inches(3.7), Inches(0.45), size=11, color=DARK)


# ═══════════════════════════════════════════════════════════════
# SLIDE 10 — 技术架构
# ═══════════════════════════════════════════════════════════════
slide = add_slide(prs)
slide_bg(slide, WHITE)
header_bar(slide, "08  技术架构与选型", "Technical Architecture & Stack")
footer(slide, 10)

layers = [
    ("前端展示层", ACCENT,    "React 18  +  React Router 6  +  Recharts  +  Axios",
     "组件化 SPA 架构，Vite 构建，支持热更新开发体验"),
    ("后端逻辑层", PRIMARY,   "Python 3.x  +  FastAPI  +  Pydantic  +  SQLAlchemy",
     "异步 ASGI 框架，自动生成 OpenAPI 文档，类型安全验证"),
    ("数据存储层", WARNING,   "SQLite  （可升级至 PostgreSQL / MySQL）",
     "零配置本地文件数据库，事务支持，适合中小型门店场景"),
    ("运行环境",   GRAY,     "Windows 10/11  +  Python 3.9+  +  Node.js 18+",
     "本地部署，无需云服务器，离线可用，部署成本极低"),
]

for i, (layer, color, tech, desc) in enumerate(layers):
    y = Inches(1.45 + i * 1.42)
    # 左标签
    add_rect(slide, Inches(0.3), y, Inches(1.8), Inches(1.25), fill=color)
    add_text(slide, layer, Inches(0.35), y + Inches(0.38), Inches(1.7), Inches(0.5),
             size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    # 右内容
    add_rect(slide, Inches(2.25), y, Inches(10.8), Inches(1.25), fill=CARD_BG, line=color, line_w=Pt(1))
    add_text(slide, tech, Inches(2.4), y + Inches(0.1), Inches(10.4), Inches(0.4),
             size=13, bold=True, color=DARK)
    add_text(slide, desc, Inches(2.4), y + Inches(0.55), Inches(10.4), Inches(0.55),
             size=11, color=GRAY)
    # 连接箭头
    if i < len(layers) - 1:
        add_text(slide, "↕", Inches(1.0), y + Inches(1.28), Inches(0.4), Inches(0.28),
                 size=12, color=GRAY, align=PP_ALIGN.CENTER)

# 架构亮点
add_rect(slide, Inches(0.3), Inches(7.05), Inches(12.7), Inches(0.3), fill=PRIMARY)
add_text(slide, "核心亮点：前后端分离 · RESTful API · 自动化文档 · 模块化路由 · 数据库ORM · 实时热更新",
         Inches(0.5), Inches(7.06), Inches(12.3), Inches(0.28), size=11, color=WHITE)


# ═══════════════════════════════════════════════════════════════
# SLIDE 11 — 数据模型
# ═══════════════════════════════════════════════════════════════
slide = add_slide(prs)
slide_bg(slide, WHITE)
header_bar(slide, "09  数据流与核心数据模型", "Data Flow & Core Data Models")
footer(slide, 11)

models_data = [
    ("Category 分类", PRIMARY, [
        "id         主键",
        "name       分类名称（唯一）",
        "description 描述",
        "created_at  创建时间",
    ]),
    ("Product 商品", SUCCESS, [
        "id            主键",
        "name          商品名称",
        "barcode       条形码（唯一）",
        "category_id   外键→分类",
        "price / cost  售价 / 进价",
        "stock_quantity 库存数量",
        "min_stock      预警库存",
    ]),
    ("Transaction 交易", WARNING, [
        "id              主键",
        "transaction_no  单号（唯一）",
        "total_amount    实付金额",
        "discount_amount 优惠金额",
        "payment_method  支付方式",
        "cashier         收银员",
        "created_at      交易时间",
    ]),
    ("StockMovement 库存变动", DANGER, [
        "id             主键",
        "product_id     外键→商品",
        "movement_type  类型(in/out/adjust)",
        "quantity       变动数量(±)",
        "note           备注",
        "created_at     操作时间",
    ]),
]

for i, (name, color, fields) in enumerate(models_data):
    x = Inches(0.25 + i * 3.27)
    add_rect(slide, x, Inches(1.4), Inches(3.1), Inches(5.6), fill=WHITE, line=color, line_w=Pt(1.5))
    add_rect(slide, x, Inches(1.4), Inches(3.1), Inches(0.48), fill=color)
    add_text(slide, name, x + Inches(0.1), Inches(1.46), Inches(2.9), Inches(0.38),
             size=12, bold=True, color=WHITE)
    for j, field in enumerate(fields):
        bg = CARD_BG if j % 2 == 0 else WHITE
        add_rect(slide, x, Inches(1.9 + j * 0.55), Inches(3.1), Inches(0.52), fill=bg)
        add_text(slide, field, x + Inches(0.1), Inches(1.95 + j * 0.55),
                 Inches(2.9), Inches(0.42), size=10, color=DARK)

# 关系说明
add_rect(slide, Inches(0.25), Inches(7.1), Inches(13.0), Inches(0.3), fill=PRIMARY)
add_text(slide, "关系：Category 1→N Product · Product 1→N TransactionItem · Transaction 1→N TransactionItem · Product 1→N StockMovement",
         Inches(0.4), Inches(7.1), Inches(12.8), Inches(0.3), size=10, color=WHITE)


# ═══════════════════════════════════════════════════════════════
# SLIDE 12 — API 接口清单
# ═══════════════════════════════════════════════════════════════
slide = add_slide(prs)
slide_bg(slide, WHITE)
header_bar(slide, "09  RESTful API 接口清单", "API Endpoints")
footer(slide, 12)

apis = [
    ("GET",    "/api/products",              SUCCESS, "获取商品列表（支持搜索/分类过滤）"),
    ("POST",   "/api/products",              PRIMARY, "新增商品"),
    ("PUT",    "/api/products/{id}",         WARNING, "更新商品信息"),
    ("DELETE", "/api/products/{id}",         DANGER,  "下架商品（软删除）"),
    ("GET",    "/api/categories",            SUCCESS, "获取全部分类"),
    ("POST",   "/api/categories",            PRIMARY, "新增分类"),
    ("GET",    "/api/inventory",             SUCCESS, "库存列表（支持低库存过滤）"),
    ("GET",    "/api/inventory/alerts",      WARNING, "获取低库存预警商品"),
    ("POST",   "/api/inventory/adjust",      PRIMARY, "库存调整（入库/出库/盘点）"),
    ("GET",    "/api/inventory/movements",   SUCCESS, "库存变动历史"),
    ("POST",   "/api/transactions",          PRIMARY, "创建交易（POS结账）"),
    ("GET",    "/api/transactions",          SUCCESS, "交易列表"),
    ("GET",    "/api/transactions/today-summary", ACCENT, "今日汇总数据"),
    ("GET",    "/api/reports/dashboard",     SUCCESS, "仪表盘汇总统计"),
    ("GET",    "/api/reports/sales-trend",   PRIMARY, "销售趋势数据"),
    ("GET",    "/api/reports/top-products",  WARNING, "热销商品排行"),
    ("GET",    "/api/reports/profit",        SUCCESS, "商品利润分析"),
]

method_color = {"GET": SUCCESS, "POST": PRIMARY, "PUT": WARNING, "DELETE": DANGER}
col_size = len(apis) // 2 + len(apis) % 2

for i, (method, path, color, desc) in enumerate(apis):
    col = i // col_size
    row = i % col_size
    x = Inches(0.25 + col * 6.5)
    y = Inches(1.4 + row * 0.36)
    mc = method_color.get(method, GRAY)
    add_rect(slide, x, y, Inches(0.72), Inches(0.32), fill=mc)
    add_text(slide, method, x + Inches(0.03), y + Inches(0.04),
             Inches(0.66), Inches(0.24), size=9, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(slide, path, x + Inches(0.76), y + Inches(0.04),
             Inches(3.0), Inches(0.26), size=9, color=PRIMARY_DK)
    add_text(slide, desc, x + Inches(3.8), y + Inches(0.04),
             Inches(2.4), Inches(0.26), size=9, color=GRAY)


# ═══════════════════════════════════════════════════════════════
# SLIDE 13 — 开发计划
# ═══════════════════════════════════════════════════════════════
slide = add_slide(prs)
slide_bg(slide, WHITE)
header_bar(slide, "10  开发计划与里程碑", "Development Plan & Milestones")
footer(slide, 13)

phases = [
    ("Phase 1", "基础架构搭建", "1 周", PRIMARY,
     ["项目初始化与环境配置", "数据库模型设计", "基础 API 框架搭建", "前端路由与布局完成"]),
    ("Phase 2", "核心功能开发", "2 周", SUCCESS,
     ["商品与分类管理 CRUD", "POS 收银台完整流程", "库存管理与调整", "交易记录与详情"]),
    ("Phase 3", "报表与优化", "1 周", WARNING,
     ["仪表盘数据看板", "销售/利润报表图表", "低库存预警系统", "性能优化与Bug修复"]),
    ("Phase 4", "测试与部署", "1 周", DANGER,
     ["单元测试与集成测试", "用户验收测试（UAT）", "一键安装脚本打包", "使用手册编写"]),
]

for i, (phase, title, duration, color, tasks) in enumerate(phases):
    x = Inches(0.25 + i * 3.27)
    # 卡片
    add_rect(slide, x, Inches(1.4), Inches(3.1), Inches(5.6), fill=WHITE, line=color, line_w=Pt(1.5))
    # 顶部
    add_rect(slide, x, Inches(1.4), Inches(3.1), Inches(0.85), fill=color)
    add_text(slide, phase, x + Inches(0.12), Inches(1.46), Inches(2.8), Inches(0.32),
             size=11, bold=True, color=WHITE)
    add_text(slide, title, x + Inches(0.12), Inches(1.74), Inches(2.8), Inches(0.38),
             size=13, bold=True, color=WHITE)
    # 时长
    add_rect(slide, x + Inches(1.9), Inches(1.46), Inches(1.0), Inches(0.28), fill=WHITE)
    add_text(slide, f"⏱ {duration}", x + Inches(1.92), Inches(1.48), Inches(0.95), Inches(0.24),
             size=10, bold=True, color=color, align=PP_ALIGN.CENTER)
    # 任务列表
    for j, task in enumerate(tasks):
        add_rect(slide, x + Inches(0.1), Inches(2.38 + j * 1.08), Inches(2.9), Inches(0.9),
                 fill=CARD_BG)
        add_text(slide, f"✓ {task}", x + Inches(0.2), Inches(2.48 + j * 1.08),
                 Inches(2.7), Inches(0.7), size=11, color=DARK)

# 总时长
add_rect(slide, Inches(0.25), Inches(7.08), Inches(13.0), Inches(0.35), fill=PRIMARY)
add_text(slide, "📅  总计开发周期：约 5 周  |  里程碑交付物：可用系统 · API文档 · 安装包 · 使用手册",
         Inches(0.5), Inches(7.1), Inches(12.6), Inches(0.3), size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)


# ═══════════════════════════════════════════════════════════════
# SLIDE 14 — 结语
# ═══════════════════════════════════════════════════════════════
slide = add_slide(prs)
slide_bg(slide, PRIMARY_DK)

add_rect(slide, 0, 0, W, Inches(0.1), fill=ACCENT)
add_rect(slide, 0, H - Inches(0.1), W, Inches(0.1), fill=ACCENT)

add_text(slide, "🏪", Inches(5.8), Inches(1.2), Inches(1.8), Inches(1.2), size=60, align=PP_ALIGN.CENTER)

add_text(slide, "智慧零售交易系统", Inches(1.5), Inches(2.5), Inches(10.3), Inches(0.8),
         size=38, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
add_text(slide, "需求分析报告  ·  Version 1.0", Inches(1.5), Inches(3.35), Inches(10.3), Inches(0.5),
         size=16, color=RGBColor(0xC7, 0xD2, 0xFE), align=PP_ALIGN.CENTER)

add_rect(slide, Inches(3.0), Inches(4.0), Inches(7.3), Inches(0.04), fill=ACCENT)

summary = [
    "✅  6 大功能模块  覆盖零售门店全业务流程",
    "✅  RESTful API  前后端彻底分离，易于扩展",
    "✅  零配置部署  本地 SQLite，开箱即用",
    "✅  数据可视化  多维报表，辅助科学决策",
]
for i, s in enumerate(summary):
    add_text(slide, s, Inches(2.5), Inches(4.3 + i * 0.62), Inches(8.3), Inches(0.5),
             size=14, color=WHITE, align=PP_ALIGN.CENTER)

add_text(slide, "感谢阅读  ·  如有问题请随时沟通",
         Inches(2.0), Inches(6.7), Inches(9.3), Inches(0.45),
         size=13, color=RGBColor(0x81, 0x8C, 0xF8), align=PP_ALIGN.CENTER, italic=True)

# ── 保存 ──────────────────────────────────────────────────────
out_path = r"C:\Users\admin\smart-retail\智慧零售交易系统-需求分析报告.pptx"
prs.save(out_path)
print(f"PPT 已生成：{out_path}")
