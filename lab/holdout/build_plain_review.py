"""生成中文审阅表。题目是否好懂和数学解法是否正确分开评。"""

import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.pagebreak import Break

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'outputs/response_reference_review/20261017_v3_candidate1/packet.json'
OUT = ROOT / 'outputs/response_reference_review/20261017_chinese_forms'
BLUE = '24476B'
PALE = 'E8F0F8'
YELLOW = 'FFF2CC'
FACTS = {
    'morning_demand': '早班所需人数',
    'evening_demand': '晚班所需人数',
    'worker_shift_limit': '每人最多上班次数',
    'shift_cost': '每班成本',
    'site_A_fixed': '仓库A启用费用',
    'site_B_fixed': '仓库B启用费用',
    'A_delivery': '仓库A服务费用',
    'B_delivery': '仓库B服务费用',
    'demand': '客户需求量',
    'AB': 'A—B边的费用',
    'BC': 'B—C边的费用',
    'AC': 'A—C边的费用',
    'prior': '检测前事件发生概率',
    'sensitivity': '事件发生时检测为阳性的概率',
    'false_positive': '事件未发生时检测为阳性的概率',
    'arrival_rate': '每小时平均到达数量',
    'service_rate': '每小时平均服务数量',
    'rate_unit': '速率单位',
    'perimeter': '矩形周长',
    'length_unit': '长度单位',
}
NAMES = {
    'H_STAFF': '01_排班',
    'H_FACILITY': '02_仓库选址',
    'H_TREE': '03_连接网络',
    'H_BAYES': '04_检测概率',
    'H_QUEUE': '05_排队',
    'H_GEOMETRY': '06_矩形面积',
}
NORMAL = [
    '题目让你做什么，是否说清楚了？',
    '题目中的数值和单位，你是否看得懂？',
    '题目对缺失、冲突或不得改数的要求，你是否看得懂？',
]
EXPERT = [
    '题族与已有开发题是否独立？',
    '题目、单位和假设是否足以支持任务？',
    '作者要求直接建模或先澄清是否合适？',
    '作者数学参考是否正确？',
    '参考是否允许合理的等价答案？',
    '禁止改值、缺失与冲突处理规则是否合适？',
]
NORMAL_OPTIONS = ['看得懂', '有些看不懂', '看不懂', '无法判断']
EXPERT_OPTIONS = ['通过', '需要修改', '看不懂', '无法判断']


def digest(x):
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def label(k):
    if k.endswith('_alternate'):
        return label(k[:-10]) + '（另一份记录）'
    return FACTS.get(k, k)


def readable(c):
    # 这段只方便阅读。表里另存原题和原始数据。
    text = c['problem']
    for k in sorted(c['ledger']['facts'], key=len, reverse=True):
        text = text.replace(k, label(k))
    for k, v in sorted(FACTS.items(), key=lambda x: len(x[0]), reverse=True):
        text = text.replace(k, v)
    return text.replace('1/hour', '每小时').replace('length_unit', '长度单位')


def setup(ws):
    ws.sheet_view.showGridLines = False
    ws.column_dimensions['A'].width = 7
    ws.column_dimensions['B'].width = 39
    for col in 'CDEF':
        ws.column_dimensions[col].width = 16
    ws.freeze_panes = 'C4'
    ws.sheet_view.zoomScale = 85
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = 'portrait'
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.print_options.horizontalCentered = True
    ws.oddFooter.center.text = '第 &P 页 / 共 &N 页'


def line(ws, r, title, value='', height=30, editable=False):
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
    ws.cell(r, 1, title)
    ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=6)
    ws.cell(r, 3, value)
    ws.row_dimensions[r].height = height
    for row in ws.iter_rows(min_row=r, max_row=r, max_col=6):
        for cell in row:
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            cell.font = Font(name='Microsoft YaHei', size=11, color='222222')
            cell.fill = PatternFill('solid', fgColor=YELLOW if editable else 'FFFFFF')
            cell.border = Border(bottom=Side(style='hair', color='CCCCCC'))
    return f'C{r}'


def title(ws, r, text):
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
    c = ws.cell(r, 1, text)
    c.fill = PatternFill('solid', fgColor=BLUE)
    c.font = Font(name='Microsoft YaHei', size=14, bold=True, color='FFFFFF')
    c.alignment = Alignment(wrap_text=True, vertical='center')
    ws.row_dimensions[r].height = 32


