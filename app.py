from flask import Flask
app = Flask(__name__)

@app.route('/')
def MyMessage():
    return "This is my website"

@app.route('/about')
def AboutMe():
    return "I'm starting from scratch"

if __name__ == '__main__':
    app.run(debug=True)