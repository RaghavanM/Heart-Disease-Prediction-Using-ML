from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import user_passes_test
from django.http import HttpResponse
from .models import Doctor, Patient, Appointment, Department









import numpy as np
import joblib
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from datetime import datetime
import io

def home(request):
    departments = Department.objects.all()
    doctors = Doctor.objects.all()[:5]  # Show only 5 doctors on homepage
    return render(request, 'hospital/home.html', {
        'departments': departments,
        'doctors': doctors
    })

# @login_required
def doctor_list(request):
    doctors = Doctor.objects.all()
    return render(request, 'hospital/doctor_list.html', {'doctors': doctors})

@login_required
def patient_list(request):
    patients = Patient.objects.all()
    return render(request, 'hospital/patient_list.html', {'patients': patients})

@login_required
def appointment_list(request):
    appointments = Appointment.objects.filter(patient__user=request.user)
    return render(request, 'hospital/appointment_list.html', {'appointments': appointments})

@login_required
def create_appointment(request):
    if request.method == 'POST':
        doctor_id = request.POST.get('doctor')
        appointment_date = request.POST.get('appointment_date')
        appointment_time = request.POST.get('appointment_time')
        symptoms = request.POST.get('symptoms')
        
        doctor = get_object_or_404(Doctor, id=doctor_id)
        patient = get_object_or_404(Patient, user=request.user)
        
        appointment = Appointment.objects.create(
            patient=patient,
            doctor=doctor,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            symptoms=symptoms
        )
        
        messages.success(request, 'Appointment created successfully!')
        return redirect('hospital:appointment_list')
    
    doctors = Doctor.objects.all()
    return render(request, 'hospital/create_appointment.html', {'doctors': doctors})

def doctor_signup(request):
    if request.method == 'POST':
        # Get form data
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        department_id = request.POST.get('department')
        specialization = request.POST.get('specialization')
        experience = request.POST.get('experience')
        contact_number = request.POST.get('contact_number')
        address = request.POST.get('address')

        # Check if username already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')
            return redirect('hospital:doctor_signup')

        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        # Get department
        department = get_object_or_404(Department, id=department_id)

        # Create doctor profile
        doctor = Doctor.objects.create(
            user=user,
            department=department,
            specialization=specialization,
            experience=experience,
            contact_number=contact_number,
            address=address
        )

        messages.success(request, 'Doctor account created successfully! Please login.')
        return redirect('hospital:doctor_login')

    departments = Department.objects.all()
    return render(request, 'hospital/doctor_signup.html', {'departments': departments})

def patient_signup(request):
    if request.method == 'POST':
        # Get form data
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        date_of_birth = request.POST.get('date_of_birth')
        gender = request.POST.get('gender')
        blood_group = request.POST.get('blood_group')
        contact_number = request.POST.get('contact_number')
        address = request.POST.get('address')
        medical_history = request.POST.get('medical_history')

        # Check if username already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')
            return redirect('hospital:patient_signup')

        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        # Create patient profile
        patient = Patient.objects.create(
            user=user,
            date_of_birth=date_of_birth,
            gender=gender,
            blood_group=blood_group,
            contact_number=contact_number,
            address=address,
            medical_history=medical_history
        )

        messages.success(request, 'Patient account created successfully! Please login.')
        return redirect('hospital:patient_login')

    return render(request, 'hospital/patient_signup.html')

def is_doctor(user):
    return hasattr(user, 'doctor')

def is_patient(user):
    return hasattr(user, 'patient')

def doctor_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None and hasattr(user, 'doctor'):
            login(request, user)
            messages.success(request, 'Welcome back, Dr. ' + user.get_full_name())
            return redirect('hospital:doctor_dashboard')
        else:
            messages.error(request, 'Invalid credentials or not a doctor account')
    
    return render(request, 'hospital/doctor_login.html')

def patient_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None and hasattr(user, 'patient'):
            login(request, user)
            messages.success(request, 'Welcome back, ' + user.get_full_name())
            return redirect('hospital:patient_dashboard')
        else:
            messages.error(request, 'Invalid credentials or not a patient account')
    
    return render(request, 'hospital/patient_login.html')

def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully')
    return redirect('hospital:home')

@login_required
@user_passes_test(is_doctor)
def doctor_dashboard(request):
    doctor = request.user.doctor
    appointments = Appointment.objects.filter(doctor=doctor).order_by('appointment_date', 'appointment_time')
    pending_count = appointments.filter(status='P').count()
    confirmed_count = appointments.filter(status='C').count()
    done_count = appointments.filter(status='D').count()
    cancelled_count = appointments.filter(status='X').count()
    return render(request, 'hospital/doctor_dashboard.html', {
        'doctor': doctor,
        'appointments': appointments,
        'pending_count': pending_count,
        'confirmed_count': confirmed_count,
        'done_count': done_count,
        'cancelled_count': cancelled_count,
    })

