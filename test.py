def set_password(user,password):

    passwords = []
    newPasswordHash = generate_password_hash(
    password,
    method='pbkdf2:sha256',
    salt_length=8
    )
    if user.password_history:

        passwords.insert(0, newPasswordHash)
        if len(passwords) > 3:
            passwords.pop()

        user.password_history = ", ".join(passwords)
        user.password = newPasswordHash

        db.session.commit()
        flash('Hasło użytkownika zostało zmienione.')
        
    #wprowadzenie pierwszego hasla do historii
    if not user.password_history:

        newPasswordHash = generate_password_hash(
        password,
        method='pbkdf2:sha256',
        salt_length=8
        )

        user.password_history = ", ".join(passwords)
        user.password = newPasswordHash

        db.session.commit()
    return