from flask import Flask, redirect, url_for
from flask_login import LoginManager
from flask_mail import Mail
import os
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.executors.pool import ThreadPoolExecutor, ProcessPoolExecutor
from apscheduler.executors.asyncio import AsyncIOExecutor

from flask import Flask, jsonify

from api.auth import User, mail
from api.mongo_handler import get_user_by_id
from api.email_service import check_and_send_reminders

# Load environment variables from .env file if it exists
try:
    from dotenv import load_dotenv
    dotenv_path = os.path.join(os.path.dirname(__file__), '..', '.env')
    load_dotenv(dotenv_path=dotenv_path, encoding='utf-8')
except ImportError:
    pass  # python-dotenv not installed, skip loading .env

# Initialize extensions
login_manager = LoginManager()

def create_app():
    app = Flask(__name__, template_folder=os.path.join(os.path.dirname(__file__), '..', 'templates'))

    # Validate required environment variables
    required_env_vars = ['SECRET_KEY', 'MAIL_USERNAME', 'MAIL_PASSWORD', 'MAIL_DEFAULT_SENDER', 'SYSTEM_SENDER_EMAIL', 'SYSTEM_APP_PASSWORD']
    missing_vars = [var for var in required_env_vars if not os.environ.get(var)]
    if missing_vars:
        import sys
        print(f"ERROR: Missing required environment variables: {', '.join(missing_vars)}", file=sys.stderr)
        sys.exit(1)

    @app.errorhandler(404)
    def not_found(e):
        return jsonify(error="Not found"), 404

    @app.errorhandler(500)
    def internal_error(e):
        # Log the error and return JSON response
        import traceback
        try:
            traceback.print_exc()
        except OSError:
            pass
        return jsonify(error=str(e)), 500

    @app.errorhandler(Exception)
    def handle_exception(e):
        # Log the error and return JSON response
        import traceback
        try:
            traceback.print_exc()
        except OSError:
            # Ignore OSError when printing traceback (e.g., invalid file descriptor)
            pass
        return jsonify(error=str(e)), 500

    @login_manager.user_loader
    def load_user(user_id):
        user_data = get_user_by_id(user_id)
        if user_data:
            return User(
                id=user_data['id'],
                email=user_data['email'],
                password_hash=user_data['password_hash']
            )
        return None

    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 587))
    app.config['MAIL_USE_TLS'] = os.environ.get('MAIL_USE_TLS', 'true').lower() in ['true', '1', 't']
    app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD')
    app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_DEFAULT_SENDER', app.config['MAIL_USERNAME'])

    # Session configuration to prevent automatic logout
    app.config['PERMANENT_SESSION_LIFETIME'] = 30 * 24 * 60 * 60  # 30 days
    app.config['SESSION_PERMANENT'] = True

    # Initialize extensions with app
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    mail.init_app(app)

    @app.route('/')
    def home():
        return redirect(url_for('auth.login'))

    @app.route('/favicon.ico')
    def favicon():
        return '', 404

    @app.route('/cron/reminders')
    def cron_reminders():
        print("INFO: Cron job /cron/reminders triggered")
        try:
            with app.app_context():
                check_and_send_reminders(app)
            print("SUCCESS: Cron job /cron/reminders completed successfully")
            return 'Reminders checked successfully', 200
        except Exception as e:
            print(f"ERROR: Error in cron job /cron/reminders: {e}")
            import traceback
            try:
                traceback.print_exc()
            except OSError:
                pass
            return f'Error checking reminders: {str(e)}', 500

    # Register blueprints
    from api.auth import auth_bp
    from api.reminders import reminders_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(reminders_bp)

    # Set up background scheduler for email reminders (only for local development, not Vercel)
    if os.environ.get('VERCEL'):
        print("WARNING: VERCEL environment detected - background scheduler disabled")
    else:
        print("INFO: Starting background scheduler for reminders")
        try:
            scheduler = BackgroundScheduler(executors={
                'default': ThreadPoolExecutor(20),
                'processpool': ProcessPoolExecutor(5)
            })

            # Schedule check_and_send_reminders to run every 5 minutes
            scheduler.add_job(
                func=check_and_send_reminders,
                args=[app],
                trigger=IntervalTrigger(minutes=5),
                id='check_reminders',
                name='Check and send due reminders',
                replace_existing=True
            )

            # Start the scheduler
            scheduler.start()
            print("SUCCESS: Background scheduler started - will check reminders every 5 minutes")

            # Shut down the scheduler when exiting the app
            import atexit
            atexit.register(lambda: scheduler.shutdown())
        except Exception as e:
            import traceback
            print("ERROR: Failed to start background scheduler:", e)
            try:
                traceback.print_exc()
            except OSError:
                pass

    return app

# For Vercel deployment
app = create_app()
