"""
routes/manager.py  ─  Manager Dashboard + Analytics
"""
from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from datetime import date, timedelta
from sqlalchemy import func
from models import db, User, TimesheetEntry, Project, Category

mgr_bp = Blueprint('manager', __name__)


def _require_manager():
    if not current_user.is_manager():
        abort(403)


# ── Manager Dashboard ─────────────────────────────────────────────────────────
@mgr_bp.route('/manager')
@login_required
def manager_dashboard():
    _require_manager()

    today       = date.today()
    week_start  = today - timedelta(days=today.weekday())
    month_start = today.replace(day=1)

    # ── KPI Cards ─────────────────────────────────────────────────────────────
    total_employees = User.query.filter_by(role='employee').count()
    total_entries   = TimesheetEntry.query.count()
    total_projects  = Project.query.filter_by(status='active').count()

    total_hours_this_month = (
        db.session.query(func.sum(TimesheetEntry.hours))
        .filter(TimesheetEntry.date >= month_start)
        .scalar() or 0
    )

    # ── Hours by Project (bar chart) ──────────────────────────────────────────
    proj_data = (
        db.session.query(Project.name, func.sum(TimesheetEntry.hours))
        .join(TimesheetEntry, TimesheetEntry.project_id == Project.id)
        .filter(TimesheetEntry.date >= month_start)
        .group_by(Project.name)
        .order_by(func.sum(TimesheetEntry.hours).desc())
        .all()
    )
    proj_labels = [r[0] for r in proj_data]
    proj_hours  = [float(r[1]) for r in proj_data]

    # ── Category breakdown (pie chart) ────────────────────────────────────────
    cat_data = (
        db.session.query(Category.name, Category.color,
                         func.sum(TimesheetEntry.hours))
        .join(TimesheetEntry, TimesheetEntry.category_id == Category.id)
        .filter(TimesheetEntry.date >= month_start)
        .group_by(Category.name, Category.color)
        .all()
    )
    cat_labels = [r[0] for r in cat_data]
    cat_colors = [r[1] for r in cat_data]
    cat_hours  = [float(r[2]) for r in cat_data]

    # ── Per-employee hours this week ──────────────────────────────────────────
    emp_data = (
        db.session.query(User.name, func.sum(TimesheetEntry.hours))
        .join(TimesheetEntry, TimesheetEntry.user_id == User.id)
        .filter(User.role == 'employee', TimesheetEntry.date >= week_start)
        .group_by(User.name)
        .order_by(func.sum(TimesheetEntry.hours).desc())
        .all()
    )
    emp_names = [r[0] for r in emp_data]
    emp_hours = [float(r[1]) for r in emp_data]

    # ── Over/Under-logged employees (< 32 hrs or > 50 hrs this week) ─────────
    anomalies = []
    for name, hrs in zip(emp_names, emp_hours):
        if hrs < 32:
            anomalies.append({'name': name, 'hours': hrs, 'type': 'under', 'badge': 'warning'})
        elif hrs > 50:
            anomalies.append({'name': name, 'hours': hrs, 'type': 'over',  'badge': 'danger'})

    # ── Recent entries table ──────────────────────────────────────────────────
    recent_entries = (
        TimesheetEntry.query
        .order_by(TimesheetEntry.created_at.desc())
        .limit(20).all()
    )

    return render_template(
        'manager_dashboard.html',
        total_employees=total_employees,
        total_entries=total_entries,
        total_projects=total_projects,
        total_hours_this_month=float(total_hours_this_month),
        proj_labels=proj_labels,
        proj_hours=proj_hours,
        cat_labels=cat_labels,
        cat_colors=cat_colors,
        cat_hours=cat_hours,
        emp_names=emp_names,
        emp_hours=emp_hours,
        anomalies=anomalies,
        recent_entries=recent_entries,
    )


# ── Analytics Page ────────────────────────────────────────────────────────────
@mgr_bp.route('/analytics')
@login_required
def analytics():
    _require_manager()

    today = date.today()

    # ── Daily hours for last 30 days (line chart) ─────────────────────────────
    thirty_ago = today - timedelta(days=29)
    daily_data = (
        db.session.query(TimesheetEntry.date, func.sum(TimesheetEntry.hours))
        .filter(TimesheetEntry.date >= thirty_ago)
        .group_by(TimesheetEntry.date)
        .order_by(TimesheetEntry.date)
        .all()
    )

    # Fill missing dates with 0
    date_map = {r[0]: float(r[1]) for r in daily_data}
    daily_labels = []
    daily_hours  = []
    for i in range(30):
        d = thirty_ago + timedelta(days=i)
        daily_labels.append(d.strftime('%b %d'))
        daily_hours.append(date_map.get(d, 0))

    # ── AI confidence distribution (histogram buckets) ────────────────────────
    conf_buckets = {'0-25%': 0, '26-50%': 0, '51-75%': 0, '76-100%': 0}
    entries = TimesheetEntry.query.all()
    for e in entries:
        c = float(e.ai_confidence or 0) * 100
        if   c <= 25:  conf_buckets['0-25%']   += 1
        elif c <= 50:  conf_buckets['26-50%']  += 1
        elif c <= 75:  conf_buckets['51-75%']  += 1
        else:          conf_buckets['76-100%'] += 1

    conf_labels  = list(conf_buckets.keys())
    conf_counts  = list(conf_buckets.values())

    # ── Anomaly spike detection (days where hours > mean + 2*std) ─────────────
    import statistics
    if len(daily_hours) >= 3:
        mean_h = statistics.mean(daily_hours)
        std_h  = statistics.stdev(daily_hours)
        spikes = [
            {'date': daily_labels[i], 'hours': daily_hours[i]}
            for i in range(len(daily_hours))
            if daily_hours[i] > mean_h + 2 * std_h and daily_hours[i] > 0
        ]
    else:
        spikes = []

    # ── Per-project entry count ───────────────────────────────────────────────
    proj_count = (
        db.session.query(Project.name, func.count(TimesheetEntry.id))
        .join(TimesheetEntry, TimesheetEntry.project_id == Project.id)
        .group_by(Project.name)
        .all()
    )
    proj_count_labels = [r[0] for r in proj_count]
    proj_count_values = [r[1] for r in proj_count]

    return render_template(
        'analytics.html',
        daily_labels=daily_labels,
        daily_hours=daily_hours,
        conf_labels=conf_labels,
        conf_counts=conf_counts,
        spikes=spikes,
        proj_count_labels=proj_count_labels,
        proj_count_values=proj_count_values,
    )
