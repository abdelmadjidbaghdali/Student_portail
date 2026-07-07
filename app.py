import os
from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash
from werkzeug.urls import url_parse

from config import Config
from models import db, User, MenuItem, TeacherMenuItem, TeacherMenuSubItem
from database import init_db

app = Flask(__name__)
app.config.from_object(Config)

# Initialize database
init_db(app)

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.is_admin:
            return redirect(url_for('admin_dashboard'))
        elif current_user.is_doctor:
            return redirect(url_for('doctor_dashboard'))
        elif current_user.is_teacher:
            return redirect(url_for('teacher_dashboard'))
        elif current_user.is_ats:
            return redirect(url_for('ats_dashboard'))
        elif current_user.is_student:
            return redirect(url_for('student_dashboard'))
        
    return render_template('home.html')

@app.route('/student-login', methods=['GET', 'POST'])
def studentLogin():
    if current_user.is_authenticated:
        return redirect(url_for('student_dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user is None or not user.check_password(password):
            flash('Nom d\'utilisateur ou mot de passe invalide')
            return redirect(url_for('studentLogin'))
            
        login_user(user)
        
        next_page = request.args.get('next')
        if not next_page or url_parse(next_page).netloc != '':
            if user.is_admin:
                next_page = url_for('admin_dashboard')
            elif user.is_student:
                next_page = url_for('student_dashboard')
            else:
                next_page = url_for('login')
                
        return redirect(next_page)
        
    return render_template('login_student.html')



@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user is None or not user.check_password(password):
            flash('Nom d\'utilisateur ou mot de passe invalide')
            return redirect(url_for('login'))
            
        login_user(user)
        
        next_page = request.args.get('next')
        if not next_page or url_parse(next_page).netloc != '':
            if user.is_doctor:
                next_page = url_for('doctor_dashboard')
            elif user.is_teacher:
                next_page = url_for('teacher_dashboard')
            elif user.is_ats:
                next_page = url_for('ats_dashboard')
            elif user.is_admin:
                next_page = url_for('admin_dashboard')
            else:
                next_page = url_for('login')
                
        return redirect(next_page)
        
    return render_template('login_ens.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/doctor/dashboard')
@login_required
def doctor_dashboard():
    if current_user.is_doctor:
        return render_template('doctor/dashboard.html')
    else:
        flash('Accès non autorisé')
        return redirect(url_for('login'))
        
@app.route('/teacher/dashboard')
@login_required
def teacher_dashboard():
    if current_user.is_teacher:
        teacher_menu_items = TeacherMenuItem.query.order_by(TeacherMenuItem.order).all()

        return render_template('teacher/dashboard.html', 
                               teacher_menu_items=teacher_menu_items)
    else:
        flash('Accès non autorisé')
        return redirect(url_for('login'))

@app.route('/ats/dashboard')
@login_required
def ats_dashboard():
    if current_user.is_ats:
        return render_template('ats/dashboard.html')
    else:
        flash('Accès non autorisé')
        return redirect(url_for('login'))

@app.route('/student/dashboard')
@login_required
def student_dashboard():
    if current_user.is_admin:
        return redirect(url_for('admin_dashboard'))
        
    # Get active menu items sorted by order
    menu_items = MenuItem.query.filter_by(is_active=True).order_by(MenuItem.order).all()
    return render_template('student/dashboard.html', menu_items=menu_items)

# Admin routes
@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        flash('Accès non autorisé')
        return redirect(url_for('student_dashboard'))
    
    # Get statistics for the dashboard
    menu_items_count = MenuItem.query.count()
    users_count = User.query.count()
        
    return render_template('admin/dashboard.html', 
                          menu_items_count=menu_items_count,
                          users_count=users_count)

@app.route('/admin/menu_items', methods=['GET', 'POST'])
@login_required
def admin_menu_items():
    if not current_user.is_admin:
        flash('Accès non autorisé')
        return redirect(url_for('student_dashboard'))
        
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'add':
            title = request.form.get('title')
            icon = request.form.get('icon')
            
            # Find the highest order and add 1
            highest_order = db.session.query(db.func.max(MenuItem.order)).scalar() or 0
            
            new_item = MenuItem(
                title=title,
                icon=icon,
                order=highest_order + 1,
                is_active=True
            )
            
            db.session.add(new_item)
            db.session.commit()
            
            flash(f'Menu item "{title}" added successfully')
            
        elif action == 'update':
            item_id = request.form.get('item_id')
            title = request.form.get('title')
            icon = request.form.get('icon')
            order = request.form.get('order')
            is_active = 'is_active' in request.form
            
            item = MenuItem.query.get(item_id)
            if item:
                item.title = title
                item.icon = icon
                item.order = order
                item.is_active = is_active
                db.session.commit()
                flash(f'Menu item "{title}" updated successfully')
            
        elif action == 'delete':
            item_id = request.form.get('item_id')
            item = MenuItem.query.get(item_id)
            
            if item:
                db.session.delete(item)
                db.session.commit()
                flash(f'Menu item "{item.title}" deleted successfully')
                
        return redirect(url_for('admin_menu_items'))
            
    # Get all menu items sorted by order
    menu_items = MenuItem.query.order_by(MenuItem.order).all()
    return render_template('admin/menu_items.html', menu_items=menu_items)

@app.route('/admin/teacher-menu-items', methods=['GET', 'POST'])
def admin_teacher_menu_items():
    """Handle teacher menu items management."""
    
    # Handle POST requests (form submissions)
    if request.method == 'POST':
        action = request.form.get('action')
        
        # Add new menu item
        if action == 'add':
            id_name = request.form.get('id_name')
            title = request.form.get('title')
            icon = request.form.get('icon')
            
            # Check if menu item with same ID already exists
            existing_item = TeacherMenuItem.query.filter_by(id=id_name).first()
            if existing_item:
                flash('Un élément de menu avec cet ID existe déjà.', 'danger')
            else:
                # Get max order and add 1, or start at 1 if no items exist
                max_order = db.session.query(db.func.max(TeacherMenuItem.order)).scalar() or 0
                
                new_item = TeacherMenuItem(
                    id=id_name,
                    title=title,
                    icon=icon,
                    order=max_order + 1,
                    is_active=True
                )
                
                db.session.add(new_item)
                db.session.commit()
                flash('Élément de menu ajouté avec succès.', 'success')
        
        # Update existing menu item
        elif action == 'update':
            item_id = request.form.get('item_id')
            id_name = request.form.get('id_name')
            title = request.form.get('title')
            icon = request.form.get('icon')
            order = request.form.get('order')
            is_active = 'is_active' in request.form
            
            menu_item = TeacherMenuItem.query.get(item_id)
            if menu_item:
                # If ID changed, check if new ID already exists (unless it's the same item)
                if id_name != item_id:
                    existing_item = TeacherMenuItem.query.filter_by(id=id_name).first()
                    if existing_item:
                        flash('Un élément de menu avec cet ID existe déjà.', 'danger')
                        return redirect(url_for('admin_teacher_menu_items'))
                
                # If we're changing the ID, we need to create a new item and delete the old one
                # because SQLAlchemy doesn't allow changing the primary key
                if id_name != item_id:
                    new_item = TeacherMenuItem(
                        id=id_name,
                        title=title,
                        icon=icon,
                        order=int(order),
                        is_active=is_active
                    )
                    
                    # Get all subitems of the old menu item
                    subitems = TeacherMenuSubItem.query.filter_by(parent_id=item_id).all()
                    
                    # Add the new item
                    db.session.add(new_item)
                    db.session.flush()  # Flush to get the ID
                    
                    # Create new subitems with new parent ID
                    for subitem in subitems:
                        new_subitem = TeacherMenuSubItem(
                            parent_id=id_name,
                            title=subitem.title,
                            icon=subitem.icon,
                            url=subitem.url,
                            order=subitem.order
                        )
                        db.session.add(new_subitem)
                    
                    # Delete the old item (which will cascade delete its subitems)
                    db.session.delete(menu_item)
                else:
                    # Just update fields
                    menu_item.title = title
                    menu_item.icon = icon
                    menu_item.order = int(order)
                    menu_item.is_active = is_active
                
                db.session.commit()
                flash('Élément de menu mis à jour avec succès.', 'success')
            else:
                flash('Élément de menu non trouvé.', 'danger')
        
        # Delete menu item
        elif action == 'delete':
            item_id = request.form.get('item_id')
            menu_item = TeacherMenuItem.query.get(item_id)
            
            if menu_item:
                db.session.delete(menu_item)
                db.session.commit()
                flash('Élément de menu supprimé avec succès.', 'success')
            else:
                flash('Élément de menu non trouvé.', 'danger')
        
        # Add subitem to menu item
        elif action == 'add_subitem':
            parent_id = request.form.get('parent_id')
            title = request.form.get('title')
            icon = request.form.get('icon')
            url = request.form.get('url')
            order = request.form.get('order')
            
            parent = TeacherMenuItem.query.get(parent_id)
            if parent:
                new_subitem = TeacherMenuSubItem(
                    parent_id=parent_id,
                    title=title,
                    icon=icon,
                    url=url,
                    order=int(order)
                )
                
                db.session.add(new_subitem)
                db.session.commit()
                flash('Sous-élément ajouté avec succès.', 'success')
            else:
                flash('Élément parent non trouvé.', 'danger')
        
        # Delete subitem
        elif action == 'delete_subitem':
            subitem_id = request.form.get('subitem_id')
            subitem = TeacherMenuSubItem.query.get(subitem_id)
            
            if subitem:
                db.session.delete(subitem)
                db.session.commit()
                flash('Sous-élément supprimé avec succès.', 'success')
            else:
                flash('Sous-élément non trouvé.', 'danger')
        
        # Redirect to same page to prevent form resubmission
        return redirect(url_for('admin_teacher_menu_items'))
    
    # GET request - display the page
    # Get all teacher menu items ordered by their order field
    teacher_menu_items = TeacherMenuItem.query.order_by(TeacherMenuItem.order).all()
    
    return render_template('admin/teacher_menu_items.html', teacher_menu_items=teacher_menu_items)


if __name__ == '__main__':
    app.run(debug=True)