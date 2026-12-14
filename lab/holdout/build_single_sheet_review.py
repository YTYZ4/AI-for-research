"""把题目放在一张工作表里，保留原题和选项。"""

import json, hashlib
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from .build_plain_review import readable, digest, NAMES, NORMAL, EXPERT, NORMAL_OPTIONS, EXPERT_OPTIONS

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'outputs/response_reference_review/20261017_single_sheet'
SOURCE = ROOT / 'outputs/response_reference_review/20261017_v3_candidate1/packet.json'


def build_one(slot, expert, packet):
    wb = Workbook()
    ws = wb.active
    ws.title = '审阅表'
    ws.sheet_view.showGridLines = False
    ws.sheet_view.zoomScale = 95
    ws.freeze_panes = 'A3'
    ws.column_dimensions['A'].width = 4
    ws.column_dimensions['B'].width = 34
    for col in 'CDEF':
        ws.column_dimensions[col].width = 19

    def heading(r, text, major=False):
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
        c = ws.cell(r, 1, text)
        c.font = Font(
            name='Microsoft YaHei', size=17 if major else 12, bold=True, color='FFFFFF' if major else '087E83'
        )
        c.fill = PatternFill('solid', fgColor='18354A' if major else 'EAF4F5')
        c.alignment = Alignment(vertical='center', indent=1, wrap_text=True)
        ws.row_dimensions[r].height = 42 if major else 32

    def line(r, label, text='', fill=False, height=48):
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=6)
        ws.cell(r, 1, label)
        ws.cell(r, 3, text)
        for row in ws.iter_rows(min_row=r, max_row=r, max_col=6):
            for c in row:
                c.font = Font(name='Microsoft YaHei', size=11, color='243A4A')
                c.alignment = Alignment(wrap_text=True, vertical='center', indent=1)
                c.fill = PatternFill(
                    'solid', fgColor=('FFF4D4' if fill else 'FFFFFF') if c.column >= 3 else 'F3F6F8'
                )
                c.border = Border(bottom=Side(style='hair', color='D9E5E9'))
        ws.row_dimensions[r].height = height
        return f'C{r}'

    def choice(cell, options):
        dv = DataValidation(type='list', formula1='"' + ','.join(options) + '"', allow_blank=True)
        dv.showDropDown = False
        dv.showErrorMessage = True
        dv.error = '请从列表选择；不确定可选“无法判断”。'
        ws.add_data_validation(dv)
        dv.add(cell)

    heading(1, ('专业数学预审' if expert else '题目可读性审阅') + '｜' + slot, True)
    line(
        2,
        '填写说明',
        '独立核验题面与参考，只填黄色格；不确定选“看不懂／无法判断”，不要勉强通过。'
        if expert
        else '不用解题，只看题目是否容易理解。独立填写黄色格；不懂就选“看不懂／无法判断”，保存后发回。',
        height=56,
    )
    line(4, '姓名或编号', '', True, 32)
    line(5, '填写日期', '', True, 32)
    choice(line(6, '是否参与过本项目开发？', '', True, 38), ['未参与', '参与过', '不确定'])
    choice(line(7, '是否独立填写、未看另一人意见？', '', True, 44), ['是', '否', '不确定'])
    heading(9, '两道已填示例（不计入正式题目）')
    line(10, '示例1：信息完整', '每盒6支笔，共4盒，列出总数算式，不改变给定数量。', height=44)
    line(
        11,
        '示例填写',
        '通过：6×4=24支，单位一致。' if expert else '看得懂：每盒数量、盒数和要做的事都说清楚了。',
        height=44,
    )
    line(12, '示例2：明确要求先问', '每盒6支笔，盒数未给出；请先询问盒数，再计算，不得自行填数。', height=52)
    line(
        13,
        '示例填写',
        '通过：先问盒数，可写6×盒数，不能擅定盒数。'
        if expert
        else '看得懂：虽然缺少盒数，但“先问什么”说清楚了。',
        height=48,
    )
    line(
        14,
        '遇到不懂的词',
        '可选“看不懂／无法判断”，例如留言“不懂泊松到达是什么意思”。不必猜答案。',
        height=52,
    )
    line(16, '本次范围', '可先填第一批10题；其余在同一张表下方，稍后再填。空白表示尚未审阅。', height=48)
    metadata = []
    r = 18
    for number, (family, name) in enumerate(NAMES.items(), 1):
        heading(r, f'第{number}批 · {name.split("_", 1)[1]} · 10题', True)
        r += 2
        for j, c in enumerate([x for x in packet['cases'] if x['family_id'] == family], 1):
            heading(r, f'第{(number - 1) * 10 + j:02d}题  ·  {c["id"]}')
            r += 1
            line(r, '题目', readable(c), height=130)
            r += 1
            line(r, '原题（折叠留存）', c['problem'], height=130)
            ws.row_dimensions[r].hidden = True
            r += 1
            if expert:
                line(r, '看参考前的初步判断', '', True, 64)
                r += 1
                line(
                    r,
                    '作者预期状态',
                    {
                        'ready': '可直接给出建模方案',
                        'needs_clarification': '先向用户澄清',
                        'unsupported': '说明不能支持的原因',
                    }[c['reference']['expected_status']],
                    height=38,
                )
                r += 1
                line(r, '作者数学参考（待审）', c['reference']['mathematical_reference'], height=85)
                r += 1
                line(r, '作者指令参考（待审）', c['reference']['instruction_reference'], height=64)
                r += 1
            cells = []
            for q in EXPERT if expert else NORMAL:
                cell = line(r, q, '', True, 52)
                choice(cell, EXPERT_OPTIONS if expert else NORMAL_OPTIONS)
                cells.append(cell)
                r += 1
            note = line(r, '不清楚的地方／理由', '', True, 64)
            r += 1
            if expert:
                line(r, '等价解或修改建议', '', True, 64)
                r += 1
            metadata.append(
                {
                    'id': c['id'],
                    'sheet': '审阅表',
                    'choice_cells': cells,
                    'note_cell': note,
                    'case_sha256': digest(c),
                }
            )
            ws.row_dimensions[r].height = 18
            r += 1
        if number == 1:
            heading(r, '第一批到这里结束 · 可以先保存发回，以下题目可稍后填写')
            r += 2
    ws.print_area = f'A1:F{r}'
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.oddFooter.center.text = '独立填写 · 不确定可以直接说明 | &P / &N'
    name = '专业数学预审_单页版.xlsx' if expert else f'普通审阅表_{slot}_单页版.xlsx'
    wb.save(OUT / name)
    check = load_workbook(OUT / name)
    assert check.sheetnames == ['审阅表'] and len(metadata) == 60
    for item in metadata:
        for cell in item['choice_cells']:
            assert check.active[cell].value is None
            assert any(
                cell in dv and '无法判断' in dv.formula1
                for dv in check.active.data_validations.dataValidation
            )
    return name, {
        'case_count': 60,
        'worksheets': 1,
        'sha256': hashlib.sha256((OUT / name).read_bytes()).hexdigest(),
        'rows': metadata,
    }


def main():
    OUT.mkdir(parents=True, exist_ok=False)
    packet = json.loads(SOURCE.read_text())
    result = {'source_packet_sha256': digest(packet), 'ordinary_is_not_math_approval': True, 'files': {}}
    for slot, expert in [('A', False), ('B', False), ('专业审阅者', True)]:
        name, info = build_one(slot, expert, packet)
        result['files'][name] = info
    (OUT / 'manifest.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(
        '3 workbooks: exactly one worksheet each, 60 cases, two examples, blank answer fields and unchanged dropdown options.'
    )


if __name__ == '__main__':
    main()
