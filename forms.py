from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, PasswordField, IntegerField, SubmitField, SelectField
from wtforms.validators import DataRequired, NumberRange,Length,Email,ValidationError,InputRequired,Regexp ,EqualTo
from wtforms import DateField
from wtforms.validators import Optional
from wtforms import StringField, SubmitField, SelectField, IntegerField, DecimalField, TextAreaField, DateField, RadioField
from wtforms.validators import DataRequired, Length, NumberRange, ValidationError, Email, InputRequired
from wtforms.fields import DecimalRangeField
from datetime import datetime, timedelta
import re



# ======================================================================================================================================== #
                                                        # --- Sekcja funkcjonalności --- #
# ======================================================================================================================================== #

def validatePesel(form, field):
    pesel = field.data
    if  field.data:
        if len(pesel) != 11:
            raise ValidationError('PESEL musi zawierać 11 cyfr')
        

        waga = [1, 3, 7, 9, 1, 3, 7, 9, 1, 3]
        suma = 0
        for i in range(10):
            suma += int(pesel[i]) * waga[i]
        kontrolna = 10 - (suma % 10)
        if kontrolna == 10:
            kontrolna = 0
            


        miesiac = int(pesel[2:4])
        dzien = int(pesel[4:6])

        if miesiac < 1 or miesiac > 32  or dzien < 1 or dzien > 31  or pesel[10] != str(kontrolna):
            raise ValidationError('Nieprawidłowy PESEL')


def validatePhone(form,field):
    phone = field.data
    if field.data:
        if len(str(phone))!=9:
            raise ValidationError('Numer telefonu musi miec 9 cyfr')


def validateNotEmpty(form, field):
    if not field.data:
        raise ValidationError('To pole jest wymagane.')


def validateDate(form, field):
    if not field.data:
        raise ValidationError('Pole nie może być puste')
    elif field.data and not Email(message='Niepoprawny adres email')(None, field):
        raise ValidationError('Niepoprawny adres email')


def ValidatePassword(form, field):

    if len(field.data) < 8 or len(field.data) > 15:
        raise ValidationError("Hasło musi mieć od 8 do 15 znaków")

    if not re.match(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[-_!*$&#]).{8,}$', field.data):
        raise ValidationError("Hasło musi zawierać małą i wielką litere, cyfre oraz znak specjalny")



# ======================================================================================================================================== #
                                                        # --- Sekcja formularzy --- #
# ======================================================================================================================================== #


class RegisterForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired()])
    password = PasswordField("Hasło", validators=[DataRequired()])
    name = StringField("Imię", validators=[DataRequired()])
    submit = SubmitField("Zarejestruj")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[validateNotEmpty,Email(message="Adres email jest nie poprawny")])
    password = PasswordField("Hasło", validators=[validateNotEmpty])
    submit = SubmitField("Zaloguj")


class ForgotPasswordForm(FlaskForm):
    login = StringField("Login",validators=[validateNotEmpty])
    email = StringField("Email",validators=[validateNotEmpty,Email("Adres email jest nie poprawny")])
    submit = SubmitField("Zatwierdź")


class EditProfileForm(FlaskForm):
    name = StringField('Imię')
    email = StringField('Email')
    password = PasswordField('Hasło',validators=[ValidatePassword])
    submit = SubmitField('Zapisz zmiany')