@login_required
@user_passes_test(is_patient)
def patient_dashboard(request):
    patient = request.user.patient
    appointments = Appointment.objects.filter(patient=patient).order_by('appointment_date', 'appointment_time')
    return render(request, 'hospital/patient_dashboard.html', {
        'patient': patient,
        'appointments': appointments
    })

@login_required
@user_passes_test(is_doctor)
def update_appointment_status(request, appointment_id):
    if request.method == 'POST':
        appointment = get_object_or_404(Appointment, id=appointment_id, doctor=request.user.doctor)
        new_status = request.POST.get('status')
        
        if new_status in ['C', 'X', 'D']:  # Confirm, Cancel, or Done
            appointment.status = new_status
            appointment.save()
            messages.success(request, f'Appointment status updated to {appointment.get_status_display()}')
        else:
            messages.error(request, 'Invalid status')
            
    return redirect('hospital:doctor_dashboard')

def unified_login(request):
    return render(request, 'hospital/unified_login.html')

@login_required
@user_passes_test(is_doctor)
def doctor_appointment_list(request):
    doctor = request.user.doctor
    appointments = Appointment.objects.filter(doctor=doctor).order_by('-appointment_date', '-appointment_time')
    return render(request, 'hospital/doctor_appointment_list.html', {
        'appointments': appointments,
        'doctor': doctor,
    })

@login_required
@user_passes_test(is_doctor)
def doctor_patient_history(request, patient_id):
    doctor = request.user.doctor
    patient = get_object_or_404(Patient, id=patient_id)
    appointments = Appointment.objects.filter(doctor=doctor, patient=patient).order_by('-appointment_date', '-appointment_time')
    return render(request, 'hospital/doctor_patient_history.html', {
        'patient': patient,
        'appointments': appointments,
        'doctor': doctor,
    })

