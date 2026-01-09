from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import json
import os
from functools import wraps

app = Flask(__name__)

USERS_FILE = 'users.json'
CONTACTS_FILE = 'contacts.json'


def init_files():
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'w') as f:
            json.dump({}, f)

    if not os.path.exists(CONTACTS_FILE):
        with open(CONTACTS_FILE, 'w') as f:
            json.dump({}, f)


def load_users():
    with open(USERS_FILE, 'r') as f:
        return json.load(f)


def load_contacts():
    with open(CONTACTS_FILE, 'r') as f:
        return json.load(f)


def save_users(users):
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=4)


def save_contacts(contacts):
    with open(CONTACTS_FILE, 'w') as f:
        json.dump(contacts, f, indent=4)


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Пожалуйста, войдите в систему')
            return redirect(url_for('login'))
        return f(*args, **kwargs)

    return decorated_function


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        users = load_users()

        if username in users:
            flash('Имя пользователя уже занято')
            return redirect(url_for('register'))

        for user_data in users.values():
            if user_data['email'] == email:
                flash('Email уже зарегистрирован')
                return redirect(url_for('register'))

        users[username] = {
            'email': email,
            'password_hash': generate_password_hash(password)
        }

        save_users(users)



        contacts = load_contacts()
        contacts[username] = []
        save_contacts(contacts)

        flash('Регистрация успешна! Теперь вы можете войти.')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        users = load_users()

        if username in users and check_password_hash(users[username]['password_hash'], password):
            session['user_id'] = username
            session['user_email'] = users[username]['email']
            flash('Вход выполнен успешно!')
            return redirect(url_for('contacts'))
        else:
            flash('Неверное имя пользователя или пароль')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Вы вышли из системы')
    return redirect(url_for('index'))


@app.route('/contacts')
@login_required
def contacts():
    contacts_data = load_contacts()
    user_contacts = contacts_data.get(session['user_id'], [])
    return render_template('contacts.html', contacts=user_contacts)


@app.route('/add_contact', methods=['GET', 'POST'])
@login_required
def add_contact():
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']
        email = request.form.get('email', '')

        contacts_data = load_contacts()
        username = session['user_id']

        new_contact = {
            'id': len(contacts_data.get(username, [])) + 1,
            'name': name,
            'phone': phone,
            'email': email
        }

        if username not in contacts_data:
            contacts_data[username] = []

        contacts_data[username].append(new_contact)
        save_contacts(contacts_data)

        flash('Контакт добавлен успешно!')
        return redirect(url_for('contacts'))

    return render_template('add_contact.html')


@app.route('/delete_contact/<int:contact_id>')
@login_required
def delete_contact(contact_id):
    contacts_data = load_contacts()
    username = session['user_id']

    if username in contacts_data:

        contacts_data[username] = [
            contact for contact in contacts_data[username]
            if contact['id'] != contact_id
        ]
        save_contacts(contacts_data)
        flash('Контакт удален')

    return redirect(url_for('contacts'))
#коммит на второй ветке