class AddUserForm(FlaskForm):
    login = StringField("login*",validators=[validateNotEmpty])
    password = PasswordField("hasło*",validators=[validateNotEmpty])
    name= StringField("imie*",validators=[validateNotEmpty])
    last_name= StringField("nazwisko*",validators=[validateNotEmpty])
    city = StringField("miasto*",validators=[validateNotEmpty])
    postal_code = StringField("kod pocztowy*", validators=[InputRequired(message="To pole jest wymagane."),Regexp(r'^\d{2}-\d{3}$', message="Nieprawidłowy format kodu pocztowego")])
    street = StringField("ulica*",validators=[validateNotEmpty])
    street_number = StringField("numer domu*",validators=[validateNotEmpty])
    flat_number = StringField("numer mieszkania",validators=[Optional()])
    pesel = StringField("pesel*", validators=[InputRequired(message="To pole jest wymagane."), validatePesel])
    birth_date = DateField("data urodzenia*",validators=[InputRequired(message="To pole jest wymagane."),validateNotEmpty])
    # email = StringField("email*",validators=[Email(message='Niepoprawny adres email'),InputRequired(message="To pole jest wymagane.")])
    email = StringField("email*", validators=[InputRequired(message="To pole jest wymagane.")])
    phone = IntegerField("telefon*", validators=[InputRequired(message="To pole jest wymagane."),validateNotEmpty,validatePhone])
    sex = SelectField("płeć*", choices=[(0, 'Mężczyzna'), (1, 'Kobieta')], validators=[DataRequired()])
    role = SelectField("role*", choices=[(1, 'Admin'), (2, 'Pracownik'), (3, 'Sprzedawca')], validators=[DataRequired()])
    submit = SubmitField("Zatwierdź zmiany")


class EditUserForm(FlaskForm):

    def validatePesel(form, field):
        pesel = field.data
        if  field.data:
            if len(pesel) != 11:
                raise ValidationError('PESEL musi zawierać 11 cyfr')
            

            waga = [1, 3, 7, 9, 1, 3, 7, 9, 1, 3]
            suma = 0
            for i in range(10):
                suma += int(pesel[i]) * waga[i]
            kontrolna = 10 - (suma % 10)
            if kontrolna == 10:
                kontrolna = 0
                


            miesiac = int(pesel[2:4])
            dzien = int(pesel[4:6])

            if miesiac < 1 or miesiac > 32  or dzien < 1 or dzien > 31  or pesel[10] != str(kontrolna):
                raise ValidationError('Nieprawidłowy PESEL')


    
    def validatePhone(form,field):
        phone = field.data
        if field.data:
            if len(str(phone))!=9:
                raise ValidationError('Numer telefonu musi miec 9 cyfr')

    def validateNotEmpty(form, field):
        if not field.data:
            raise ValidationError('To pole jest wymagane.')

    def validateDate(form, field):
        if not field.data:
            raise ValidationError('Pole nie może być puste')
        elif field.data and not Email(message='Niepoprawny adres email')(None, field):
            raise ValidationError('aaaaaaaa')
        





    login = StringField("login*",validators=[validateNotEmpty])
    password = PasswordField("hasło*",validators=[validateNotEmpty])
    name= StringField("imie*",validators=[validateNotEmpty])
    last_name= StringField("nazwisko*",validators=[validateNotEmpty])
    city = StringField("miasto*",validators=[validateNotEmpty])
    postal_code = StringField("kod pocztowy*", validators=[InputRequired(message="To pole jest wymagane."),Regexp(r'^\d{2}-\d{3}$', message="Nieprawidłowy format kodu pocztowego")])
    street = StringField("ulica*",validators=[validateNotEmpty])
    street_number = StringField("numer ulicy*",validators=[validateNotEmpty])
    flat_number = StringField("numer mieszkania",validators=[Optional()])
    pesel = StringField("pesel*", validators=[InputRequired(message="To pole jest wymagane."), validatePesel])
    birth_date = DateField("data urodzenia*",validators=[InputRequired(message="To pole jest wymagane."),validateNotEmpty])
    # email = StringField("email*",validators=[Email(message='Niepoprawny adres email'),InputRequired(message="To pole jest wymagane.")])
    email = StringField("email*", validators=[InputRequired(message="To pole jest wymagane.")])
    phone = IntegerField("telefon*", validators=[InputRequired(message="To pole jest wymagane."),validateNotEmpty,validatePhone])
    sex = SelectField("płeć*", choices=[(0, 'Mężczyzna'), (1, 'Kobieta')], validators=[DataRequired()])

    submit = SubmitField("Zatwierdź zmiany")


