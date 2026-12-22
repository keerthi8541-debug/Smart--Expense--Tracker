from flask import Flask, render_template

app = Flask(__name__)

@app.route('/')
@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')


@app.route('/add_expense')
def add_expense():
    return render_template('add_expense.html')


@app.route('/view_expense')
def view_expense():
    return render_template('view_expense.html')


@app.route('/settings')
def settings():
    return render_template('setting.html')


@app.route('/budget')
def budget():
    return render_template('budget.html')


@app.route('/report')
def report():
    return render_template('report.html')


if __name__ == '__main__':
    app.run(debug=True)