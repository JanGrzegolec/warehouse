# Importy
from flask import Flask, abort, render_template, redirect, url_for, flash, session, request, jsonify
from flask_bootstrap import Bootstrap5
from flask_login import UserMixin, login_user, LoginManager, current_user, logout_user, current_user
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.orm import relationship
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func, or_
import time
from sqlalchemy.exc import IntegrityError
from flask_mail import Mail,Message
import secrets
import string
import random
from forms import *
from forms import RegistrationForm
from datetime import datetime
from sqlalchemy import or_
from flask_sqlalchemy import SQLAlchemy

# ======================================================================================================================================== #
                                                        # --- Sekcja konfiguracji aplikacji --- #
# ======================================================================================================================================== #


# Inicjalizacja aplikacji Flask
app = Flask(__name__)
app.config['SECRET_KEY'] = '8BYkEfBA6O6donzWlSihBXox7C0sKR6b'
Bootstrap5(app)


# Konfiguracja Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)


# Konfiguracja Flask-Mail
app.config['MAIL_SERVER'] = 'smtp.office365.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USERNAME'] = 'magazynek18@outlook.com'
app.config['MAIL_PASSWORD'] = 'Testowanie18'
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USE_SSL'] = False

mail = Mail(app)


# Konfiguracja bazy danych SQLAlchemy
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///posts.db'
db = SQLAlchemy()
db.init_app(app)

# Definicja klas modeli
class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    login = db.Column(db.String(20),unique =True,nullable=False)
    password = db.Column(db.String(100),nullable=False)
    name= db.Column(db.String(30),nullable=False)
    last_name= db.Column(db.String(30),nullable=False)
    city = db.Column(db.String(30),nullable=False)
    postal_code = db.Column(db.String(6),nullable=False)
    street = db.Column(db.String(20),nullable=False)
    street_number = db.Column(db.String,nullable=False)
    flat_number = db.Column(db.String)                 
    pesel = db.Column(db.String(30), unique = True,nullable=False)
    birth_date = db.Column(db.Date,nullable=False)
    sex = db.Column(db.String(15))
    email = db.Column(db.String(100), unique=True,nullable=False)
    phone = db.Column(db.Integer)
    pass_ch_req=db.Column(db.String)
    password_history=db.Column(db.String)
    roles = relationship("UserRole", back_populates="user")

class Role(db.Model):
    __tablename__ = "roles"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))

    users = relationship("UserRole", back_populates="role")

class UserRole(db.Model):
    __tablename__ = "user_roles"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'))

    role = relationship("Role", back_populates="users")
    user = relationship("User", back_populates="roles")

class Warehouse_Item(db.Model):
    __tablename__ = "warehouse"
    id = db.Column(db.Integer, primary_key=True)
    item_name = db.Column(db.String(100), nullable=False)
    item_type = db.Column(db.String(50), nullable=False)
    unit = db.Column(db.String(20), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    net_price = db.Column(db.Float, nullable=False)
    vat_rate = db.Column(db.String(10), nullable=False)
    description = db.Column(db.Text, nullable=True)
    supplier = db.Column(db.String(100), nullable=False)
    delivery_date = db.Column(db.Date, nullable=False)
    register_date = db.Column(db.Date, nullable=False)
    registrant_name = db.Column(db.String(100), nullable=False)
    planned_vat_rate = db.Column(db.String(10))
    planned_vat_date = db.Column(db.Date)

    # Definicja modelu ItemType
class ItemType(db.Model):
    __tablename__ = 'ItemType'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

# Definicja modelu Unit
class Unit(db.Model):
    __tablename__ = 'Unit'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(20), nullable=False)

# Definicja modelu VatRate
class VatRate(db.Model):
    __tablename__ = 'VatRate'
    id = db.Column(db.Integer, primary_key=True)
    rate = db.Column(db.Integer, nullable=False)

# Obsługa logowania użytkownika
@login_manager.user_loader
def load_user(user_id):
    return db.get_or_404(User, user_id)


