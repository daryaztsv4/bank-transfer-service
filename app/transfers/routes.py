from flask import Blueprint, flash, redirect, render_template, session, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.models.account import Account
from app.transfers.forms import ConfirmTransferForm, TransferForm
from app.transfers.service import TransferService
from app.utils.security import mask_account_number


transfers_bp = Blueprint("transfers", __name__, url_prefix="/transfers")


@transfers_bp.route("/dashboard")
@login_required
def dashboard():
    account = current_user.account
    recent_transfers = TransferService.get_history_for_account(account.id)[:5]
    return render_template(
        "transfers/dashboard.html",
        account=account,
        recent_transfers=recent_transfers,
        mask_account_number=mask_account_number,
    )


@transfers_bp.route("/new", methods=["GET", "POST"])
@login_required
def new_transfer():
    form = TransferForm()
    if form.validate_on_submit():
        validation = TransferService.validate_transfer_request(
            sender_account=current_user.account,
            recipient_account_number=form.recipient_account_number.data,
            amount=form.amount.data,
            comment=form.comment.data,
        )
        if validation.success:
            session["pending_transfer"] = {
                "recipient_account_number": validation.recipient_account.account_number,
                "recipient_name": validation.recipient_account.user.full_name,
                "amount": str(validation.amount),
                "comment": (form.comment.data or "").strip(),
            }
            return redirect(url_for("transfers.confirm_transfer"))
        flash(validation.message, "danger")
    return render_template("transfers/new_transfer.html", form=form)


@transfers_bp.route("/confirm", methods=["GET", "POST"])
@login_required
def confirm_transfer():
    pending = session.get("pending_transfer")
    if not pending:
        flash("Нет операции для подтверждения.", "warning")
        return redirect(url_for("transfers.new_transfer"))

    form = ConfirmTransferForm()
    if form.validate_on_submit():
        recipient_account = Account.query.filter_by(
            account_number=pending["recipient_account_number"]
        ).first()
        if not recipient_account:
            session.pop("pending_transfer", None)
            flash("Счёт получателя больше не найден. Создайте перевод заново.", "danger")
            return redirect(url_for("transfers.new_transfer"))

        result = TransferService.execute_transfer(
            sender_account=current_user.account,
            recipient_account=recipient_account,
            amount=pending["amount"],
            comment=pending.get("comment", ""),
        )
        session.pop("pending_transfer", None)
        flash(result.message, "success" if result.success else "danger")
        if result.success:
            db.session.refresh(current_user.account)
            return redirect(url_for("transfers.history"))
    return render_template(
        "transfers/confirm_transfer.html",
        form=form,
        pending=pending,
        mask_account_number=mask_account_number,
    )


@transfers_bp.route("/history")
@login_required
def history():
    account = current_user.account
    transfers = TransferService.get_history_for_account(account.id)
    return render_template(
        "transfers/history.html",
        transfers=transfers,
        account=account,
        mask_account_number=mask_account_number,
    )