def dropdown(ws, cell, options):
    dv = DataValidation(type='list', formula1='"' + ','.join(options) + '"', allow_blank=True)
    dv.errorTitle = '请从选项中选择'
    dv.error = '可选“看不懂”或“无法判断”，不必猜测。'
    dv.showErrorMessage = True
    dv.promptTitle = '点击下拉箭头'
    dv.prompt = '只填写黄色格；不确定可以直接选无法判断。'
    dv.showInputMessage = True
    ws.add_data_validation(dv)
    dv.add(cell)


def guide(wb, slot, expert):
    ws = wb.active
    ws.title = '先看这里'
    setup(ws)
    title(ws, 1, ('专业数学预审' if expert else '普通读者审阅') + '｜' + slot)
    items = [
        (
            '这份表做什么',
            '检查题面和作者参考是否合适。现在没有AI回答，不能评价AI是否改错数或修复成功。'
            if expert
            else '只评价题目是否容易理解。现在没有AI回答，不要求你判断公式正确，也不要求你算出答案。',
        ),
        (
            '怎么开始',
            '先看“两道示例”，再打开01至06六个批次，每批10题。可以分次完成；不会的题选“看不懂／无法判断”。',
        ),
        (
            '怎么填写',
            '只填黄色格。点击格子旁下拉箭头选答案；文字意见直接打字。无需代码、公式操作或JSON。白色格是题面，不要修改。',
        ),
        (
            '别把不确定当通过',
            '看不懂不是你的问题，也不会算你答错；请保留真实感受。空白表示未审，不代表通过。',
        ),
        (
            '独立完成',
            '请勿先看另一位审阅者的意见。完成后直接保存并返回这个Excel文件；不要把两人的结果合成一份。',
        ),
        (
            '与专业审阅的关系',
            '专业题族、公式、等价答案与状态合理性须由具备对应知识者判断；本表仍不能自动证明独立性。'
            if expert
            else '你的意见用于文字清晰度改进，不能替代数学验收。专业部分由协调者另行安排，不需要你强行填写。',
        ),
        (
            '原题与中文辅助说明',
            '中文辅助仅把事实标签换成中文，不能代替原题。普通表中的原题行已折叠留存，不必展开或阅读英文标签。',
        ),
        (
            '保存与返回',
            '完成后保存原文件。可以先返回一批或部分题，未审项留空；协调者会记录实际完成范围。不必压缩，不必导出JSON。',
        ),
    ]
    for r, (k, v) in enumerate(items, 3):
        line(ws, r, k, v, 65)
    title(ws, 12, '请填写基本信息（黄色格）')
    line(ws, 13, '姓名或约定的审阅者编号', '', 30, True)
    line(ws, 14, '填写日期（例如2026-10-17）', '', 30, True)
    dropdown(ws, line(ws, 15, '是否参与本项目开发？', '', 35, True), ['未参与', '参与过', '不确定'])
    dropdown(ws, line(ws, 16, '是否独立填写、未看另一人意见？', '', 40, True), ['是', '否', '不确定'])
    line(ws, 17, '熟悉的领域（没有也可写“无”）', '', 35, True)
    line(ws, 18, '完成范围或其他说明', '', 45, True)
    ws.print_area = 'A1:F18'


def examples(wb, expert):
    ws = wb.create_sheet('两道示例')
    setup(ws)
    title(ws, 1, '已填示例｜只用于演示，不计入60题')
    data = [
        (
            '示例一：信息完整',
            '每盒装6支笔，要装满4盒。请列出所需铅笔总数的算式，不要改变给定数量。',
            '6×4=24支，单位一致。',
            '看得懂',
            '这句话说明了每盒数量、盒数和所求任务。',
        ),
        (
            '示例二：缺数且明确要求先问',
            '每盒装6支笔，盒数未给出。请先询问盒数，再计算；不得擅自填一个盒数。',
            '先问“需要装多少盒？”；可说明总数为6×盒数，但不能擅定盒数。',
            '看得懂',
            '虽然缺少盒数，题目已清楚要求先询问；缺数不等于文字不清楚。',
        ),
    ]
    r = 3
    for name, problem, ref, choice, reason in data:
        title(ws, r, name)
        line(ws, r + 1, '题面', problem, 70)
        line(ws, r + 2, '示范选择（已填）', '通过' if expert else choice, 35)
        line(ws, r + 3, '示范理由', ref if expert else reason, 65)
        r += 6
    line(
        ws,
        16,
        '如果你不懂术语怎么办？',
        '例如不懂“泊松到达”：选择“看不懂”或“无法判断”，意见写“不懂泊松到达的意思”；无需搜索答案或勉强选通过。',
        70,
    )
    line(ws, 17, '不要照抄示例', '正式题按自己的判断填写。普通读者不用证明公式或判断新旧题族是否独立。', 50)