# Tworzenie tabel w bazie danych, jeśli nie istnieją
with app.app_context():
    db.create_all()
    for role_name in ['admin', 'pracownik', 'sprzedawca']:
        existing_role = Role.query.filter_by(name=role_name).first()
        if not existing_role:
            role = Role(name=role_name)
            db.session.add(role)
            db.session.commit()


# ======================================================================================================================================== #
                                                        # --- Sekcja dekoratorów --- #
# ======================================================================================================================================== #


def worker_only(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('login'))

        if 'admin' not in [role.role.name for role in current_user.roles] and 'pracownik' not in [role.role.name for role in current_user.roles]:
            return abort(403)

        return f(*args, **kwargs)

    return decorated_function


def admin_only(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('login'))

        if current_user.id != 1 and 'admin' not in [role.role.name for role in current_user.roles]:
            return abort(403)

        return f(*args, **kwargs)

    return decorated_function


def salesman_only(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('login'))

        if 'admin' not in [role.role.name for role in current_user.roles] and 'sprzedawca' not in [role.role.name for role in current_user.roles]:
            return abort(403)

        return f(*args, **kwargs)

    return decorated_function


# ======================================================================================================================================== #
                                                        # --- Sekcja widoków --- #
# ======================================================================================================================================== #


# Główna strona
@app.route('/', methods=['GET', 'POST'])
def mainpage():
    form = ChangePasswordForm()
    show_password_change = is_password_required()

    if form.validate_on_submit() and is_password_required():
        user = current_user
        password = form.new_password.data
        isUsed=is_used(user, password)
        if isUsed:
            flash('Hasło bylo uzyte','modal')
            return render_template("index.html", show_password_change=show_password_change, form=form)


        if not isUsed:
            set_password(user, password)
            current_user.pass_ch_req = 0
            db.session.commit()
            show_password_change = False
            return render_template("index.html", show_password_change=show_password_change, form=form)

    else:
        show_password_change = is_password_required()
        return render_template("index.html", show_password_change=show_password_change, form=form)


# Strona testowa dla pracownika
@app.route('/pracownik-test')
@worker_only
def worker():
    return render_template("worker.html")


# Strona testowa dla sprzedawcy
@app.route('/sprzedawca-test')
@salesman_only
def salesman():
    return render_template("salesman.html")


# Strona edycji profilu
@app.route('/edit-profile', methods=['GET', 'POST'])
def edit_profile():

    form = AddUserForm()

    if request.method == 'POST' and form.validate_on_submit():
        user = User.query.get(current_user.id)


        result = db.session.execute(db.select(User).where(User.email == form.email.data)).scalar()
        if result and result.id != current_user.id:
            flash("Taki e-mail już istnieje!")
            return render_template('edit-profile.html', form=form, user=user)

        result = db.session.execute(db.select(User).where(User.pesel == form.pesel.data)).scalar()
        if result and result.id != current_user.id:
            flash("Taki pesel już istnieje!")
            return render_template('edit-profile.html', form=form, user=user)


        user.name = form.name.data
        user.email = form.email.data
        user.password = generate_password_hash(
            form.password.data,
            method='pbkdf2:sha256',
            salt_length=8
        )
        
        db.session.commit()


    return render_template('edit-profile.html', form=form, current_user=current_user)

#Strona do zarządzania magazynem
@app.route('/magazyn-zarzadzanie')
@worker_only
def magazine():
    return render_template('magazine.html')


# ======================================================================================================================================== #
                                                        # --- Sekcja administratora --- #
# ======================================================================================================================================== #