def generate_prediction_report(request, prediction_result, input_data, patient_name=None):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        alignment=1  # Center alignment
    )
    story.append(Paragraph("Heart Disease Prediction Report", title_style))
    story.append(Spacer(1, 20))

    # Date and Patient Info
    story.append(Paragraph(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
    if patient_name:
        story.append(Paragraph(f"Patient Name: {patient_name}", styles['Normal']))
    story.append(Spacer(1, 20))

    # Prediction Result
    result_style = ParagraphStyle(
        'ResultStyle',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.red if prediction_result == 1 else colors.green
    )
    result_text = "Heart Disease Risk Detected" if prediction_result == 1 else "No Heart Disease Detected"
    story.append(Paragraph(f"Prediction Result: {result_text}", result_style))
    story.append(Spacer(1, 20))

    # Input Data Table
    data = [
        ['Parameter', 'Value', 'Normal Range'],
        ['Age', str(input_data['age']), '18-100'],
        ['Sex', 'Male' if input_data['sex'] == 1 else 'Female', 'Male/Female'],
        ['Chest Pain Type', ['Typical Angina', 'Atypical Angina', 'Non-anginal Pain', 'Asymptomatic'][input_data['cp']], 'N/A'],
        ['Resting Blood Pressure', f"{input_data['trestbps']} mm Hg", '90-140 mm Hg'],
        ['Cholesterol', f"{input_data['chol']} mg/dL", '125-200 mg/dL'],
        ['Fasting Blood Sugar', '> 120 mg/dL' if input_data['fbs'] == 1 else '≤ 120 mg/dL', '≤ 120 mg/dL'],
        ['Max Heart Rate', str(input_data['thalach']), '60-202 bpm'],
        ['Exercise Angina', 'Yes' if input_data['exang'] == 1 else 'No', 'No'],
        ['ST Depression', str(input_data['oldpeak']), '0-6.2 mm'],
    ]
    
    table = Table(data, colWidths=[2*inch, 2*inch, 2*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(table)
    story.append(Spacer(1, 20))

    # Medical Cautions
    story.append(Paragraph("Medical Cautions and Recommendations:", styles['Heading2']))
    cautions = [
        "1. Regular check-ups are recommended every 6 months.",
        "2. Maintain a healthy diet low in saturated fats and cholesterol.",
        "3. Regular exercise (30 minutes daily) is advised.",
        "4. Monitor blood pressure regularly.",
        "5. Avoid smoking and limit alcohol consumption.",
        "6. Keep stress levels under control.",
        "7. Maintain a healthy weight.",
        "8. Get adequate sleep (7-8 hours per night)."
    ]
    for caution in cautions:
        story.append(Paragraph(caution, styles['Normal']))
        story.append(Spacer(1, 6))

    # Additional Notes
    story.append(Spacer(1, 20))
    story.append(Paragraph("Important Notes:", styles['Heading2']))
    notes = [
        "• This prediction is based on machine learning algorithms and should not be considered as a final medical diagnosis.",
        "• Please consult with a healthcare professional for proper medical advice.",
        "• Keep this report for your medical records and future reference.",
        "• Regular monitoring of your health parameters is essential."
    ]
    for note in notes:
        story.append(Paragraph(note, styles['Normal']))
        story.append(Spacer(1, 6))

    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer

@login_required
def heart_disease_prediction(request):
    prediction_result = None
    context = {
        'prediction_result': None,
        'age': None,
        'trestbps': None,
        'chol': None,
        'thalach': None,
        'input_data': None
    }
    
    if request.method == 'POST':
        try:
            # Get form data
            input_data = {
                'age': int(request.POST.get('age')),
                'sex': int(request.POST.get('sex')),
                'cp': int(request.POST.get('cp')),
                'trestbps': int(request.POST.get('trestbps')),
                'chol': int(request.POST.get('chol')),
                'fbs': int(request.POST.get('fbs')),
                'restecg': int(request.POST.get('restecg')),
                'thalach': int(request.POST.get('thalach')),
                'exang': int(request.POST.get('exang')),
                'oldpeak': float(request.POST.get('oldpeak')),
                'slope': int(request.POST.get('slope')),
                'ca': int(request.POST.get('ca')),
                'thal': int(request.POST.get('thal'))
            }

            # Check if PDF download is requested
            if 'download_pdf' in request.POST:
                # Load the model and make prediction
                model = joblib.load('heart_disease.pkl')
                input_array = np.array([list(input_data.values())])
                prediction = model.predict(input_array)
                prediction_result = prediction[0]

                # Get patient name if available
                patient_name = None
                if hasattr(request.user, 'patient'):
                    patient_name = request.user.get_full_name()
                elif hasattr(request.user, 'doctor'):
                    patient_name = "Doctor's Assessment"

                # Generate PDF
                buffer = generate_prediction_report(request, prediction_result, input_data, patient_name)
                
                # Create the HttpResponse object with PDF headers
                response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
                filename = f"heart_disease_prediction_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
                response['Content-Disposition'] = f'attachment; filename="{filename}"'
                return response

            # Regular prediction flow
            model = joblib.load('heart_disease.pkl')
            input_array = np.array([list(input_data.values())])
            prediction = model.predict(input_array)
            prediction_result = prediction[0]

            # Update context with prediction result and input values for visualization
            context.update({
                'prediction_result': prediction_result,
                'age': input_data['age'],
                'trestbps': input_data['trestbps'],
                'chol': input_data['chol'],
                'thalach': input_data['thalach'],
                'input_data': input_data
            })

        except Exception as e:
            messages.error(request, f"Error making prediction: {str(e)}")

    return render(request, 'hospital/heart_disease_prediction.html', context)



# # chatbot/views.py
# # from django.shortcuts import render
# from django.http import JsonResponse
# # import joblib
# # import numpy as np
#
# # Load the model
# model = joblib.load("chatbot/ml_model.pkl")
#
# # Define the expected feature order
# FEATURES = ['age', 'sex', 'cp', 'trestbps', 'chol', 'fbs',
#             'restecg', 'thalach', 'exang', 'oldpeak', 'slope',
#             'ca', 'thal']
#
# # Store session data
# session_data = {}
#
# # Chatbot Logic
# def chatbot_api(request):
#     user_input = request.GET.get("msg")
#     session_id = request.session.session_key or request.session.create()
#
#     # Step-by-step form
#     questions = {
#         0: "What is your age?",
#         1: "What is your sex? (1 = male, 0 = female)",
#         2: "Chest pain type (0-3)?",
#         3: "Resting blood pressure?",
#         4: "Serum cholesterol (mg/dl)?",
#         5: "Fasting blood sugar > 120 mg/dl (1 = true, 0 = false)?",
#         6: "Resting electrocardiographic results (0-2)?",
#         7: "Maximum heart rate achieved?",
#         8: "Exercise induced angina (1 = yes, 0 = no)?",
#         9: "ST depression induced by exercise?",
#         10: "Slope of peak exercise ST segment (0-2)?",
#         11: "Number of major vessels (0-3)?",
#         12: "Thalassemia (1 = normal; 2 = fixed defect; 3 = reversable defect)?"
#     }
#
#     step = request.session.get("step", 0)
#     inputs = request.session.get("inputs", [])
#
#     if step < len(FEATURES):
#         try:
#             inputs.append(float(user_input))
#         except:
#             return JsonResponse({"response": "Please enter a valid number."})
#         request.session["inputs"] = inputs
#         request.session["step"] = step + 1
#         if step + 1 == len(FEATURES):
#             prediction = model.predict([inputs])[0]
#             result = "You may be at risk of heart disease." if prediction == 1 else "You are unlikely to have heart disease."
#             request.session.flush()
#             return JsonResponse({"response": result})
#         return JsonResponse({"response": questions[step + 1]})
#     else:
#         request.session["step"] = 0
#         request.session["inputs"] = []
#         return JsonResponse({"response": questions[0]})
