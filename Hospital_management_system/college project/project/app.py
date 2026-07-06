from flask import Flask,jsonify , render_template, request, redirect, url_for
import sqlite3


app = Flask(__name__)



# ---------------- DATABASE ----------------

def get_db():
    conn = sqlite3.connect("hospital.db")
    conn.row_factory = sqlite3.Row
    return conn


# ---------------- CREATE TABLES ----------------

def create_tables():
    conn = get_db()

    # Appointments
    conn.execute("""
CREATE TABLE IF NOT EXISTS appointments(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient TEXT,
    age TEXT,
    gender TEXT,
    doctor TEXT,
    date TEXT,
    time TEXT,
    status TEXT DEFAULT 'Pending'
)
""")
    
    # ✅ PATIENTS TABLE (UPDATED)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS patients(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        age TEXT,
        doctor TEXT,
        gender TEXT,
        type TEXT,
        status TEXT DEFAULT 'Admitted',
        ward TEXT,
        bed_number INTEGER
    )
    """)

    # Lab Tests
    conn.execute("""
    CREATE TABLE IF NOT EXISTS lab_tests(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient TEXT,
        test TEXT,
        date TEXT
    )
    """)

    # Ambulance
    conn.execute("""
    CREATE TABLE IF NOT EXISTS ambulances(
        number TEXT PRIMARY KEY,
        driver TEXT,
        phone TEXT,
        status TEXT
    )
    """)
    
    # ---------------- MEDICINES ----------------
    conn.execute("""
    CREATE TABLE IF NOT EXISTS medicines(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    doctor TEXT,
    category TEXT,
    name TEXT,
    price INTEGER,
    stock INTEGER,
    expiry TEXT
)
""")

    conn.execute("""
    CREATE TABLE IF NOT EXISTS consultation_payments(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient TEXT,
    doctor TEXT,
    fee INTEGER,
    method TEXT,
    date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    

# Prescription table (PERMANENT STORAGE)
    conn.execute("""
CREATE TABLE IF NOT EXISTS prescriptions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    appointment_id INTEGER,
    patient_name TEXT,
    doctor TEXT,
    age TEXT,
    gender TEXT,
    diagnosis TEXT,
    medicines TEXT,
    date TEXT
)
""")


# ---------------- LAB PAYMENTS ----------------
    conn.execute("""
CREATE TABLE IF NOT EXISTS lab_payments(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient TEXT,
    test TEXT,
    amount INTEGER,
    method TEXT,
    date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
    
    conn.execute("""
    CREATE TABLE IF NOT EXISTS medical_records(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER,
    patient_name TEXT,
    doctor TEXT,
    diagnosis TEXT,
    medicines TEXT,
    ward TEXT,
    date TEXT
    )
                 """)

    conn.execute("""
CREATE TABLE IF NOT EXISTS ward_payments(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient TEXT,
    ward TEXT,
    days INTEGER,
    amount INTEGER,
    method TEXT,
    date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
    
    conn.execute("""
CREATE TABLE IF NOT EXISTS discharge_records(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER,
    patient_name TEXT,
    doctor TEXT,
    ward TEXT,
    bed_number INTEGER,
    date TEXT,
    summary TEXT
)
""")
    
    conn.execute("""
CREATE TABLE IF NOT EXISTS ambulance_payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT,
    patient TEXT,
    amount INTEGER,
    method TEXT
)
""")
    
    conn.commit()
    conn.close()
# ---------------- FIX DATABASE (ADD MISSING COLUMNS) ----------------
def fix_database():
    conn = get_db()

    # ---------------- APPOINTMENTS ----------------
    try:
        conn.execute("ALTER TABLE appointments ADD COLUMN age TEXT")
    except:
        pass

    try:
        conn.execute("ALTER TABLE appointments ADD COLUMN gender TEXT")
    except:
        pass

    try:
        conn.execute(
            "ALTER TABLE appointments ADD COLUMN status TEXT DEFAULT 'Pending'"
        )
    except:
        pass

    # ---------------- PATIENTS ----------------
    try:
        conn.execute("ALTER TABLE patients ADD COLUMN gender TEXT")
    except:
        pass

    try:
        conn.execute("ALTER TABLE patients ADD COLUMN type TEXT")
    except:
        pass

    try:
        conn.execute(
            "ALTER TABLE patients ADD COLUMN status TEXT DEFAULT 'Admitted'"
        )
    except:
        pass

    try:
        conn.execute("ALTER TABLE patients ADD COLUMN ward TEXT")
    except:
        pass

    try:
        conn.execute("ALTER TABLE patients ADD COLUMN bed_number INTEGER")
    except:
        pass

    conn.commit()
    conn.close()
    
    # ---------------- DEFAULT AMBULANCES ----------------

def add_default_ambulances():
    conn = get_db()

    existing = conn.execute("SELECT COUNT(*) FROM ambulances").fetchone()[0]

    if existing == 0:
        ambulances = [
            ("KA01AB1234", "Ravi Kumar", "9876543210", "Available"),
            ("KA02CD5678", "Suresh", "9123456780", "Busy"),
            ("KA03EF9012", "Mahesh", "9988776655", "Available"),
            ("KA04GH3456", "Ramesh", "9090909090", "Maintenance"),
            ("KA05IJ7890", "Kiran", "9345678901", "Available")
        ]

        conn.executemany("""
        INSERT INTO ambulances (number, driver, phone, status)
        VALUES (?, ?, ?, ?)
        """, ambulances)

        conn.commit()

    conn.close()


# ---------------- INITIAL CALLS ----------------

create_tables()
fix_database()
add_default_ambulances()

conn = get_db()

conn.execute("""
UPDATE prescriptions
SET date = REPLACE(date, '/15/26', '')
""")

conn.commit()
conn.close()

    
# ---------------- AUTO BED ASSIGN ----------------

def assign_bed(ward_type):
    conn = get_db()

    # ✅ get all used beds in that ward (ignore NULL)
    rows = conn.execute("""
        SELECT bed_number FROM patients 
        WHERE ward=? AND bed_number IS NOT NULL
    """, (ward_type,)).fetchall()

    used_beds = [row["bed_number"] for row in rows]

    bed = 1
    while bed in used_beds:
        bed += 1

    conn.close()
    return bed
# ---------------- DOCTORS DATA ----------------

doctors_data = {
    "vasanth": {
        "name": "Dr. Vasanth",
        "image": "doctor10.jpeg",
        "specialist": "Psychologist",
        "qualification": "MBBS, MS Psychology",
        "experience": "2.5 Years",
        "phone": "9353449425",
        "about": "Expert in mental health and counseling.",
        "hospital": "NLV Hospital",
        "availability": "Mon - Fri",
        "timing": "10 AM - 4 PM",
        "fee": "₹500"
    },
    "deekshitha": {
        "name": "Dr. Deekshitha",
        "image": "doctor2.jpeg",
        "specialist": "Dermatologist",
        "qualification": "MBBS, MD Dermatology",
        "experience": "4 Years",
        "phone": "9876543210",
        "about": "Skin and hair specialist.",
        "hospital": "NLV Hospital",
        "availability": "Mon - Sat",
        "timing": "11 AM - 5 PM",
        "fee": "₹600"
    },
    "monisha": {
        "name": "Dr. Monisha",
        "image": "doctor3.jpeg",
        "specialist": "Cardiologist",
        "qualification": "MBBS, MD Cardiology",
        "experience": "5 Years",
        "phone": "9123456780",
        "about": "Heart specialist with advanced care.",
        "hospital": "NLV Hospital",
        "availability": "Mon - Sat",
        "timing": "9 AM - 3 PM",
        "fee": "₹700"
    },
    "nanda": {
        "name": "Dr. Nanda",
        "image": "doctor4.jpeg",
        "specialist": "Orthopedic",
        "qualification": "MBBS, MS Orthopedics",
        "experience": "6 Years",
        "phone": "9988776655",
        "about": "Bone and joint specialist.",
        "hospital": "NLV Hospital",
        "availability": "Mon - Fri",
        "timing": "10 AM - 4 PM",
        "fee": "₹650"
    },
    "vincy": {
        "name": "Dr. Vincy",
        "image": "doctor5.jpeg",
        "specialist": "Gynecologist",
        "qualification": "MBBS, MS Gynecology",
        "experience": "7 Years",
        "phone": "9871234560",
        "about": "Expert in women's health.",
        "hospital": "NLV Hospital",
        "availability": "Mon - Sat",
        "timing": "10 AM - 2 PM",
        "fee": "₹800"
    },
    "likith": {
        "name": "Dr. Likith",
        "image": "doctor6.jpeg",
        "specialist": "Neurologist",
        "qualification": "MBBS, DM Neurology",
        "experience": "8 Years",
        "phone": "9012345678",
        "about": "Brain and nerve specialist.",
        "hospital": "NLV Hospital",
        "availability": "Tue - Sat",
        "timing": "12 PM - 6 PM",
        "fee": "₹900"
    },
    "yogesh": {
        "name": "Dr. Yogesh",
        "image": "doctor12.jpeg",
        "specialist": "General Physician",
        "qualification": "MBBS",
        "experience": "3 Years",
        "phone": "9090909090",
        "about": "General health and wellness expert.",
        "hospital": "NLV Hospital",
        "availability": "Mon - Sun",
        "timing": "8 AM - 2 PM",
        "fee": "₹400"
    },
    "deepika": {
        "name": "Dr. Deepika",
        "image": "doctor8.jpeg",
        "specialist": "Pediatrician",
        "qualification": "MBBS, MD Pediatrics",
        "experience": "5 Years",
        "phone": "9345678901",
        "about": "Child care specialist.",
        "hospital": "NLV Hospital",
        "availability": "Mon - Sat",
        "timing": "10 AM - 3 PM",
        "fee": "₹600"
    },
    "vignesh": {
        "name": "Dr. Vignesh",
        "image": "doctor9.jpeg",
        "specialist": "ENT Specialist",
        "qualification": "MBBS, MS ENT",
        "experience": "4 Years",
        "phone": "9786543210",
        "about": "Ear, nose, and throat specialist.",
        "hospital": "NLV Hospital",
        "availability": "Mon - Fri",
        "timing": "11 AM - 4 PM",
        "fee": "₹550"
    },
    "manojkumar": {
        "name": "Dr. Manoj Kumar",
        "image": "doctor1.jpeg",
        "specialist": "Surgeon",
        "qualification": "MBBS, MS Surgery",
        "experience": "9 Years",
        "phone": "9654321780",
        "about": "Expert in general surgeries.",
        "hospital": "NLV Hospital",
        "availability": "Mon - Sat",
        "timing": "9 AM - 1 PM",
        "fee": "₹1000"
    }
}


doctor_specialization = {
    "Dr. Vasanth": "Psychologist",
    "Dr. Deekshitha": "Dermatologist",
    "Dr. Monisha": "Cardiologist",
    "Dr. Nanda": "Orthopedic",
    "Dr. Vincy": "Gynecologist",
    "Dr. Likith": "Neurologist",
    "Dr. Yogesh": "General Physician",
    "Dr. Deepika": "Pediatrician",
    "Dr. Vignesh": "ENT Specialist",
    "Dr. Manoj Kumar": "Surgeon"
}
# ---------------- SPECIALIST MEDICINES ----------------

specialist_medicines = {

    "Cardiologist": {
        "Tablets": [
            {"name": "Aspirin", "price": 50},
            {"name": "Atorvastatin", "price": 120},
            {"name": "Clopidogrel", "price": 90}
        ],
        "Syrups": [
            {"name": "Heart Tonic", "price": 110}
        ],
        "Injections": [
            {"name": "Heparin Injection", "price": 300}
        ]
    },

    "Dermatologist": {
        "Tablets": [
            {"name": "Cetirizine", "price": 40},
            {"name": "Antihistamine Tablets", "price": 60}
        ],
        "Syrups": [
            {"name": "Skin Allergy Syrup", "price": 85}
        ],
        "Injections": [
            {"name": "Steroid Injection", "price": 250}
        ]
    },

    "Orthopedic": {
        "Tablets": [
            {"name": "Calcium Tablets", "price": 150},
            {"name": "Ibuprofen", "price": 60},
            {"name": "Vitamin D3", "price": 200}
        ],
        "Syrups": [
            {"name": "Bone Strength Syrup", "price": 130}
        ],
        "Injections": [
            {"name": "Pain Relief Injection", "price": 220}
        ]
    },

    "Psychologist": {
        "Tablets": [
            {"name": "Sertraline", "price": 180},
            {"name": "Fluoxetine", "price": 170},
            {"name": "Alprazolam", "price": 140}
        ],
        "Syrups": [
            {"name": "Relax Syrup", "price": 140}
        ],
        "Injections": [
            {"name": "Diazepam Injection", "price": 250}
        ]
    },

    "Gynecologist": {
        "Tablets": [
            {"name": "Iron Tablets", "price": 100},
            {"name": "Folic Acid", "price": 80}
        ],
        "Syrups": [
            {"name": "Pregnancy Care Syrup", "price": 150}
        ],
        "Injections": [
            {"name": "Hormone Injection", "price": 350}
        ]
    },

    "Neurologist": {
        "Tablets": [
            {"name": "Gabapentin", "price": 200},
            {"name": "Levetiracetam", "price": 250}
        ],
        "Syrups": [
            {"name": "Nerve Support Syrup", "price": 160}
        ],
        "Injections": [
            {"name": "Neuro Injection", "price": 400}
        ]
    },

    "General Physician": {
        "Tablets": [
            {"name": "Paracetamol", "price": 30},
            {"name": "Azithromycin", "price": 90}
        ],
        "Syrups": [
            {"name": "Cough Syrup", "price": 70}
        ],
        "Injections": [
            {"name": "Antibiotic Injection", "price": 180}
        ]
    },

    "Pediatrician": {
        "Tablets": [
            {"name": "Kids Paracetamol", "price": 40}
        ],
        "Syrups": [
            {"name": "Baby Cough Syrup", "price": 60},
            {"name": "Vitamin Syrup", "price": 80}
        ],
        "Injections": [
            {"name": "Vaccination Injection", "price": 500}
        ]
    },

    "ENT Specialist": {
        "Tablets": [
            {"name": "Sinus Tablets", "price": 75},
            {"name": "Antibiotic ENT", "price": 110}
        ],
        "Syrups": [
            {"name": "Throat Syrup", "price": 90}
        ],
        "Injections": [
            {"name": "ENT Injection", "price": 200}
        ]
    },

    "Surgeon": {
        "Tablets": [
            {"name": "Painkiller", "price": 100},
            {"name": "Antibiotic Tablets", "price": 120}
        ],
        "Syrups": [
            {"name": "Recovery Syrup", "price": 140}
        ],
        "Injections": [
            {"name": "Anesthesia Injection", "price": 600}
        ]
    }
}

# ---------------- BASIC PAGES ----------------

@app.route("/")
def home():
    return render_template("welcome.html")


@app.route("/index")
def index():
    return render_template("index.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


# ---------------- DOCTORS ----------------

@app.route("/doctors")
def doctors():
    return render_template("doctors.html", doctors=doctors_data)


@app.route("/doctor/<key>")
def doctor_detail(key):
    doctor = doctors_data.get(key)
    return render_template("doctor_detail.html", doctor=doctor)


# ---------------- APPOINTMENTS ----------------

@app.route("/appointment")
def appointment():
    doctor = request.args.get("doctor")
    return render_template("appointment.html", doctor=doctor)


@app.route("/add_appointment", methods=["POST"])
def add_appointment():
    data = (
        request.form["patient"],
        request.form["age"],
        request.form["gender"],
        request.form["doctor"],
        request.form["date"],
        request.form["time"]
    )

    conn = get_db()
    conn.execute("""
    INSERT INTO appointments (patient, age, gender, doctor, date, time)
    VALUES (?, ?, ?, ?, ?, ?)
    """, data)

    conn.commit()
    conn.close()

    return redirect("/appointments")

    conn = get_db()
    conn.execute("INSERT INTO appointments (patient,doctor,date,time) VALUES (?,?,?,?)", data)
    conn.commit()
    conn.close()

    return redirect("/appointments")


@app.route("/appointments")
def appointments():
    conn = get_db()
    doctor = request.args.get("doctor")

    if doctor:
        data = conn.execute("SELECT * FROM appointments WHERE doctor=?", (doctor,)).fetchall()
    else:
        data = conn.execute("SELECT * FROM appointments").fetchall()

    conn.close()
    return render_template("appointments.html", appointments=data)


@app.route("/delete_appointment/<int:id>")
def delete_appointment(id):
    conn = get_db()
    conn.execute("DELETE FROM appointments WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/appointments")


# ---------------- PATIENTS ----------------

@app.route("/patients")
def patients():
    conn = get_db()
    data = conn.execute("SELECT * FROM patients").fetchall()
    conn.close()
    return render_template("patients.html", patients=data, doctors=doctors_data)

@app.route("/discharge_patient/<int:id>")
def discharge_patient(id):
    conn = get_db()
    conn.execute("UPDATE patients SET status='Discharged' WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/patients")

# ✅ UPDATED ADD PATIENT
@app.route("/add_patient", methods=["POST"])
def add_patient():
    name = request.form["name"]
    age = request.form["age"]
    gender = request.form["gender"]
    doctor = request.form["doctor"]
    patient_type = request.form["type"]

    ward = None
    bed = None

    # For ward / ICU patients
    if patient_type in ["ward", "icu"]:

        # ICU automatically gets ICU ward
        if patient_type == "icu":
            ward = "ICU"
        else:
            ward = request.form.get("ward")

            # Default ward if nothing selected
            if not ward:
                ward = "General Ward"

        bed = assign_bed(ward)

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO patients
        (name, age, gender, doctor, type, ward, bed_number, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        name,
        age,
        gender,
        doctor,
        patient_type,
        ward,
        bed,
        "Admitted" if patient_type in ["ward", "icu"] else "Regular"
    ))

    conn.commit()
    conn.close()

    return redirect("/patients")

@app.route("/delete_patient/<int:id>")
def delete_patient(id):
    conn = get_db()
    conn.execute("DELETE FROM patients WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/patients")


# ✅ UPDATED MOVE PATIENT
@app.route("/move_patient/<int:id>", methods=["POST"])
def move_patient(id):
    new_type = request.form["type"]

    ward = None
    bed = None

    if new_type == "icu":
        ward = "ICU"
        bed = assign_bed(ward)
        status = "Admitted"

    elif new_type == "ward":
        ward = request.form.get("ward")

        if not ward:
            ward = "General Ward"

        bed = assign_bed(ward)
        status = "Admitted"

    else:
        status = "Regular"

    conn = get_db()
    conn.execute("""
    UPDATE patients 
    SET type=?, ward=?, bed_number=?, status=? 
    WHERE id=?
    """, (new_type, ward, bed, status, id))

    conn.commit()
    conn.close()

    return redirect("/patients")


# ---------------- WARD ----------------

@app.route("/ward")
def ward():
    conn = get_db()

    # All admitted ward + ICU patients
    patients = conn.execute("""
        SELECT * FROM patients 
        WHERE type IN ('ward','icu') AND status='Admitted'
    """).fetchall()

    # 🔢 TOTAL BEDS (you can change limits)
    TOTAL_GENERAL = 10
    TOTAL_EMERGENCY = 5
    TOTAL_SPECIAL = 7
    TOTAL_ICU = 5

    # 🔢 OCCUPIED
    general = conn.execute("SELECT COUNT(*) FROM patients WHERE ward='General Ward' AND status='Admitted'").fetchone()[0]
    emergency = conn.execute("SELECT COUNT(*) FROM patients WHERE ward='Emergency Ward' AND status='Admitted'").fetchone()[0]
    special = conn.execute("SELECT COUNT(*) FROM patients WHERE ward='Special Ward' AND status='Admitted'").fetchone()[0]
    icu = conn.execute("SELECT COUNT(*) FROM patients WHERE type='icu' AND status='Admitted'").fetchone()[0]

    conn.close()

    return render_template("ward.html",
                           patients=patients,
                           general=general,
                           emergency=emergency,
                           special=special,
                           icu=icu,
                           total_general=TOTAL_GENERAL,
                           total_emergency=TOTAL_EMERGENCY,
                           total_special=TOTAL_SPECIAL,
                           total_icu=TOTAL_ICU)

# ---------------- LAB ----------------

@app.route("/laboratory")
def laboratory():
    return render_template("laboratory.html")


@app.route("/add_test", methods=["POST"])
def add_test():
    conn = get_db()
    conn.execute("""
    INSERT INTO lab_tests (patient,test,date)
    VALUES (?,?,?)
    """, (
        request.form["patient"],
        request.form["test"],
        request.form["date"]
    ))
    conn.commit()
    conn.close()
    return redirect("/lab_tests")


@app.route("/lab_tests")
def lab_tests():
    conn = get_db()
    data = conn.execute("SELECT * FROM lab_tests").fetchall()
    conn.close()
    return render_template("lab_tests.html", tests=data)


@app.route("/delete_test/<int:id>")
def delete_test(id):
    conn = get_db()
    conn.execute("DELETE FROM lab_tests WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/lab_tests")


# ---------------- AMBULANCE ----------------

@app.route("/ambulance")
def ambulance():
    conn = get_db()
    data = conn.execute("SELECT * FROM ambulances").fetchall()
    conn.close()
    return render_template("ambulance.html", ambulances=data)


@app.route("/update_status", methods=["POST"])
def update_status():
    number = request.form["number"]
    status = request.form["status"]

    conn = get_db()
    conn.execute("UPDATE ambulances SET status=? WHERE number=?", (status, number))
    conn.commit()
    conn.close()

    return redirect("/ambulance")


# ---------------- PHARMACY MAIN ----------------

@app.route("/pharmacy")
def pharmacy():
    return render_template("pharmacy.html", doctors=doctors_data)

# ---------------- ADD MEDICINE ----------------

@app.route("/add_medicine/<doctor>/<mtype>", methods=["GET", "POST"])
def add_medicine(doctor, mtype):

    if request.method == "POST":
        name = request.form["name"]
        price = request.form["price"]
        stock = request.form["stock"]
        expiry = request.form["expiry"]

        conn = get_db()
        conn.execute("""
        INSERT INTO medicines(doctor, category, name, price, stock, expiry)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (doctor, mtype, name, price, stock, expiry))
        conn.commit()

        return redirect(url_for("pharmacy_medicines",
                                doctor=doctor,
                                mtype=mtype))

    return render_template("add_medicine.html",
                           doctor=doctor,
                           type=mtype)


# ---------------- SEARCH MEDICINE ----------------

@app.route("/search_medicine", methods=["POST"])
def search_medicine():
    keyword = request.form["keyword"]

    conn = get_db()
    meds = conn.execute("""
    SELECT * FROM medicines
    WHERE name LIKE ?
    """, ('%' + keyword + '%',)).fetchall()

    return render_template("pharmacy_medicines.html",
                           medicines=meds,
                           doctor="search",
                           type="Search Results")


# ---------------- VIEW MEDICINES ----------------

@app.route("/pharmacy/<doctor>/<category>")
def pharmacy_medicines(doctor, category):
    conn = get_db()

    meds = conn.execute("""
        SELECT * FROM medicines
        WHERE doctor=? AND category=?
    """, (doctor, category)).fetchall()

    conn.close()

    return render_template(
        "pharmacy_medicines.html",
        medicines=meds,
        doctor=doctor,
        type=category
    )

# ---------------- VIEW TYPES ----------------
from datetime import datetime

@app.route("/pay_consultation", methods=["POST"])
def pay_consultation():
    patient = request.form.get("patient")
    doctor = request.form.get("doctor")

    # ✅ SAFE FEE HANDLING
    fee_raw = request.form.get("fee", "0")

    # remove ₹ and spaces
    fee_clean = fee_raw.replace("₹", "").strip()

    try:
        fee = int(fee_clean)
    except ValueError:
        fee = 0

    method = request.form.get("method")

    conn = get_db()
    conn.execute("""
        INSERT INTO consultation_payments (patient, doctor, fee, method)
        VALUES (?, ?, ?, ?)
    """, (patient, doctor, fee, method))
    conn.commit()
    conn.close()

    return render_template("dfees.html",
                       patient=patient,
                       doctor=doctor,
                       fee=fee,
                       method=method,
                       current_date=datetime.now().strftime("%Y-%m-%d %H:%M"))

@app.route("/update_appointment_status/<int:id>", methods=["POST"])
def update_appointment_status(id):

    status = request.form.get("status")

    if status not in ["Pending", "Completed"]:
        return redirect("/appointments")

    conn = get_db()
    conn.execute(
        "UPDATE appointments SET status=? WHERE id=?",
        (status, id)
    )
    conn.commit()
    conn.close()

    return redirect("/appointments")

@app.route("/add_prescription/<int:id>", methods=["GET", "POST"])
def add_prescription(id):

    conn = get_db()

    appointment = conn.execute(
        "SELECT * FROM appointments WHERE id=?", (id,)
    ).fetchone()

    doctor_name = appointment["doctor"]

    if doctor_name in doctors_data:
        doctor_name = doctors_data[doctor_name]["name"]

    spec = doctor_specialization.get(
        doctor_name,
        "General Physician"
    )

    current_date = datetime.now().strftime("%Y-%m-%d")
    current_time = datetime.now().strftime("%H:%M")

    if request.method == "POST":

        medicines_list = []

        for i in range(1, 4):
            med = request.form.get(f"med{i}")
            freq = request.form.get(f"freq{i}")

            if med:
                medicines_list.append(f"{med}|{freq}")

        medicines = ",".join(medicines_list)

        conn.execute("""
        INSERT INTO prescriptions
        (
            appointment_id,
            patient_name,
            doctor,
            age,
            gender,
            diagnosis,
            medicines,
            date
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            id,
            appointment["patient"],
            appointment["doctor"],
            appointment["age"],
            appointment["gender"],
            request.form.get("diagnosis"),
            medicines,
            datetime.now().strftime("%Y-%m-%d %H:%M")
        ))

        conn.commit()
        conn.close()

        return redirect("/appointments")

    return render_template(
        "add_prescription.html",
        appointment=appointment,
        spec=spec,
        meds=specialist_medicines,
        current_date=current_date,
        current_time=current_time
    )

@app.route("/prescription")
def prescription():
    conn = get_db()
    data = conn.execute("SELECT * FROM prescriptions").fetchall()
    conn.close()

    return render_template(
        "prescription.html",
        data=data,
        meds_dict=specialist_medicines   # ✅ ADD THIS
    )

@app.route("/delete_prescription/<int:id>")
def delete_prescription(id):
    conn = get_db()
    conn.execute("DELETE FROM prescriptions WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/prescription")

    
from datetime import datetime

@app.route("/pay_lab", methods=["POST"])
def pay_lab():

    patient = request.form.get("patient")
    test = request.form.get("test")
    amount = request.form.get("amount")
    method = request.form.get("method")

    conn = get_db()
    conn.execute("""
        INSERT INTO lab_payments (patient, test, amount, method)
        VALUES (?, ?, ?, ?)
    """, (patient, test, amount, method))

    conn.commit()
    conn.close()

    return render_template("lab_payments.html",
                           patient=patient,
                           test=test,
                           amount=amount,
                           method=method,
                           date=datetime.now().strftime("%Y-%m-%d %H:%M"))


@app.route('/auto_record/<int:patient_id>')
def auto_record(patient_id):
    conn = get_db()

    patient = conn.execute(
        "SELECT * FROM patients WHERE id=?",
        (patient_id,)
    ).fetchone()

    if not patient:
        return "Patient not found", 404

    # ✅ GET LATEST PRESCRIPTION
    prescription = conn.execute("""
        SELECT * FROM prescriptions
        WHERE patient_name=?
        ORDER BY id DESC
        LIMIT 1
    """, (patient["name"],)).fetchone()

    conn.close()

    if not prescription:
        return "No prescription found"

    record = {
        "patient_id": patient["id"],
        "patient_name": prescription["patient_name"],
        "doctor": prescription["doctor"],
        "age": prescription["age"],
        "ward": patient["ward"] if patient["ward"] else "OPD",
        "diagnosis": prescription["diagnosis"],
        "medicines": prescription["medicines"],
        "date": prescription["date"]
    }

    return render_template("record_preview.html", record=record)
    
    # ================= END =================

    # ✅ SAFE WARD
    ward = patient["ward"] if patient["ward"] else "OPD"

    # ✅ FINAL RECORD
    record = {
        "patient_id": patient["id"],
        "patient_name": patient["name"],
        "doctor": doctor_name,
        "age": patient["age"],
        "ward": ward,
        "diagnosis": diagnosis,
        "medicines": medicines,
        "date": datetime.now().strftime("%Y-%m-%d")
    }

    return render_template("record_preview.html", record=record)

@app.route('/save_record', methods=['POST'])
def save_record():
    conn = get_db()

    conn.execute("""
        INSERT INTO medical_records
        (patient_id, patient_name, doctor, diagnosis, medicines, ward, date)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        request.form['patient_id'],
        request.form['patient_name'],
        request.form['doctor'],
        request.form['diagnosis'],
        request.form['medicines'],
        request.form['ward'],
        request.form['date']
    ))

    conn.commit()
    conn.close()

    return redirect('/medical_records')


@app.route('/medical_records')
def medical_records():
    conn = get_db()
    records = conn.execute("SELECT * FROM medical_records").fetchall()
    conn.close()

    return render_template("medical_records.html", records=records)

@app.route("/delete_record/<int:id>")
def delete_record(id):
    conn = get_db()
    conn.execute("DELETE FROM medical_records WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/medical_records")


@app.route("/add_prescription_patient/<int:patient_id>", methods=["GET", "POST"])
def add_prescription_patient(patient_id):
    conn = get_db()

    # ✅ GET PATIENT
    patient = conn.execute(
        "SELECT * FROM patients WHERE id=?",
        (patient_id,)
    ).fetchone()

    if not patient:
        return "Patient not found"

    doctor_name = patient["doctor"]

    # ✅ GET SPECIALIZATION
    spec = doctor_specialization.get(doctor_name, "General Physician")

    # ================= POST =================
    if request.method == "POST":

        medicines_list = []

        for i in range(1, 4):
            med = request.form.get(f"med{i}")
            freq = request.form.get(f"freq{i}")

            if med:
                medicines_list.append(f"{med}|{freq}")

        medicines = ",".join(medicines_list)

        conn.execute("""
        INSERT INTO prescriptions 
        (patient_name, doctor, age, diagnosis, medicines, date)
        VALUES (?, ?, ?, ?, ?,?)
        """, (
            patient["name"],
            patient["doctor"],
            patient["age"],
            request.form.get("diagnosis"),
            medicines,
            datetime.now().strftime("%Y-%m-%d %H:%M")
        ))

        conn.commit()
        conn.close()

        return redirect("/patients")

    return render_template(
        "add_prescription.html",
        a=patient,
        spec=spec,
        meds=specialist_medicines
    )

    
@app.route("/pay_ward", methods=["POST"])
def pay_ward():

    patient = request.form.get("patient")
    ward = request.form.get("ward")
    days = int(request.form.get("days"))

    # 💰 Charges per day
    ward_prices = {
        "General Ward": 500,
        "Emergency Ward": 1000,
        "Special Ward": 2000,
        "ICU": 5000
    }

    price_per_day = ward_prices.get(ward, 500)
    amount = price_per_day * days

    method = request.form.get("method")

    conn = get_db()

    # ✅ SAVE PAYMENT
    conn.execute("""
        INSERT INTO ward_payments (patient, ward, days, amount, method)
        VALUES (?, ?, ?, ?, ?)
    """, (patient, ward, days, amount, method))

    # 🔢 TOTAL BEDS (same as ward route)
    TOTAL_GENERAL = 10
    TOTAL_EMERGENCY = 5
    TOTAL_SPECIAL = 7
    TOTAL_ICU = 5

    # 🔢 OCCUPIED (same logic)
    general = conn.execute(
        "SELECT COUNT(*) FROM patients WHERE ward='General Ward' AND status='Admitted'"
    ).fetchone()[0]

    emergency = conn.execute(
        "SELECT COUNT(*) FROM patients WHERE ward='Emergency Ward' AND status='Admitted'"
    ).fetchone()[0]

    special = conn.execute(
        "SELECT COUNT(*) FROM patients WHERE ward='Special Ward' AND status='Admitted'"
    ).fetchone()[0]

    icu = conn.execute(
        "SELECT COUNT(*) FROM patients WHERE type='icu' AND status='Admitted'"
    ).fetchone()[0]

    conn.commit()
    conn.close()

    return render_template("ward_bill.html",
                           patient=patient,
                           ward=ward,
                           days=days,
                           amount=amount,
                           method=method,

                           # ✅ DATE
                           date=datetime.now().strftime("%Y-%m-%d %H:%M"),

                           # ✅ SAME AS /ward
                           general=general,
                           emergency=emergency,
                           special=special,
                           icu=icu,
                           total_general=TOTAL_GENERAL,
                           total_emergency=TOTAL_EMERGENCY,
                           total_special=TOTAL_SPECIAL,
                           total_icu=TOTAL_ICU)


@app.route("/remove_patient/<int:id>")
def remove_patient(id):
    conn = get_db()
    conn.execute("DELETE FROM patients WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/ward")


@app.route("/process_discharge/<int:id>")
def process_discharge(id):
    conn = get_db()

    # GET PATIENT
    p = conn.execute(
        "SELECT * FROM patients WHERE id=?",
        (id,)
    ).fetchone()

    if not p:
        return "Patient not found"

    # UPDATE STATUS
    conn.execute(
        "UPDATE patients SET status='Discharged' WHERE id=?",
        (id,)
    )

    # SAVE DISCHARGE RECORD
    conn.execute("""
    INSERT INTO discharge_records
    (patient_id, patient_name, doctor, ward, bed_number, date, summary)
    VALUES (?,?,?,?,?,?,?)
    """, (
        id,
        p["name"],
        p["doctor"],
        p["ward"],
        p["bed_number"],
        datetime.now().strftime("%Y-%m-%d"),
        "Recovered and discharged"
    ))

    conn.commit()
    conn.close()

    # ✅ GO TO DISCHARGE PAGE
    return redirect("/discharge_records")


@app.route("/discharge_records")
def discharge_records():
    conn = get_db()

    data = conn.execute(
        "SELECT * FROM discharge_records ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template("discharge_records.html", records=data)

@app.route("/ambulance_payment/<number>")
def ambulance_payment(number):
    return render_template("ambulance_payment.html", number=number)

@app.route("/save_ambulance_payment", methods=["POST"])
def save_ambulance_payment():
    number = request.form["number"]
    patient = request.form["patient"]
    amount = request.form["amount"]
    method = request.form["method"]

    conn = get_db()
    conn.execute(
        "INSERT INTO ambulance_payments (number, patient, amount, method) VALUES (?, ?, ?, ?)",
        (number, patient, amount, method)
    )
    conn.commit()
    conn.close()

    return redirect("/ambulance")

if __name__ == "__main__":
    app.run(debug=True)