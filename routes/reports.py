"""
routes/reports.py  ─  CSV + PDF export
"""
import csv
import io
from datetime import date, datetime
from flask import (Blueprint, render_template, request, make_response,
                   flash, redirect, url_for)
from flask_login import login_required, current_user
from sqlalchemy import func
from models import db, TimesheetEntry, User, Project, Category
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import (SimpleDocTemplate, Table, TableStyle,
                                Paragraph, Spacer, HRFlowable)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER

rpt_bp = Blueprint('reports', __name__)


def _get_entries(user_id=None, project_id=None, start=None, end=None):
    q = TimesheetEntry.query
    if user_id:
        q = q.filter(TimesheetEntry.user_id == user_id)
    if project_id:
        q = q.filter(TimesheetEntry.project_id == project_id)
    if start:
        q = q.filter(TimesheetEntry.date >= start)
    if end:
        q = q.filter(TimesheetEntry.date <= end)
    return q.order_by(TimesheetEntry.date).all()


# ── Reports Page ──────────────────────────────────────────────────────────────
@rpt_bp.route('/reports')
@login_required
def reports():
    users    = User.query.filter_by(role='employee').all() if current_user.is_manager() else []
    projects = Project.query.all()
    return render_template('reports.html', users=users, projects=projects,
                           today=str(date.today()))


# ── CSV Export ────────────────────────────────────────────────────────────────
@rpt_bp.route('/export/csv')
@login_required
def export_csv():
    uid        = request.args.get('user_id',    type=int)
    pid        = request.args.get('project_id', type=int)
    start      = request.args.get('start')
    end        = request.args.get('end')

    # Employees can only export their own data
    if not current_user.is_manager():
        uid = current_user.id

    entries = _get_entries(uid, pid, start, end)

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(['Date', 'Employee', 'Department', 'Project',
                     'Category', 'Hours', 'Description',
                     'AI Suggested Category', 'AI Confidence %', 'Confirmed'])

    for e in entries:
        writer.writerow([
            e.date,
            e.user.name        if e.user     else '',
            e.user.department  if e.user     else '',
            e.project.name     if e.project  else '',
            e.category.name    if e.category else 'Untagged',
            float(e.hours),
            e.description,
            e.ai_suggested_category or '',
            f"{float(e.ai_confidence or 0)*100:.0f}%",
            'Yes' if e.is_confirmed else 'No',
        ])

    response = make_response(output.getvalue())
    response.headers['Content-Disposition'] = (
        f'attachment; filename=timesense_report_{date.today()}.csv'
    )
    response.headers['Content-Type'] = 'text/csv'
    return response


# ── PDF Export ────────────────────────────────────────────────────────────────
@rpt_bp.route('/export/pdf')
@login_required
def export_pdf():
    uid   = request.args.get('user_id',    type=int)
    pid   = request.args.get('project_id', type=int)
    start = request.args.get('start')
    end   = request.args.get('end')

    if not current_user.is_manager():
        uid = current_user.id

    entries = _get_entries(uid, pid, start, end)

    # ── PDF construction ──────────────────────────────────────────────────────
    buffer = io.BytesIO()
    doc    = SimpleDocTemplate(buffer, pagesize=A4,
                               leftMargin=1.5*cm, rightMargin=1.5*cm,
                               topMargin=2*cm, bottomMargin=2*cm)

    styles  = getSampleStyleSheet()
    title_s = ParagraphStyle('title', parent=styles['Title'],
                              fontSize=18, textColor=colors.HexColor('#1a237e'),
                              spaceAfter=6, alignment=TA_CENTER)
    sub_s   = ParagraphStyle('sub', parent=styles['Normal'],
                              fontSize=10, textColor=colors.grey,
                              spaceAfter=4, alignment=TA_CENTER)
    body_s  = styles['BodyText']

    story = []

    # Header
    story.append(Paragraph('⏱ TimeSense — Timesheet Report', title_s))
    story.append(Paragraph(
        f'Generated: {datetime.now().strftime("%d %b %Y, %I:%M %p")}  |  '
        f'Period: {start or "All time"} → {end or "Today"}',
        sub_s))
    story.append(HRFlowable(width='100%', thickness=1,
                             color=colors.HexColor('#3f51b5'), spaceAfter=12))

    # Summary stats
    total_hours   = sum(float(e.hours) for e in entries)
    total_entries = len(entries)
    story.append(Paragraph(
        f'<b>Total Entries:</b> {total_entries}  &nbsp;&nbsp;  '
        f'<b>Total Hours:</b> {total_hours:.1f} h',
        body_s))
    story.append(Spacer(1, 12))

    # Table
    header = ['Date', 'Employee', 'Project', 'Category', 'Hrs', 'Description']
    rows   = [header]
    for e in entries:
        rows.append([
            str(e.date),
            e.user.name       if e.user     else '',
            e.project.name    if e.project  else '',
            e.category.name   if e.category else 'Untagged',
            f"{float(e.hours):.1f}",
            e.description[:60] + ('…' if len(e.description) > 60 else ''),
        ])

    col_widths = [2.3*cm, 3.5*cm, 3.5*cm, 3.0*cm, 1.3*cm, 5.5*cm]
    tbl = Table(rows, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(TableStyle([
        ('BACKGROUND',  (0, 0), (-1, 0),  colors.HexColor('#1a237e')),
        ('TEXTCOLOR',   (0, 0), (-1, 0),  colors.white),
        ('FONTNAME',    (0, 0), (-1, 0),  'Helvetica-Bold'),
        ('FONTSIZE',    (0, 0), (-1, 0),  9),
        ('ALIGN',       (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN',      (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTSIZE',    (0, 1), (-1, -1), 8),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1),
         [colors.white, colors.HexColor('#e8eaf6')]),
        ('GRID',        (0, 0), (-1, -1), 0.5, colors.HexColor('#c5cae9')),
        ('TOPPADDING',  (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING',(0, 0),(-1, -1), 4),
    ]))
    story.append(tbl)

    doc.build(story)
    buffer.seek(0)

    response = make_response(buffer.read())
    response.headers['Content-Disposition'] = (
        f'attachment; filename=timesense_report_{date.today()}.pdf'
    )
    response.headers['Content-Type'] = 'application/pdf'
    return response