# Strona dodawania użytkownika
@app.route('/adduser', methods=['GET', 'POST'])
@admin_only
def add_user():
    try:

        form = AddUserForm()


        existing_errors = []

        existing_email = db.session.execute(db.select(User).where(User.email == form.email.data)).scalar()
        if existing_email:
            existing_errors.append("Ten adres e-mail jest już zarejestrowany.")

        existing_login = db.session.execute(db.select(User).where(User.login == form.login.data)).scalar()
        if existing_login:
            existing_errors.append("Ten login jest już zajęty.")

        existing_pesel = db.session.execute(db.select(User).where(User.pesel == form.pesel.data)).scalar()
        if existing_pesel:
            existing_errors.append("Ten numer PESEL już istnieje w bazie danych.")

        if existing_errors:
            for error in existing_errors:
                flash(error, 'error')
            return render_template('add_user.html', form=form)
        
        if form.validate_on_submit():
                hash_and_salted_password = generate_password_hash(
                    form.password.data,
                    method='pbkdf2:sha256',
                    salt_length=8
                )

                new_user = User(
                    login=form.login.data, 
                    password=hash_and_salted_password,
                    name=form.name.data,
                    last_name=form.last_name.data,
                    city=form.city.data,
                    postal_code=form.postal_code.data,
                    street=form.street.data,
                    street_number=form.street_number.data,
                    flat_number=form.flat_number.data,
                    pesel=form.pesel.data,
                    birth_date=form.birth_date.data,
                    email=form.email.data,
                    sex=form.sex.data,
                    phone=form.phone.data,
                )

                db.session.add(new_user)
                db.session.commit()

                selected_role = form.role.data

                new_user_role = UserRole(user_id=new_user.id, role_id=selected_role)

                db.session.add(new_user_role)
                db.session.commit()

                return redirect(url_for('user_profile', user_id=new_user.id))

        return render_template('add_user.html', form=form)
    except IntegrityError:
        flash('integrite o    ', 'error')

        return render_template('add_user.html', form=form)


# Wyszukiwanie użytkownika
@app.route('/users_and_search', methods=['GET', 'POST'])
@admin_only
def user_search():
    search_form = SearchForm()
    users = []
    query = request.args.get('query', '').lower()
    category = request.args.get('search_category', '')

    if category and query:
        if category.isdigit():
            category = int(category)

            if category == 1:  # Login
                users = User.query.filter(User.login.ilike(f'%{query}%')).all() 
            elif category == 2:  # E-mail
                users = User.query.filter(User.email.ilike(f'%{query}%')).all() 
            elif category == 3:  # Imię i nazwisko
                queries = query.split()
                if len(queries) == 2:
                    first_name, last_name = queries
                    users = User.query.filter(User.name.ilike(f'%{first_name}%'), User.last_name.ilike(f'%{last_name}%')).all()
                elif len(queries) == 1:
                    search_query = queries[0]
                    users = User.query.filter(or_(User.name.ilike(f'%{search_query}%'), User.last_name.ilike(f'%{search_query}%'))).all()
                else:
                    users = User.query.all()
            elif category == 4:  # Rola
                role = Role.query.filter(Role.name.ilike(f'%{query}%')).first()
                if role:
                    users = [user.user for user in role.users]
    else:
        users = User.query.all()

    return render_template("users_and_search.html", search_form=search_form, users=users)

#Funkcja wyciągania roli danego użytkownika
def get_user_roles(user_id):
    user_roles = UserRole.query.filter_by(user_id=user_id).all()
    roles = [role.role for role in user_roles]
    return roles


#Profile uzytkownikow z widoku admina
@app.route('/user/<int:user_id>')
@admin_only
def user_profile(user_id):
    user = User.query.get_or_404(user_id)
    user_roles = [user_role.role.name for user_role in user.roles]
    return render_template('user_profile.html', user=user, user_roles=user_roles)

#Zarządzanie rolami
@app.route('/manage-user-roles', methods=['GET', 'POST'])
@admin_only
def manage_user_roles():
    try:
        if request.method == 'POST':
            user_id = request.form.get('user')
            selected_role_id = request.form.get('role')

            user_id = int(user_id)

            user = User.query.get_or_404(user_id)
            user_roles = [role.id for role in user.roles]

            if selected_role_id == 'admin':
                selected_role_id = 1
            elif selected_role_id == 'pracownik':
                selected_role_id = 2
            else:
                selected_role_id = 3

            if selected_role_id not in user_roles:
                user_role = UserRole(user_id=user.id, role_id=selected_role_id)
                db.session.add(user_role)
                db.session.commit()
                flash('Role użytkowników zostały pomyślnie zaktualizowane.', 'success')
            else:
                flash('Użytkownik ma już tę rolę.', 'warning')
            
            return redirect(url_for('manage_user_roles'))

        users = User.query.all()
        print("Users:", users)

        all_roles = Role.query.all()

        return render_template('manage_user_roles.html', all_roles=all_roles, users=users)
    except Exception as e:
        print("Error:", e)
        flash('Wystąpił błąd. Spróbuj ponownie.', 'danger')
        return redirect(url_for('manage_user_roles'))


