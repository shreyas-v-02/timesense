"""
routes/timesheet.py  ─  Timesheet entry + AI auto-tag API
"""
from flask import (Blueprint, render_template, redirect, url_for,
                   flash, request, jsonify)
from flask_login import login_required, current_user
from datetime import date, timedelta
from sqlalchemy import func
from models import db, TimesheetEntry, Project, Category
from ml.auto_tagger import predict_category

ts_bp = Blueprint('timesheet', __name__)


# ── Employee Dashboard ────────────────────────────────────────────────────────
@ts_bp.route('/dashboard')
@login_required
def dashboard():
    # Recent 10 entries for this employee
    entries = (TimesheetEntry.query
               .filter_by(user_id=current_user.id)
               .order_by(TimesheetEntry.date.desc())
               .limit(10).all())

    # Stats: total hours this week
    today      = date.today()
    week_start = today - timedelta(days=today.weekday())
    week_hours = (db.session.query(func.sum(TimesheetEntry.hours))
                  .filter(TimesheetEntry.user_id == current_user.id,
                          TimesheetEntry.date >= week_start)
                  .scalar() or 0)

    # Stats: total hours this month
    month_start = today.replace(day=1)
    month_hours = (db.session.query(func.sum(TimesheetEntry.hours))
                   .filter(TimesheetEntry.user_id == current_user.id,
                           TimesheetEntry.date >= month_start)
                   .scalar() or 0)

    # Category breakdown for current month (for pie chart)
    cat_data = (db.session.query(Category.name, Category.color,
                                 func.sum(TimesheetEntry.hours))
                .join(TimesheetEntry, TimesheetEntry.category_id == Category.id)
                .filter(TimesheetEntry.user_id == current_user.id,
                        TimesheetEntry.date >= month_start)
                .group_by(Category.name, Category.color)
                .all())

    cat_labels = [r[0] for r in cat_data]
    cat_colors = [r[1] for r in cat_data]
    cat_hours  = [float(r[2] or 0) for r in cat_data]

    return render_template('dashboard.html',
                           entries=entries,
                           week_hours=float(week_hours),
                           month_hours=float(month_hours),
                           cat_labels=cat_labels,
                           cat_colors=cat_colors,
                           cat_hours=cat_hours)


# ── Log a Task ────────────────────────────────────────────────────────────────
@ts_bp.route('/log-task', methods=['GET', 'POST'])
@login_required
def log_task():
    projects   = Project.query.filter_by(status='active').all()
    categories = Category.query.order_by(Category.name).all()

    if request.method == 'POST':
        description  = request.form.get('description', '').strip()
        project_id   = request.form.get('project_id')
        category_id  = request.form.get('category_id')
        hours        = request.form.get('hours')
        task_date    = request.form.get('date') or str(date.today())
        is_confirmed = request.form.get('ai_confirmed', '0') == '1'

        # ── Validation ─────────────────────────────────────────────────────
        errors = []
        if not description:
            errors.append('Task description is required.')
        if not project_id:
            errors.append('Please select a project.')
        if not hours:
            errors.append('Hours worked is required.')
        else:
            try:
                hours = float(hours)
                if hours <= 0 or hours > 24:
                    errors.append('Hours must be between 0 and 24.')
            except ValueError:
                errors.append('Invalid hours value.')

        if errors:
            for e in errors:
                flash(e, 'danger')
            return render_template('log_task.html',
                                   projects=projects, categories=categories)

        # ── AI suggestion for confirmation tracking ─────────────────────────
        ai_result = predict_category(description)

        entry = TimesheetEntry(
            user_id               = current_user.id,
            project_id            = int(project_id),
            category_id           = int(category_id) if category_id else None,
            date                  = task_date,
            hours                 = hours,
            description           = description,
            ai_suggested_category = ai_result['category'],
            ai_confidence         = ai_result['confidence'],
            is_confirmed          = is_confirmed,
        )
        db.session.add(entry)
        db.session.commit()

        flash('✅ Task logged successfully!', 'success')
        return redirect(url_for('timesheet.dashboard'))

    return render_template('log_task.html',
                           projects=projects, categories=categories,
                           today=str(date.today()))


# ── Delete Entry ──────────────────────────────────────────────────────────────
@ts_bp.route('/delete-entry/<int:entry_id>', methods=['POST'])
@login_required
def delete_entry(entry_id):
    entry = TimesheetEntry.query.get_or_404(entry_id)
    if entry.user_id != current_user.id:
        flash('Unauthorised action.', 'danger')
        return redirect(url_for('timesheet.dashboard'))
    db.session.delete(entry)
    db.session.commit()
    flash('Entry deleted.', 'info')
    return redirect(url_for('timesheet.dashboard'))


# ── REST: Auto-tag API ────────────────────────────────────────────────────────
@ts_bp.route('/api/auto-tag', methods=['POST'])
@login_required
def api_auto_tag():
    """
    POST JSON: { "description": "some task text" }
    Returns:   { "category": "...", "confidence_pct": 82, "all_scores": {...} }
    """
    data = request.get_json(silent=True) or {}
    desc = data.get('description', '').strip()

    if not desc:
        return jsonify({'error': 'description is required'}), 400

    result = predict_category(desc)
    return jsonify(result)
