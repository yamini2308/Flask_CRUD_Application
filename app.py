from flask import Flask,render_template,request,redirect,session
import sqlite3
from werkzeug.security import generate_password_hash,check_password_hash
app=Flask(__name__)
app.secret_key="secret123"
def get_db():
    conn=sqlite3.connect("database.db")
    conn.row_factory=sqlite3.Row
    return conn
@app.route("/init")
def init():
    conn=get_db()  
    conn.execute("""
CREATE TABLE IF NOT EXISTS users(
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 username TEXT,
                 email TEXT,
                 password TEXT)
""")
    conn.commit()
    return "Database Created!"   
@app.route('/')
def home():
    return redirect('/login')
@app.route("/register",methods=['GET','POST'])
def register():
    if request.method=='POST':
        username=request.form['username']
        email=request.form['email']
        password=request.form['password']
        hashed_password=generate_password_hash(password)
        conn=get_db()
        conn.execute(" INSERT INTO users (username,email,password) VALUES (?,?,?)",
                     (username,email,hashed_password))
        conn.commit()
        return redirect('/login')
    return render_template('register.html')
@app.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        username=request.form['username']
        password=request.form['password']
        conn=get_db()
        user=conn.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        ).fetchone()
        if user and check_password_hash(user['password'],password):
            session['user']=username
            return redirect('/dashboard')
        else:
            return redirect('/register')
    return render_template('login.html')
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect('/login')
    conn=get_db()
    users=conn.execute("SELECT * FROM users").fetchall()
    return render_template('dashboard.html',users=users)
@app.route('/add_user',methods=['POST'])
def add_user():
    username=request.form['username']
    email=request.form['email']
    password=request.form['password']
    conn=get_db()
    conn.execute(
        "INSERT INTO users (username,email,password) VALUES (?,?,?)",
        (username,email,password)
    )
    conn.commit()
    return redirect('/dashboard')
@app.route('/edit_user/<int:id>',methods=['GET','POST'])
def edit_user(id):
    conn=get_db()
    if request.method=='POST':
        username=request.form['username']
        email=request.form['email']
        password=request.form['password']
        hashed_password=generate_password_hash(password)
        conn.execute(
            "UPDATE users SET username=?,email=?,password=? WHERE id=?",
            (username,email,hashed_password, id)
        )
        conn.commit()
        return redirect('/dashboard')
    user=conn.execute(
        "SELECT * FROM users WHERE id=?",(id,)
    ).fetchone()
    return render_template('edit_user.html',user=user)
@app.route('/delete_user/<int:id>')
def delete_user(id):
    conn=get_db()
    conn.execute(
        "DELETE FROM users WHERE id=?",(id,))
    conn.commit()
    return redirect('/dashboard')
@app.route('/logout')
def logout():
    session.pop('user',None)
    return redirect('/login')
if __name__=="__main__":
    app.run(debug=True)
    
    


    