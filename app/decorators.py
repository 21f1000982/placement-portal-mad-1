from functools import wraps
from flask_login import current_user
from flask import redirect, url_for
from flask import abort


def role_required(role):
    def func(f):
        @wraps(f)
        def decorator(*args, **kwargs):
            if not current_user.is_authenticated or not current_user.is_active:
                return redirect(url_for('auth.login'))
            if not current_user.role == role:
                abort(403)
            return f(*args, **kwargs)
        return decorator
    return func

