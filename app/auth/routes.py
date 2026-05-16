from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required, login_user, logout_user

from app.auth.forms import LoginForm, RegistrationForm
from app.auth.service import AuthService


auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("transfers.dashboard"))

    form = RegistrationForm()
    if form.validate_on_submit():
        result = AuthService.register_user(
            full_name=form.full_name.data,
            email=form.email.data,
            password=form.password.data,
        )
        flash(result.message, "success" if result.success else "danger")
        if result.success:
            return redirect(url_for("auth.login"))
    return render_template("auth/register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("transfers.dashboard"))

    form = LoginForm()
    if form.validate_on_submit():
        result = AuthService.authenticate(form.email.data, form.password.data)
        flash(result.message, "success" if result.success else "danger")
        if result.success:
            login_user(result.user)
            return redirect(url_for("transfers.dashboard"))
    return render_template("auth/login.html", form=form)


@auth_bp.route("/logout")
@login_required
def logout():
    AuthService.logout(current_user)
    logout_user()
    flash("Вы вышли из системы.", "info")
    return redirect(url_for("auth.login"))
