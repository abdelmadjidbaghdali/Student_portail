from models import db, User, MenuItem, TeacherMenuItem, TeacherMenuSubItem
from werkzeug.security import generate_password_hash
from config import Config



def init_db(app):
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
        
        # Create admin user if it doesn't exist
        if not User.query.filter_by(username=Config.ADMIN_USERNAME).first():
            admin = User(
                username=Config.ADMIN_USERNAME,
                email='admin@usthb.univ',
                is_admin=True
            )
            admin.set_password(Config.ADMIN_PASSWORD)
            student = User(
                username='akram',
                email='akram@usthb.univ',
                is_student=True
            )
            student.set_password('akram')

            teacher = User(
                username='islam',
                email='islam@usthb.univ',
                is_teacher=True
            )
            teacher.set_password('islam')

            doctor = User(
                username='doctor',
                email='doctor@usthb.univ',
                is_doctor=True
            )
            doctor.set_password('doctor')

            ats = User(
                username='ats',
                email='ats@usthb.univ',
                is_ats=True
            )
            ats.set_password('ats')

            db.session.add(admin)
            db.session.add(student)
            db.session.add(teacher)
            db.session.add(doctor)
            db.session.add(ats)
            
        # Add default menu items if they don't exist
        if MenuItem.query.count() == 0:
            default_items = [
                {'title': 'Mon Cursus', 'icon': 'school', 'order': 1},
                {'title': 'Résultat Orientation', 'icon': 'insights', 'order': 2},
                {'title': 'Emplois du Temps', 'icon': 'schedule', 'order': 3},
                {'title': 'Annonces', 'icon': 'campaign', 'order': 4},
                {'title': 'Doc. Pédagogiques', 'icon': 'description', 'order': 5},
                {'title': 'Bibliothèque', 'icon': 'menu_book', 'order': 6}
            ]
            
            for item in default_items:
                menu_item = MenuItem(
                    title=item['title'],
                    icon=item['icon'],
                    order=item['order']
                )
                db.session.add(menu_item)
    # Only add default items if none exist
        if TeacherMenuItem.query.count() == 0:
            default_items = [
                {
                    'id': 'Nouveautés',
                    'title': 'Nouveautés',
                    'icon': 'new_releases',
                    'order': 1,
                    'is_active': True,
                    'subitems': [{
                            'title': 'Berlitz Training Tes',
                            'icon': 'edit',
                            'url': '/teacher/berlitz-training-tes',
                            'order': 1
                        },]
                },
                {
                    'id': 'pedagogie',
                    'title': 'Pédagogie',
                    'icon': 'menu_book',
                    'order': 2,
                    'is_active': True,
                    'subitems': [
                        {
                            'title': 'Liste de mes étudiants',
                            'icon': 'groups',
                            'url': '/teacher/courses',
                            'order': 1
                        },
                        {
                            'title': 'Prime de rendement',
                            'icon': 'event_availablet',
                            'url': '/teacher/assignments',
                            'order': 2
                        },
                        {
                            'title': ' Doc. pour mes étudiants',
                            'icon': 'folder',
                            'url': '/teacher/exams',
                            'order': 3
                        }
                    ]
                },
                {
                    'id': 'Ressources',
                    'title': 'Ressources',
                    'icon': 'schedule',
                    'order': 3,
                    'is_active': True,
                    'subitems': []
                },
                {
                    'id': 'Gestion des stages',
                    'title': 'Gestion des stages',
                    'icon': 'work_outline',
                    'order': 4,
                    'is_active': True,
                    'subitems': [
                        {
                            'title': 'Sejour scientifique',
                            'icon': 'public',
                            'url': '',
                            'order': 1
                        },
                        {
                            'title': 'Perfectionnement',
                            'icon': 'trending_up',
                            'url': '',
                            'order': 2
                        },
                         {
                            'title': 'Manifestation scientifique',
                            'icon': 'mic',
                            'url': '',
                            'order': 3
                         }
                    ]
                },
                {
                    'id': 'Utiles',
                    'title': 'Utiles',
                    'icon': 'build',
                    'order': 5,
                    'is_active': True,
                    'subitems': [
                 {
                            'title': 'Dossier CSF',
                            'icon': 'folder_special',
                            'url': '',
                            'order': 1
                         },
                          {
                            'title': 'Page personnelle',
                            'icon': 'language',
                            'url': '',
                            'order': 2
                         },
                          {
                            'title': 'Textes Reglementaires',
                            'icon': 'description',
                            'url': '',
                            'order': 3
                         }

                    ]
                }
            ]
            
            for item_data in default_items:
                subitems_data = item_data.pop('subitems')
                
                item = TeacherMenuItem(**item_data)
                db.session.add(item)
                db.session.flush()  # Commit the item to get its ID
                
                for subitem_data in subitems_data:
                    subitem = TeacherMenuSubItem(parent_id=item.id, **subitem_data)
                    db.session.add(subitem)
                
            db.session.commit()
            print("Default teacher menu items added successfully.")
        else:
            print("Teacher menu items already exist. Skipping initialization.")

                    
        db.session.commit()