@app.route('/get-user-roles/<int:user_id>')
@admin_only
def get_user_roles(user_id):
    user = User.query.get_or_404(user_id)
    user_roles = [user_role.role.name for user_role in user.roles]
    return jsonify(user_roles)


@app.route('/get-available-roles/<int:user_id>')
@admin_only
def get_available_roles(user_id):
    user = User.query.get_or_404(user_id)
    all_roles = Role.query.all()
    user_roles = [role.role.id for role in user.roles]
    available_roles = [role.name for role in all_roles if role.id not in user_roles]
    return jsonify(available_roles)


#edycja profilu uzytkownika z widoku admina
@app.route('/edit-user/<int:user_id>', methods=['GET', 'POST'])
@admin_only
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    form = EditUserForm(obj=user)
    errors = []

    existing_email = db.session.execute(db.select(User).where(User.email == form.email.data)).scalar()
    if existing_email and existing_email.id != user.id:
        errors.append("Ten adres e-mail jest już zarejestrowany.")

    existing_login = db.session.execute(db.select(User).where(User.login == form.login.data)).scalar()
    if existing_login and existing_login.id != user.id:
        errors.append("Ten login jest już zajęty.")

    existing_pesel = db.session.execute(db.select(User).where(User.pesel == form.pesel.data)).scalar()
    if existing_pesel and existing_pesel.id != user.id:
        errors.append("Ten numer PESEL już istnieje w bazie danych.")

    if errors:
        for error in errors:
            flash(error, 'error')
        return render_template('edit_user.html', form=form)
    

    if form.validate_on_submit():
        form.populate_obj(user)

        user.password = generate_password_hash(
            form.password.data,
            method='pbkdf2:sha256',
            salt_length=8
        )

        db.session.commit()
        return redirect(url_for('user_profile', user_id=user.id))

    return render_template('edit_user.html', form=form, user=user)


#usuwanie profilu uzytkownika z bazy z widoku admina
@app.route('/user-delete/<int:user_id>', methods=['GET', 'DELETE'])
@admin_only
def user_delete(user_id):
    user = User.query.get_or_404(user_id)
    if user_id != 1: 
        try:
            db.session.delete(user)
            db.session.commit()
        except Exception as e:
            print(f"An error occurred: {str(e)}")
            db.session.rollback()

    return redirect(url_for("user_search"))


@app.route('/roles')
@admin_only
def roles():
    return render_template("roles.html")

# ======================================================================================================================================== #
                                                        # --- Sekcja logowania --- #
# ======================================================================================================================================== #


