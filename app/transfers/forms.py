from flask_wtf import FlaskForm
from wtforms import DecimalField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange


class TransferForm(FlaskForm):
    recipient_account_number = StringField(
        "Счёт получателя",
        validators=[DataRequired(), Length(min=19, max=19)],
    )
    amount = DecimalField(
        "Сумма перевода",
        places=2,
        validators=[DataRequired(), NumberRange(min=0.01, message="Сумма должна быть больше 0")],
    )
    comment = TextAreaField("Комментарий", validators=[Length(max=255)])
    submit = SubmitField("Перейти к подтверждению")


class ConfirmTransferForm(FlaskForm):
    submit = SubmitField("Подтвердить перевод")
