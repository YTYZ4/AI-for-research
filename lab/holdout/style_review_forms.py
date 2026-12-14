"""只调整审阅表的排版，保留单元格内容和题目来源。"""

import json, hashlib, math, unicodedata
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.page import PageMargins

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'outputs/response_reference_review/20261017_chinese_forms'
OUT = ROOT / 'outputs/response_reference_review/20261017_chinese_forms_styled'
NAVY = '18354A'
TEAL = '087E83'
LIGHT = 'EAF4F5'
INK = '243A4A'
MUTED = '627887'
YELLOW = 'FFF4D4'
EDGE = 'D9E5E9'


def textwidth(s):
    return sum(2 if unicodedata.east_asian_width(c) in 'WF' else 1 for c in str(s or ''))


def snapshot(wb):
    return {(ws.title, c.coordinate): c.value for ws in wb for row in ws for c in row if c.value is not None}


def style(src, target):
    wb = load_workbook(src)
    before = snapshot(wb)
    validations = {
        ws.title: [(str(dv.sqref), dv.formula1) for dv in ws.data_validations.dataValidation] for ws in wb
    }
    for ws in wb:
        if ws.sheet_state != 'visible':
            continue
        ws.sheet_view.showGridLines = False
        ws.sheet_view.zoomScale = 95
        ws.freeze_panes = 'A4' if ws.title[:2].isdigit() else None
        ws.sheet_properties.tabColor = TEAL if ws.title in ('先看这里', '两道示例', '01_排班') else '89A9B4'
        ws.column_dimensions['A'].width = 4
        ws.column_dimensions['B'].width = 34
        for col in 'CDEF':
            ws.column_dimensions[col].width = 19
        ws.page_margins = PageMargins(left=0.35, right=0.35, top=0.4, bottom=0.4, header=0.15, footer=0.2)
        ws.print_options.horizontalCentered = True
        ws.oddFooter.center.text = '独立填写 · 不确定可以直接说明  |  &P / &N'
        ws.oddFooter.center.size = 9
        ws.oddFooter.center.color = MUTED
        ws.sheet_properties.outlinePr.summaryRight = False
        for row in ws:
            r = row[0].row
            for c in row:
                c.font = Font(name='Microsoft YaHei', size=11, color=INK)
                c.alignment = Alignment(vertical='center', wrap_text=True, indent=1)
                c.fill = PatternFill('solid', fgColor='FFFFFF')
                c.border = Border()
            title = any(str(m) == f'A{r}:F{r}' for m in ws.merged_cells.ranges)
            if title:
                for c in row:
                    c.fill = PatternFill('solid', fgColor=NAVY if r == 1 else LIGHT)
                row[0].font = Font(
                    name='Microsoft YaHei',
                    size=19 if r == 1 else 12,
                    bold=True,
                    color='FFFFFF' if r == 1 else TEAL,
                )
                ws.row_dimensions[r].height = 56 if r == 1 else 36
            elif row[0].value is not None:
                for c in row[:2]:
                    c.fill = PatternFill('solid', fgColor='F3F6F8')
                row[0].font = Font(name='Microsoft YaHei', size=11, bold=True, color=MUTED)
                label = row[0].value
                value = ws.cell(r, 3).value
                label_lines = math.ceil(textwidth(label) / 34)
                value_lines = math.ceil(textwidth(value) / 69) if value else 1
                ws.row_dimensions[r].height = max(44, (max(label_lines, value_lines) + 1) * 17)
                for c in row:
                    c.border = Border(bottom=Side(style='thin', color='FFFFFF'))
            else:
                ws.row_dimensions[r].height = 16
        # 只给需要填写的格子标黄。
        original = load_workbook(src)[ws.title]
        for r in range(1, ws.max_row + 1):
            if original.cell(r, 3).fill.fgColor.rgb not in ('00FFF2CC', 'FFFFF2CC'):
                continue
            for col in range(3, 7):
                c = ws.cell(r, col)
                c.fill = PatternFill('solid', fgColor=YELLOW)
                c.border = Border(bottom=Side(style='thin', color='E2C778'))
            ws.cell(r, 3).font = Font(name='Microsoft YaHei', size=12, color=INK)
            ws.row_dimensions[r].height = max(ws.row_dimensions[r].height or 44, 52)
            ws.conditional_formatting.add(
                f'C{r}:F{r}',
                FormulaRule(formula=[f'LEN(TRIM($C{r}))>0'], fill=PatternFill('solid', fgColor='E2F1EE')),
            )
        for dv in ws.data_validations.dataValidation:
            dv.showDropDown = False
    nav = wb.create_sheet('开始审阅', 0)
    nav.sheet_view.showGridLines = False
    nav.column_dimensions['A'].width = 4
    nav.column_dimensions['B'].width = 29
    nav.column_dimensions['C'].width = 29
    nav.column_dimensions['D'].width = 29
    nav.column_dimensions['E'].width = 4

    def block(r, text, color='FFFFFF', ink=INK, size=12, height=46):
        nav.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
        for row in nav.iter_rows(min_row=r, max_row=r, min_col=2, max_col=4):
            for c in row:
                c.fill = PatternFill('solid', fgColor=color)
        c = nav.cell(r, 2, text)
        c.font = Font(name='Microsoft YaHei', size=size, bold=size >= 16, color=ink)
        c.alignment = Alignment(wrap_text=True, vertical='center', indent=1)
        nav.row_dimensions[r].height = height
        return c

    professional = '专业' in src.name
    block(
        2,
        '题目审阅  /  ' + ('专业预审' if professional else ('审阅者 A' if '_A' in src.name else '审阅者 B')),
        NAVY,
        'FFFFFF',
        24,
        86,
    )
    block(3, '独立填写  ·  可以分次完成  ·  不确定就直接说明', LIGHT, TEAL, 12, 44)
    block(5, '01  先看两个例子', size=16, height=44).hyperlink = "#'两道示例'!A1"
    block(6, '看看已填示例，再开始自己的判断。点击上方标题即可进入。', height=48)
    block(8, '02  从第一批开始：排班 · 10题', TEAL, 'FFFFFF', 16, 56).hyperlink = "#'01_排班'!A1"
    block(9, '这次可先试填第一批，其他批次可以留空。请不要先看另一位审阅者的意见。', height=58)
    block(11, '03  只填写浅黄色格', YELLOW, INK, 16, 48)
    block(12, '选项从下拉列表选择，意见直接输入。填写后格子变浅绿，仅表示已经填写，不表示通过。', height=58)
    block(14, '04  保存这个Excel，直接发回', size=16, height=44)
    block(15, '不需要导出或转换格式；可以返回部分题。原题、选项和评审标准与上一版一致。', height=54)
    block(17, '需要详细说明或填写基本信息 →', LIGHT, TEAL, 12, 42).hyperlink = "#'先看这里'!A1"
    block(
        19,
        '专业部分单独处理；普通可读性反馈不等于数学验收。'
        if not professional
        else '专业预审需真实理由；看不懂或无法判断仍保持待审。',
        ink=MUTED,
        height=44,
    )
    nav.sheet_properties.tabColor = TEAL
    nav.sheet_view.zoomScale = 95
    nav.print_area = 'A1:E20'
    nav.page_setup.paperSize = nav.PAPERSIZE_A4
    nav.page_setup.fitToWidth = 1
    nav.page_setup.fitToHeight = 1
    nav.sheet_properties.pageSetUpPr.fitToPage = True
    wb.active = 0
    assert all(wb[s][cell].value == v for (s, cell), v in before.items())
    wb.save(target)
    saved = load_workbook(target)
    assert all(saved[s][cell].value == v for (s, cell), v in before.items())
    for s, dvs in validations.items():
        assert [(str(d.sqref), d.formula1) for d in saved[s].data_validations.dataValidation] == dvs
    return {
        'file': target.name,
        'original_nonempty_cells_preserved': len(before),
        'dropdowns_preserved': True,
        'sha256': hashlib.sha256(target.read_bytes()).hexdigest(),
    }


def main():
    OUT.mkdir(parents=True, exist_ok=False)
    results = [style(p, OUT / p.name) for p in sorted(SRC.glob('*.xlsx'))]
    (OUT / 'validation.json').write_text(
        json.dumps(
            {'presentation_only': True, 'source_directory': str(SRC.relative_to(ROOT)), 'results': results},
            ensure_ascii=False,
            indent=2,
        )
        + '\n'
    )
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