class SearchForm(FlaskForm):
    query = StringField('Query', validators=[DataRequired()])
    submit = SubmitField('Search')
    search_category = SelectField('Search Category', choices=[(1, 'Login'),(2, 'E-mail'),(3, 'Imię i nazwisko'), (4, 'Rola')], validators=[DataRequired()])


class ChangePasswordForm(FlaskForm):
    new_password = PasswordField('Nowe hasło', validators=[validateNotEmpty,ValidatePassword, EqualTo('new_password', message='Hasła muszą być takie same')])
    confirm_password = PasswordField('Potwierdź nowe hasło', validators=[validateNotEmpty, EqualTo('new_password', message='Hasła muszą być takie same')])
    submit = SubmitField('Zmień hasło')

# ======================================================================================================================================== #
                                                        # --- Sekcja zarzadzania magazynem --- #
# ======================================================================================================================================== #

#formularz rejestracji produktu
class RegistrationForm(FlaskForm):
    item_name = StringField('Nazwa towaru', validators=[DataRequired()])
    item_type = SelectField('Rodzaj towaru', choices=[])
    unit = SelectField('Jednostka miary', choices=[])
    quantity = IntegerField('Ilość', validators=[DataRequired(), NumberRange(min=1)])
    net_price = DecimalField('Cena netto za jedną jednostkę', validators=[DataRequired(), NumberRange(min=0)])
    vat_rate = SelectField('Stawka Vat', choices=[])
    description = TextAreaField('Opis towaru', validators=[Length(max=200)])
    supplier = StringField('Dostawca', validators=[DataRequired()])
    delivery_date = DateField('Data dostawy', validators=[DataRequired()])
    register_date = DateField('Data rejestracji w magazynie', default=datetime.utcnow, validators=[DataRequired()], render_kw={'readonly': True})
    registrant_name = SelectField('Imię i nazwisko osoby rejestrującej towar', choices=[])
    submit = SubmitField('Zarejestruj')

class SearchForm(FlaskForm):
    search_option = SelectField('Opcja wyszukiwania', choices=[('item', 'Nazwa produktu'), ('registrant', 'Rejestrowane przez'), ('category', 'Rodzaj towaru')])
    search_query = StringField('Wyszukaj')
    registrant_name = SelectField('Rejestrowane przez', choices=[], coerce=str)
    item_type = SelectField('Rodzaj towaru', choices=[])
    submit = SubmitField('Szukaj')

    def validate_search_query(form, field):
        if form.search_option.data == 'item' and not field.data:
            raise ValidationError('To pole jest wymagane.')

# Definicja formularza wyszukiwania historii magazynowej
class StockHistorySearchForm(FlaskForm):
    search_option = SelectField('Opcja wyszukiwania', choices=[('item', 'Nazwa produktu'), ('date', 'Data'), ('registrant', 'Rejestrowane przez'), ('category', 'Rodzaj towaru')])
    item_id = StringField('Nazwa produktu')
    date_start = DateField('Data początkowa', format='%Y-%m-%d')
    date_end = DateField('Data końcowa', default=datetime.now(), validators=[DataRequired()], format='%Y-%m-%d')
    registrant_name = SelectField('Rejestrowane przez', choices=[], coerce=str)
    item_type = SelectField('Rodzaj towaru', choices=[])
    submit = SubmitField('Szukaj')

    def validate_item_id(form, field):
        if form.search_option.data == 'item' and not field.data:
            raise ValidationError('To pole jest wymagane.')

# Formularz zmiany stawki VAT
class ChangeVATForm(FlaskForm):
    item_name = SelectField('Nazwa towaru', choices=[])
    item_type = SelectField('Rodzaj towaru', render_kw={'readonly': True})
    new_vat_rate = SelectField('Nowa stawka Vat', choices=[])
    effective_date = DateField('Data obowiązywania nowej stawki VAT', validators=[DataRequired()])
    apply_to_all = RadioField('Zastosuj zmianę dla wszystkich towarów z wybranego rodzaju', choices=[('yes', 'Tak'), ('no', 'Nie')], default='no')
    submit = SubmitField('Zmień stawkę VAT')