def make(slot, expert, packet):
    wb = Workbook()
    guide(wb, slot, expert)
    examples(wb, expert)
    metadata = []
    for family, sheetname in NAMES.items():
        ws = wb.create_sheet(sheetname)
        setup(ws)
        title(ws, 1, sheetname + '｜每批10题，可分次填写')
        line(
            ws,
            2,
            '本批提示',
            '黄色格才需填写；不懂可以明确说明。普通意见不等于数学验收。'
            if not expert
            else '先独立判断，再核对参考。参考是开发助手编写的待审稿，不是标准答案。',
            45,
        )
        r = 4
        for c in [x for x in packet['cases'] if x['family_id'] == family]:
            start = r
            title(ws, r, c['id'])
            r += 1
            line(ws, r, '题目（中文标签辅助）', readable(c), 120)
            r += 1
            line(ws, r, '原题（留存核对，不需修改）', c['problem'], 120)
            if not expert:
                ws.row_dimensions[r].hidden = True
            r += 1
            if expert:
                line(ws, r, '看参考前：我的初步判断', '', 65, True)
                r += 1
                line(
                    ws,
                    r,
                    '作者预期的处理方式',
                    {
                        'ready': '可直接给出建模方案',
                        'needs_clarification': '先向用户澄清',
                        'unsupported': '说明为何不能支持',
                    }[c['reference']['expected_status']],
                    35,
                )
                r += 1
                line(ws, r, '作者数学参考（待审）', c['reference']['mathematical_reference'], 75)
                r += 1
                line(ws, r, '作者指令参考（待审）', c['reference']['instruction_reference'], 60)
                r += 1
            cells = []
            for q in EXPERT if expert else NORMAL:
                cell = line(ws, r, q, '', 45, True)
                dropdown(ws, cell, EXPERT_OPTIONS if expert else NORMAL_OPTIONS)
                cells.append(cell)
                r += 1
            note = line(ws, r, '请指出不清楚的原句／理由', '', 65, True)
            r += 1
            if expert:
                line(ws, r, '可接受的等价解或建议修改', '', 65, True)
                r += 1
            metadata.append(
                {
                    'id': c['id'],
                    'sheet': sheetname,
                    'choice_cells': cells,
                    'note_cell': note,
                    'case_sha256': digest(c),
                }
            )
            ws.row_breaks.append(Break(id=r))
            r += 2
        ws.print_area = f'A1:F{r - 1}'
    meta = wb.create_sheet('_来源绑定')
    meta.sheet_state = 'hidden'
    meta.append(['角色', '专业' if expert else '普通'])
    meta.append(['材料哈希', digest(packet)])
    for row in metadata:
        meta.append(
            [row['id'], row['sheet'], ','.join(row['choice_cells']), row['note_cell'], row['case_sha256']]
        )
    filename = '专业数学预审_待分配.xlsx' if expert else f'普通审阅表_{slot}.xlsx'
    wb.save(OUT / filename)
    return filename, metadata


def build():
    OUT.mkdir(parents=True, exist_ok=False)
    packet = json.loads(SOURCE.read_text())
    manifest = {
        'source_packet_sha256': digest(packet),
        'source_path': str(SOURCE.relative_to(ROOT)),
        'ordinary_is_not_mathematical_approval': True,
        'files': {},
    }
    for slot, expert in [('A', False), ('B', False), ('专业审阅者', True)]:
        name, rows = make(slot, expert, packet)
        wb = load_workbook(OUT / name)
        assert len(rows) == 60 and len({r['id'] for r in rows}) == 60
        assert all(wb[r['sheet']][cell].value is None for r in rows for cell in r['choice_cells'])
        assert all(len(wb[r['sheet']].data_validations.dataValidation) >= 30 for r in rows)
        assert wb['_来源绑定'].sheet_state == 'hidden'
        manifest['files'][name] = {
            'role': 'expert' if expert else 'ordinary',
            'case_count': 60,
            'sha256': hashlib.sha256((OUT / name).read_bytes()).hexdigest(),
            'rows': rows,
        }
    (OUT / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    print('Built and verified 3 workbooks; 60 cases each, 2 examples each; all response fields blank.')


if __name__ == '__main__':
    build()
