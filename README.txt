from flask import Flask, render_template, request, redirect, url_for, flash
import csv
import os

app = Flask(_name_)
app.secret_key = 'hospital_secret_key'

CSV_FILE = 'patients.csv'

# Initialize CSV if not exists
if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['ID', 'Name', 'Age', 'Gender', 'Disease'])

@app.route('/')
def login():
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/add_patient', methods=['GET', 'POST'])
def add_patient():
    if request.method == 'POST':
        patient = [
            request.form['id'],
            request.form['name'],
            request.form['age'],
            request.form['gender'],
            request.form['disease']
        ]
        with open(CSV_FILE, mode='a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(patient)
        flash('Patient Added Successfully!', 'success')
        return redirect(url_for('add_patient'))
    return render_template('add_patient.html')

@app.route('/view_patients')
def view_patients():
    patients = []
    with open(CSV_FILE, mode='r') as file:
        reader = csv.reader(file)
        next(reader)
        patients = list(reader)
    return render_template('view_patients.html', patients=patients)

if _name_ == '_main_':
    app.run(debug=True)
