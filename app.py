from flask import Flask, render_template, request, redirect, url_for, flash
import csv
import os

app = Flask(__name__)
app.secret_key = 'hospital_secret_key'

CSV_FILE = 'patients.csv'

# Initialize patients.csv if not exists
if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['ID', 'Name', 'Age', 'Gender', 'Disease'])

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == 'admin' and password == 'admin123':
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials. Please try again.', 'error')
            return render_template('login.html')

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
            request.form['disease'],
            request.form['admission_date'],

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

@app.route('/add_doctor', methods=['GET', 'POST'])
def add_doctor():
    if request.method == 'POST':
        doc_id = request.form['id']
        name = request.form['name']
        spec = request.form['specialization']
        phone = request.form['phone']
        exp = request.form['experience']

        file_exists = os.path.isfile('doctors.csv')
        with open('doctors.csv', 'a', newline='') as file:
            writer = csv.writer(file)
            if not file_exists:
                writer.writerow(['ID', 'Name', 'Specialization', 'Phone', 'Experience'])
            writer.writerow([doc_id, name, spec, phone, exp])

        flash('Doctor added successfully!')
        return redirect(url_for('add_doctor'))
    return render_template('add_doctor.html')

@app.route('/view_doctors')
def view_doctors():
    doctors = []
    if os.path.exists('doctors.csv'):
        with open('doctors.csv', 'r') as file:
            reader = csv.reader(file)
            next(reader)
            doctors = list(reader)
    return render_template('view_doctors.html', doctors=doctors)

@app.route('/book_appointment', methods=['GET', 'POST'])
def book_appointment():
    patients = []
    if os.path.exists('patients.csv'):
        with open('patients.csv', 'r') as pfile:
            reader = csv.reader(pfile)
            next(reader)
            patients = list(reader)

    doctors = []
    if os.path.exists('doctors.csv'):
        with open('doctors.csv', 'r') as dfile:
            reader = csv.reader(dfile)
            next(reader)
            doctors = list(reader)

    if request.method == 'POST':
        patient = request.form['patient']
        doctor = request.form['doctor']
        date = request.form['date']
        time = request.form['time']

        file_exists = os.path.exists('appointments.csv')
        with open('appointments.csv', 'a', newline='') as afile:
            writer = csv.writer(afile)
            if not file_exists:
                writer.writerow(['Patient', 'Doctor', 'Date', 'Time'])
            writer.writerow([patient, doctor, date, time])

        flash('Appointment booked successfully!')
        return redirect(url_for('book_appointment'))

    return render_template('book_appointment.html', patients=patients, doctors=doctors)

@app.route('/view_appointments')
def view_appointments():
    appointments = []
    if os.path.exists('appointments.csv'):
        with open('appointments.csv', 'r') as file:
            reader = csv.reader(file)
            next(reader)
            appointments = list(reader)
    return render_template('view_appointments.html', appointments=appointments)
BILLS_CSV = 'bills.csv'

@app.route('/generate_bill', methods=['GET', 'POST'])
def generate_bill():
    if request.method == 'POST':
        patient_name = request.form['patient']
        discharge_date = request.form['discharge_date']
        medical_charge = float(request.form['medical_charge'])

        # Fetch from patients.csv
        admission_date = disease = None
        with open('patients.csv', 'r') as pfile:
            reader = csv.DictReader(pfile)
            for row in reader:
                if row['Name'] == patient_name:
                    admission_date = row.get('Admission Date', 'N/A')
                    disease = row.get('Disease', 'N/A')
                    break

        # Fetch doctor from appointments.csv
        doctor_name = None
        with open('appointments.csv', 'r') as afile:
            reader = csv.DictReader(afile)
            for row in reader:
                if row['Patient'] == patient_name:
                    doctor_name = row.get('Doctor', 'N/A')
                    break

        # Fetch doctor charge from doctors.csv
        doctor_charge = 0
        with open('doctors.csv', 'r') as dfile:
            reader = csv.DictReader(dfile)
            for row in reader:
                if row['Name'] == doctor_name:
                    doctor_charge = float(row.get('Charge', 500))  # Use 'Charge' column if available
                    break

        total_amount = doctor_charge + medical_charge

        # Save bill to bills.csv
        file_exists = os.path.exists('bills.csv')
        with open('bills.csv', 'a', newline='') as file:
            writer = csv.writer(file)
            if not file_exists or os.stat('bills.csv').st_size == 0:
                writer.writerow(['Patient', 'Admission Date', 'Doctor', 'Diagnosis', 'Discharge Date', 'Doctor Charge', 'Medical Charge', 'Total Amount'])
            writer.writerow([patient_name, admission_date, doctor_name, disease, discharge_date, doctor_charge, medical_charge, total_amount])

        return render_template('generate_bill.html',
                               patient=patient_name,
                               admission_date=admission_date,
                               doctor=doctor_name,
                               disease=disease,
                               discharge_date=discharge_date,
                               doctor_charge=doctor_charge,
                               medical_charge=medical_charge,
                               total_amount=total_amount)

    # GET request ke liye patient list bhejna
    patients = []
    with open('patients.csv', 'r') as pfile:
        reader = csv.DictReader(pfile)
        patients = [row['Name'] for row in reader]

    return render_template('generate_bill.html', patients=patients)


@app.route('/view_bills')
def view_bills():
    bills = []
    if os.path.exists('bills.csv'):
        with open('bills.csv', 'r') as file:
            reader = csv.reader(file)
            next(reader)
            bills = list(reader)
    return render_template('view_bills.html', bills=bills)

if __name__ == '__main__':
    app.run(debug=True)
