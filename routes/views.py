from flask import Blueprint, render_template

views_bp = Blueprint('views', __name__)

@views_bp.route('/')
def index():
    return render_template('index.html')

@views_bp.route('/analytics')
def analytics():
    return render_template('analytics.html')

@views_bp.route('/explorer')
def explorer():
    return render_template('explorer.html')

@views_bp.route('/about')
def about():
    return render_template('about.html')
