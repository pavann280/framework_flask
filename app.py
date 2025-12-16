from flask import Flask, render_template,request,redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
# from app import app, db

app = Flask(__name__)
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI']="sqlite:///" + os.path.join(basedir,"todo.db")
app.config['SQLALCHEMY_TRACK_MODIFICATION']=False

db = SQLAlchemy()
db.init_app(app)

class Todo(db.Model):
    sno = db.Column(db.Integer,primary_key=True)
    title = db.Column(db.String(200),nullable=False)
    desc = db.Column(db.String(500),nullable=False)
    date_created = db.Column(db.DateTime,default=datetime.utcnow)

    def __repr__(self):
        return f"{self.sno}-{self.title}"
    
with app.app_context():
    db.create_all()
    print("database created")


@app.route("/",methods=["GET","POST"])
def index():
    if request.method == "POST":
        title = request.form["title"]
        desc = request.form["desc"]

        todo = Todo(title=title,desc=desc)
        db.session.add(todo)
        db.session.commit()

    allTodo = Todo.query.all()
    return render_template('index.html',allTodo=allTodo)
    # return "<p>Hello, World!</p>"

@app.route("/Delete/<int:sno>")
def delete(sno):
    todo=Todo.query.filter_by(sno=sno).first()
    db.session.delete(todo)
    db.session.commit()
    return redirect("/")

@app.route("/Update/<int:sno>",methods=["GET","POST"])
def Update(sno):
    todo=Todo.query.filter_by(sno=sno).first()
    
    if request.method=="POST":
        title=request.form["title"]
        desc=request.form["desc"]
        todo.title = title
        todo.desc = desc
        db.session.add(todo)
        db.session.commit()
        return redirect("/")
    
    return render_template("update.html",todo=todo)

@app.route("/product")
def product():
    return "<p>this is a products page!</p>"

if __name__=="__main__":
    app.run(debug=True)

