"""Ro'yxat DOCX hujjati."""
from __future__ import annotations

import io
from datetime import datetime

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor


def build_teams_docx(teams: list[dict]) -> bytes:
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Cm(1.5)
    section.bottom_margin = Cm(1.5)
    section.left_margin = Cm(2)
    section.right_margin = Cm(1.5)

    title = doc.add_heading("ZAKOVAT — RO'YXATDAN O'TGAN JAMOALAR", level=1)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in title.runs:
        run.font.size = Pt(16)
        run.font.color.rgb = RGBColor(0x1A, 0x3A, 0x6E)

    info = doc.add_paragraph()
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = info.add_run(
        f"Jami jamoalar: {len(teams)}  •  "
        f"Sana: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
    )
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    doc.add_paragraph("")

    if not teams:
        p = doc.add_paragraph("Hozircha hech qanday jamoa ro'yxatdan o'tmagan.")
        p.runs[0].font.size = Pt(12)
    else:
        for i, t in enumerate(teams, 1):
            h = doc.add_heading(f"{i}. {t.get('team_name', 'Nomsiz')}", level=2)
            for run in h.runs:
                run.font.size = Pt(13)

            meta = doc.add_paragraph()
            meta.add_run(
                f"ID: {t.get('id')}  |  "
                f"Foydalanuvchi: {t.get('full_name') or t.get('username') or t.get('user_id')}  |  "
                f"A'zolar: {t.get('members_count', 0)}  |  "
                f"Vaqt: {t.get('created_at', '')}"
            ).font.size = Pt(9)

            members_raw = (t.get("members") or "").strip()
            members_list = [
                m.strip()
                for m in members_raw.replace(",", "\n").split("\n")
                if m.strip()
            ]
            if members_list:
                p = doc.add_paragraph()
                p.add_run("A'zolar:").bold = True
                for m in members_list:
                    doc.add_paragraph(m, style="List Number")
            else:
                doc.add_paragraph(members_raw or "—")

            doc.add_paragraph("")

    footer = doc.add_paragraph(
        f"ZakovatBot • {datetime.now().strftime('%d.%m.%Y %H:%M')}"
    )
    footer.runs[0].font.size = Pt(8)
    footer.runs[0].font.color.rgb = RGBColor(0x88, 0x88, 0x88)

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