# Rejestracja nowego użytkownika
@app.route('/register', methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():

        result = db.session.execute(db.select(User).where(User.email == form.email.data))
        user = result.scalar()
        if user:
            flash("Taki e-mail istnieje, zaloguj się!")
            return redirect(url_for('login'))

        hash_and_salted_password = generate_password_hash(
            form.password.data,
            method='pbkdf2:sha256',
            salt_length=8
        )
        new_user = User(
            email=form.email.data,
            name=form.name.data,
            password=hash_and_salted_password,
        )
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        return redirect(url_for("mainpage"))
    return render_template("register.html", form=form, current_user=current_user)


# Logowanie użytkownika
@app.route('/login', methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        password = form.password.data
        result = db.session.execute(db.select(User).where(User.email == form.email.data))
        user = result.scalar()
        if not user:
            flash("E-mail nie istnieje, spróbuj ponownie.")
            return redirect(url_for('login'))
        elif not check_password_hash(user.password, password):
            session['login_attempts'] = session.get('login_attempts', 0) + 1
            flash('Hasło niepoprawne, spróbuj ponownie.')
            
            if session['login_attempts'] >= 3:
                session.pop('login_attempts', None)  # Resetowanie prob logowania
                flash('Twoje konto zostało tymczasowo zablokowane.', 'error')

                time.sleep(5)

                return redirect(url_for('login'))
            
            return redirect(url_for('login'))
        else:
            login_user(user)
            session['login_attempts'] = 0
            return redirect(url_for('mainpage'))

    return render_template("login.html", form=form, current_user=current_user)


def is_password_required():
    if current_user.is_authenticated:
        if current_user.pass_ch_req == 1:
            return True  
    else:
        return False


# Wylogowanie użytkownika
@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('login'))


def sendMail(recipient,password):
    msg = Message(subject='Odzyskiwanie hasła', sender='magazynek18@outlook.com', recipients=[recipient])
    msg.body = "Twoje jednorazowe hasło to  - " + password
    mail.send(msg)

    with open("mail.txt", "a") as file:
        file.write("Subject: " + msg.subject + "\n")
        file.write("From: " + msg.sender + "\n")
        file.write("To: " + ", ".join(msg.recipients) + "\n")
        file.write("Body: " + msg.body + "\n")

    return 


# Resetowanie hasła przez użytkownika
@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():

    form = ForgotPasswordForm()
    if form.validate_on_submit():

        login = form.login.data
        email = form.email.data
        user = User.query.filter_by(login=login).first()
        if user and user.email == email:

            password = generate_password()
            if not is_used(user,password):
                set_password(user,password)
                sendMail(email,password)
                user.pass_ch_req = 1
                db.session.commit()

            flash('Nowe hasło zostało wysłane na podany email', 'success')

            #zmien wartosc pass_ch_req na 1
            return redirect(url_for('login'))

        else:
            flash('Nieprawidłowy login lub adres e-mail.', 'error')
            return render_template('forgot-password.html', form=form)

    return render_template('forgot-password.html', form=form)



def is_used(user,password):
    passwords = []
    password_history = user.password_history

    if user.password_history:
        passwords = password_history.split(", ")
        for password_hash in passwords:
            if check_password_hash(password_hash, password):
                flash("Podane hasło było już użyte")
                return True
        
    return False


def set_password(user,password):
    passwords = []
    newPasswordHash = generate_password_hash(
        password,
        method='pbkdf2:sha256',
        salt_length=8
    )

    if user.password_history:
        passwords = user.password_history.split(", ")

    passwords.insert(0, newPasswordHash)

    if len(passwords) > 3:
        passwords = passwords[:3]

    user.password_history = ", ".join(passwords)
    user.password = newPasswordHash

    db.session.commit()


def generate_password():
    password=''
    use_lowercase = 3
    use_uppercase = 3
    use_numbers = 2
    use_special_chars = 2
    special_chars = '-_!*#$&'

    password = ''.join(secrets.choice(string.ascii_lowercase) for _ in range(use_lowercase))
    password += ''.join(secrets.choice(string.ascii_uppercase) for _ in range(use_uppercase))
    password += ''.join(secrets.choice(string.digits) for _ in range(use_numbers))
    password += ''.join(secrets.choice(special_chars) for _ in range(use_special_chars))

    password_list = list(password)
    random.shuffle(password_list)
    password = ''.join(password_list)


    return password


# Edycja hasła użytkownika przez administratora
@app.route('/adminpassword/<int:user_id>', methods=['GET', 'POST'])
@admin_only
def admin_passwordchange(user_id):
    user = User.query.get_or_404(user_id)
    form = EditProfileForm(obj=user)
    password = form.password.data

    if form.validate_on_submit():
        if not is_used(user,password):
            set_password(user,password)
            flash('Hasło zostało zmienione pomyślnie')

    return render_template('admin_passwordchange.html', form=form, user=user)



# ======================================================================================================================================== #
                                                        # --- Sekcja zarządzania magazynem --- #
# ======================================================================================================================================== #

# Zarejestrowanie nowego towaru
@app.route('/registration', methods=['GET', 'POST'])
def registration():
    form = RegistrationForm()

    registered_users = User.query.with_entities(User.name).distinct().all()
    form.registrant_name.choices = [(user, user) for user, in registered_users]

    categories = ItemType.query.with_entities(ItemType.name).distinct().all()
    form.item_type.choices = [(category, category) for category, in categories]

    units = Unit.query.with_entities(Unit.name).distinct().all()
    form.unit.choices = [(unit, unit) for unit, in units]

    vat_rates = VatRate.query.with_entities(VatRate.rate).distinct().all()
    form.vat_rate.choices = [(vat_rate, vat_rate) for vat_rate, in vat_rates]

    if form.validate_on_submit():
        print("Formularz jest prawidłowy")
        print("Dane formularza:", form.data)
        
        warehouse_item = Warehouse_Item(
            item_name=form.item_name.data,
            item_type=form.item_type.data,
            unit=form.unit.data,
            quantity=form.quantity.data,
            net_price=form.net_price.data,
            vat_rate=form.vat_rate.data,
            description=form.description.data,
            supplier=form.supplier.data,
            delivery_date=form.delivery_date.data,
            register_date=datetime.utcnow(),
            registrant_name=form.registrant_name.data
        )
        
        print("Nowy towar:", warehouse_item)
        
        db.session.add(warehouse_item)
        db.session.commit()
        
        print("Nowy towar został dodany do bazy danych")
        
        flash('Towar został zarejestrowany!', 'success')
        return redirect(url_for('magazine'))
    return render_template('registration.html', form=form)


# Wyszukiewanie zarejestrowanych produktów
@app.route('/search', methods=['GET', 'POST'])
def search():
    form = SearchForm()

    registered_users = Warehouse_Item.query.with_entities(Warehouse_Item.registrant_name).distinct().all()
    form.registrant_name.choices = [(user, user) for user, in registered_users]

    categories = ItemType.query.with_entities(ItemType.name).distinct().all()
    form.item_type.choices = [(category, category) for category, in categories]

    if form.validate_on_submit():
        search_option = form.search_option.data
        item_name = form.search_query.data
        registrant_name = form.registrant_name.data
        item_type = form.item_type.data

        if search_option == 'item':
            results = fetch_stock_history_by_item(item_name)
        elif search_option == 'registrant':
            results = fetch_stock_history_by_registrant(registrant_name)
        elif search_option == 'category':
            results = fetch_stock_history_by_category(item_type)
        else:
            results = []

        return render_template('search.html', form=form, results=results)
    
    return render_template('search.html', form=form)

#Przegląd historii uzupełnienia stanów magazynowych
@app.route('/stock-history', methods=['GET', 'POST'])
@admin_only
def stock_history():
    form = StockHistorySearchForm()

    default_start_date = datetime.now() - timedelta(days=30)
    form.date_start.data = default_start_date.date()

    registered_users = Warehouse_Item.query.with_entities(Warehouse_Item.registrant_name).distinct().all()
    form.registrant_name.choices = [(user, user) for user, in registered_users]

    categories = ItemType.query.with_entities(ItemType.name).distinct().all()
    form.item_type.choices = [(category, category) for category, in categories]

    if form.validate_on_submit():
        search_option = form.search_option.data
        item_name = form.item_id.data
        registrant_name = form.registrant_name.data
        item_type = form.item_type.data

        if search_option == 'item':
            stock_history_data = fetch_stock_history_by_item(item_name)
        elif search_option == 'date':
            date_start = form.date_start.data
            date_end = form.date_end.data
            stock_history_data = fetch_stock_history_by_date(date_start, date_end)
        elif search_option == 'registrant':
            stock_history_data = fetch_stock_history_by_registrant(registrant_name)
        elif search_option == 'category':
            stock_history_data = fetch_stock_history_by_category(item_type)
        else:
            stock_history_data = []

        return render_template('stock_history.html', form=form, stock_history_data=stock_history_data)

    return render_template('stock_history.html', form=form)

def fetch_stock_history_by_date(date_start, date_end):
    return Warehouse_Item.query.filter(Warehouse_Item.register_date.between(date_start, date_end)).all()

def fetch_stock_history_by_item(item_name):
    return Warehouse_Item.query.filter_by(item_name=item_name).all()

def fetch_stock_history_by_registrant(registrant_name):
    return Warehouse_Item.query.filter_by(registrant_name=registrant_name).all()

def fetch_stock_history_by_category(item_type):
    return Warehouse_Item.query.filter_by(item_type=item_type).all()

#Szczegóły
@app.route('/product_details/<int:id>')
@admin_only
def product_details(id):
    product = Warehouse_Item.query.get_or_404(id)
    return render_template('product_details.html', entry=product)

# Endpoint do obsługi zmiany stawki VAT
@app.route('/change_vat', methods=['GET', 'POST'])
@admin_only
def change_vat():
    form = ChangeVATForm()

    registered_items = Warehouse_Item.query.with_entities(Warehouse_Item.item_name).distinct().all()
    form.item_name.choices = [(item_name, item_name) for item_name, in registered_items]

    unique_vat_rates = db.session.query(VatRate.rate).distinct().all()
    form.new_vat_rate.choices = [(rate, rate) for rate, in unique_vat_rates]

    categories = ItemType.query.with_entities(ItemType.name).distinct().all()
    form.item_type.choices = [(category, category) for category, in categories]

    if form.validate_on_submit():
        item_name = form.item_name.data
        new_vat_rate = form.new_vat_rate.data
        effective_date = form.effective_date.data
        selected_item_type = form.item_type.data
        apply_to_all = form.apply_to_all.data

        if effective_date <= datetime.now().date():
            flash('Data wejścia w życie musi być datą przyszłą.', 'danger')
        else:
            if apply_to_all == 'yes':
                if not selected_item_type:
                    flash('Proszę wybrać rodzaj produktu.', 'danger')
                else:
                    warehouse_items = Warehouse_Item.query.filter_by(item_type=selected_item_type).all()
                    for item in warehouse_items:
                        item.planned_vat_rate = new_vat_rate
                        item.planned_vat_date = effective_date

                    db.session.commit()
                    flash('Zaplanowano zmianę stawki VAT dla wszystkich towarów danego rodzaju.', 'success')
            else:
                if item_name:
                    warehouse_item = Warehouse_Item.query.filter_by(item_name=item_name).first()
                    if warehouse_item:
                        if warehouse_item.item_type == selected_item_type:
                            warehouse_item.planned_vat_rate = new_vat_rate
                            warehouse_item.planned_vat_date = effective_date
                            
                            db.session.commit()
                            flash('Zaplanowano zmianę stawki VAT dla wybranego towaru.', 'success')
                        else:
                            flash('Wybrany rodzaj towaru nie pasuje do wybranego towaru.', 'danger')
                    else:
                        flash('Nie znaleziono towaru o podanej nazwie.', 'danger')
                else:
                    flash('Proszę wybrać produkt.', 'danger')

    return render_template('change_vat.html', form=form)
    

@app.route('/get_item_types/<item_name>')
def get_item_types(item_name):
    warehouse_item = Warehouse_Item.query.filter_by(item_name=item_name).first()
    if warehouse_item:
        return jsonify([warehouse_item.item_type])
    else:
        return jsonify([])
    

#POLECENIE DO WYWOŁANIA AKTUALIZACJI STAWKI VAT  http://127.0.0.1:5001/update_vat_rates
@app.route('/update_vat_rates', methods=['GET'])
def update_vat_rates():
    print("Rozpoczęto aktualizację stawek VAT...")

    planned_vat_changes_today = Warehouse_Item.query.filter(Warehouse_Item.planned_vat_rate != None)\
                                                    .filter(Warehouse_Item.planned_vat_date == datetime.now().date()).all()

    for item in planned_vat_changes_today:
        item.vat_rate = item.planned_vat_rate

    db.session.commit()

    print("Zakończono aktualizację stawek VAT.")

    return 'Stawki VAT zostały zaktualizowane na podstawie zaplanowanych zmian.'


if __name__ == "__main__":

    app.run(debug=True, port=5001)