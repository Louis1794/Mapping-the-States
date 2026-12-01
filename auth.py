from auth import auth_bp



# Blueprint for login
auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login')
def login():
    return "Login Page"

@auth_bp.route('/logout')
def logout():
    # Use 'blueprint_name.function_name' inside url_for()
    return redirect(url_for('auth.login'))