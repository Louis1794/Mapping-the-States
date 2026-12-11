from flask import abort
from mongoengine import ValidationError


def get_or_404(model, pk):
    try:
        obj = model.objects(id=pk).first()
    except ValidationError:
        obj = None
    if obj is None:
        abort(404)
    return obj


def flash_form_errors(form):
    from flask import flash
    for field, errors in form.errors.items():
        for err in errors:
            flash(f"{getattr(form, field).label.text}: {err}", "error")
