from functools import wraps

from flask import Blueprint, abort, render_template
from flask_login import current_user, login_required

from app.admin.service import AdminService
from app.utils.security import mask_account_number


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(view_func):
    @wraps(view_func)
    @login_required
    def wrapped(*args, **kwargs):
        if not current_user.is_admin():
            abort(403)
        return view_func(*args, **kwargs)

    return wrapped


@admin_bp.route("/")
@admin_required
def dashboard():
    users = AdminService.get_users()
    transfers = AdminService.get_transfers()
    audit_logs = AdminService.get_audit_logs()[:10]
    return render_template(
        "admin/dashboard.html",
        users=users,
        transfers=transfers,
        audit_logs=audit_logs,
        mask_account_number=mask_account_number,
    )
