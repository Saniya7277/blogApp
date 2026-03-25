from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
import requests

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///posts.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# MODEL
class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    userId = db.Column(db.Integer)
    title = db.Column(db.String(200))
    category = db.Column(db.String(100))
    body = db.Column(db.Text)

with app.app_context():
    db.create_all()

# HOME
import random

@app.route('/')
def home():
    category = request.args.get('category')

    categories = ["Tech", "Travel", "Food", "Education", "Lifestyle"]

    # DB posts
    if category:
        db_posts = Post.query.filter_by(category=category).all()
    else:
        db_posts = Post.query.all()

    # API posts
    api_posts = requests.get("https://jsonplaceholder.typicode.com/posts").json()

    # 👉 Assign random category
    for post in api_posts:
        post["category"] = random.choice(categories)

    # 👉 Apply filter to API posts also
    if category:
        api_posts = [p for p in api_posts if p["category"] == category]

    return render_template("index.html", db_posts=db_posts, api_posts=api_posts)

# VIEW POST (handles both)
@app.route('/post/<int:id>')
def post(id):

    # Try DB first
    db_post = Post.query.get(id)

    if db_post:
        return render_template("post.html", post=db_post, source="db")

    # Else API
    api_post = requests.get(f"https://jsonplaceholder.typicode.com/posts/{id}").json()
    comments = requests.get(f"https://jsonplaceholder.typicode.com/posts/{id}/comments").json()

    return render_template("post.html", post=api_post, comments=comments, source="api")


# CREATE
@app.route('/create', methods=['GET', 'POST'])
def create():
    if request.method == 'POST':
        post = Post(
            userId=request.form['userId'],
            title=request.form['title'],
            category=request.form['category'],
            body=request.form['body']
        )
        db.session.add(post)
        db.session.commit()
        return redirect('/')

    return render_template("create.html")


# EDIT
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    post = Post.query.get_or_404(id)

    if request.method == 'POST':
        post.userId = request.form['userId']
        post.title = request.form['title']
        post.category = request.form['category']
        post.body = request.form['body']
        db.session.commit()
        return redirect('/')

    return render_template("edit.html", post=post)


# DELETE
@app.route('/delete/<int:id>')
def delete(id):
    post = Post.query.get_or_404(id)
    db.session.delete(post)
    db.session.commit()
    return redirect('/')


if __name__ == '__main__':
    app.run(debug=True)