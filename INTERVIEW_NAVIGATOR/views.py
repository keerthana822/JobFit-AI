# --- Candidate Profile Update ---
from django.views.decorators.cache import never_cache

@never_cache
def update_candidate_profile(request):
    if not request.session.get('lid'):
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    candidate = student.objects.get(LOGIN=request.session['lid'])
    if request.method == 'POST':
        candidate.first_name = request.POST.get('first_name', candidate.first_name)
        candidate.last_name = request.POST.get('last_name', candidate.last_name)
        candidate.phone = request.POST.get('phone', candidate.phone)
        candidate.email = request.POST.get('email', candidate.email)
        candidate.gender = request.POST.get('gender', candidate.gender)
        candidate.qualification = request.POST.get('qualification', candidate.qualification)
        candidate.place = request.POST.get('place', candidate.place)
        candidate.role = request.POST.get('role', candidate.role)
        # Handle photo upload
        if 'photo' in request.FILES:
            photo_file = request.FILES['photo']
            fs = FileSystemStorage()
            filename = fs.save(photo_file.name, photo_file)
            candidate.photo = '/media/' + filename
        candidate.save()
        return HttpResponse("<script>alert('Profile updated successfully');window.location='/candidate_profile'</script>")
    context = {'candidate': candidate}
    return render(request, 'candidate/updateprofile.html', context)
from django.views.decorators.cache import never_cache
import datetime
import os
import random
import re
import smtplib
from email.mime.text import MIMEText
import code
import datetime
from datetime import timedelta
import random
import smtplib
import logging
import threading

import PyPDF2
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.db.models import Avg
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import render, redirect
from rest_framework.permissions import AllowAny

from .models import *

logger = logging.getLogger(__name__)

# Global thread-safe counter for concurrent face encoding requests
_face_encoding_lock = threading.Lock()
_face_encoding_count = 0
_max_concurrent_encodings = 2  # Allow max 2 concurrent face encoding operations



interview_email = "jobfit113355@gmail.com"
interview_password = "awfo igxn hqup zsfy"

#===================================================================================

# Create your views here.
def mainhome(request):
    request.session['head'] = "main home"
    return render (request,"index.html")


@never_cache
def adminhome(request):
    if request.session.get("lid", "") == "":
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    return render(request,"admin/index.html")
@never_cache
def student_home(request):
    if request.session.get("lid", "") == "":
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")

    return render(request,"candidate/index.html")

def register_company(request):
    return render(request,"company/registerindex.html")

def register_company_post(request):
    name=request.POST['name']
    place=request.POST['place']
    phone = request.POST['phone']
    Email = request.POST['Email']
    License_No = request.POST['LicenseNo']
    Estd_Year = request.POST['Estd.Year']
    Latitude = request.POST['Latitude']
    Longitude = request.POST['Longitude']
    photo = request.FILES['photo']
    fs = FileSystemStorage()
    filename = fs.save(photo.name, photo)
    photo_url = fs.url(filename)

    Password = request.POST['Password']
    Confirm_Password = request.POST['Confirm']
    if Password==Confirm_Password:


        obj1=login()
        obj1.username=Email
        obj1.usertype="pending"
        obj1.password=Password
        obj1.save()


        obj=companys()
        obj.company_name=name
        obj.place=place
        obj.phone=phone
        obj.email=Email
        obj.license_no=License_No
        obj.est_year=Estd_Year
        obj.latitude=Latitude
        obj.longitude=Longitude
        obj.logo=photo_url
        obj.LOGIN_id=obj1.id
        obj.save()
        return HttpResponse("<script>alert('registered successfully');window.location='/'</script>")
    else:
        return HttpResponse("<script>alert('Password mismatch');window.location='/register_company'</script>")


def register_student(request):
    request.session['head'] = "register student"
    return render(request, "candidate/registerindex.html")


def register_student_post(request):
    # Get form data
    f_n = request.POST.get('f_n', '').strip()
    l_n = request.POST.get('l_n', '').strip()
    q_f = request.POST.get('q_f', '').strip()
    g_r = request.POST.get('gender', '').strip()
    p_c = request.POST.get('p_c', '').strip()
    p_t = request.POST.get('p_t', '').strip()
    p_h = request.POST.get('p_h', '').strip()
    e_m = request.POST.get('e_m', '').strip()
    p_w = request.POST.get('p_w', '').strip()
    cpd = request.POST.get('cpd', '').strip()

    # Check if email already exists
    res = login.objects.filter(username=e_m)
    if res.exists():
        return HttpResponse("<script>alert('Email already exists');window.location='/register_student'</script>",
                            status=400)

    # Validate passwords match
    if p_w != cpd:
        return HttpResponse("<script>alert('Password does not match');window.location='/register_student'</script>",
                            status=400)

    photo = request.FILES['photo']
    filename = photo.name

    # Save file
    fs = FileSystemStorage()
    filename = fs.save(filename, photo)
    photo_url = fs.url(filename)

    # Create login record
    login_obj = login()
    login_obj.username = e_m
    login_obj.password = p_w
    login_obj.usertype = 'student'
    login_obj.save()

    # Create student record
    student_obj = student()
    student_obj.first_name = f_n
    student_obj.last_name = l_n
    student_obj.qualification = q_f
    student_obj.place = p_c
    student_obj.role = p_t
    student_obj.phone = p_h
    student_obj.email = e_m
    student_obj.gender = g_r
    student_obj.photo = photo_url
    student_obj.LOGIN = login_obj
    student_obj.save()

    return HttpResponse("<script>alert('Registered successfully');window.location='/'</script>", status=200)


def logout(request):
    request.session.flush()  # Properly clear all session data
    return HttpResponse("<script>alert('logout success');window.location='/'</script>")

#=================================================================


def log(request):
    request.session['head'] = "login"
    return render(request,"login index.html")

def logpost(request):
    un=request.POST['username']
    ps=request.POST['password']
    res=login.objects.filter(username=un,password=ps)
    if res.exists():
        res=res[0]
        request.session['lid']=res.id
        request.session['count'] = 0
        request.session['lg']=1
        if res.usertype == "admin":
            return HttpResponse("<script>alert('Login successful');window.location='/adminhome'</script>")
        elif res.usertype == "company":
            return HttpResponse("<script>alert('Login successful');window.location='/home'</script>")
        elif res.usertype == "student":
            return HttpResponse("<script>alert('Login successful');window.location='/student_home'</script>")

        return HttpResponse("<script>alert('invalid');window.location='/'</script>")
    return HttpResponse("<script>alert('inavlid');window.location='/'</script>")




# ================================== ADMIN ========================================
@never_cache
def viewandverifycompany(request):
    if request.session["lid"] == "":
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "view company"
    data = companys.objects.filter(LOGIN__usertype='pending')
    return render(request,"admin/view and verify company.html",{"data":data})


@never_cache
def approve_company(request,id):
    login.objects.filter(id=id).update(usertype='company')
    try:
        gmail = smtplib.SMTP('smtp.gmail.com', 587)
        gmail.ehlo()
        gmail.starttls()
        gmail.login(interview_email, interview_password)
    except Exception as e:
        print("Couldn't setup email!!" + str(e))
    msg = MIMEText("Interview Simulator  verified your account. Please Login for more details!!!")
    msg['Subject'] = 'Verification'
    msg['To'] = login.objects.filter(id=id)[0].username
    msg['From'] = interview_email
    try:
        gmail.send_message(msg)
    except Exception as e:
        print("COULDN'T SEND EMAIL", str(e))
    return HttpResponse('<script>alert("approved..check your email");window.location="/viewandverifycompany#abc"</script>')

@never_cache
def reject_company(request,id):
    login.objects.filter(id=id).update(usertype='reject')
    try:
        gmail = smtplib.SMTP('smtp.gmail.com', 587)
        gmail.ehlo()
        gmail.starttls()
        gmail.login(interview_email, interview_password)
    except Exception as e:
        print("Couldn't setup email!!" + str(e))
    msg = MIMEText("Interview Simulator  verified your account. Please Login for more details!!!")
    msg['Subject'] = 'Verification'
    msg['To'] = login.objects.filter(id=id)[0].username
    msg['From'] = interview_email
    try:
        gmail.send_message(msg)
    except Exception as e:
        print("COULDN'T SEND EMAIL", str(e))
    return HttpResponse('<script>alert("approved..check your email");window.location="/viewandverifycompany#abc"</script>')


@never_cache
def viewverifiedcompany(request):
    from django.db.models import Avg
    if request.session.get("lid", "") == "":
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "view  verified company"
    data = companys.objects.filter(LOGIN__usertype='company')
    for i in data:
        i.avg_rating = rating.objects.filter(COMPANY_id=i.id).aggregate(Avg('rating'))['rating__avg']
    return render(request,"admin/view verified company.html",{"data":data})

@never_cache
def review(request,id):
    if request.session.get("lid", "") == "":
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "View rating & Rating"
    obj = rating.objects.filter(COMPANY_id=id)
    return render(request,"admin/review.html",{"res":obj})



@never_cache
def view_candidate(request):
    if request.session.get("lid", "") == "":
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "view candidate"
    data= student.objects.filter()
    return render(request,"admin/candidate.html",{"data":data})


@never_cache
def viewcomplaint(request):
    if request.session.get("lid", "") == "":
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "view complaint"
    data=complaints.objects.all()
    return render(request,"admin/viewcomplaint.html",{"data":data})

@never_cache
def sendreply(request,id):
    if request.session["lid"] == "":
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "send reply"
    return render(request,"admin/sendreply.html",{"id":id})

@never_cache
def sendreplypost(request,id):

    repl=request.POST['textarea']
    d=datetime.datetime.now().strftime("%Y-%m-%d")
    complaints.objects.filter(id=id).update(reply=repl,replydate=d)
    return HttpResponse("<script>alert('replied');window.location='/viewcomplaint#abc'</script>")

@never_cache
def changepassword(request):
    if request.session["lid"] == "":
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "change password"
    return render(request, "admin/changepassword.html")

@never_cache
def changepasswordpost(request):
    crnt = request.POST['textfield']
    new = request.POST['textfield2']
    confirm = request.POST['textfield3']
    res=login.objects.filter(password=crnt,id=request.session['lid'])
    if res.exists():
        if new == confirm:
            login.objects.filter(id=request.session['lid']).update(password=new)
            return HttpResponse("<script>alert('Password changed');window.location='/'</script>")
        return HttpResponse("<script>alert('Password mismatch');window.location='/changepassword#abc'</script>")
    return HttpResponse("<script>alert('Password not found');window.location='/changepassword#abc'</script>")

@never_cache
def admin_add_qualification(request):
    if "lid" not in request.session:
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "add qualification"
    data = qualification.objects.filter(type="qualification")
    skills = qualification.objects.filter(type="skill")
    return render(request,"admin/qualification.html",{"qualifications":data,"skills":skills})
@never_cache
def admin_add_qualification_post(request):
    qualification_name = request.POST['textfield']
    obj = qualification()
    obj.qualification_skill = qualification_name
    obj.type = "qualification"
    obj.save()

    return HttpResponse("<script>alert('Added successfully');window.location='/admin_add_qualification#abc'</script>")
@never_cache
def admin_add_skill_post(request):
    skill_name = request.POST['skillname']
    obj = qualification()
    obj.qualification_skill = skill_name
    obj.type = "skill"
    obj.save()
    return HttpResponse("<script>alert('Added successfully');window.location='/admin_add_qualification#abc'</script>")
@never_cache
def remove_qualification(request,id):
    qualification.objects.filter(id=id).delete()
    return HttpResponse("<script>alert('Deleted successfully');window.location='/admin_add_qualification#abc'</script>")



################            company
@never_cache
def home(request):
    if request.session["lid"] == "":
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['count'] = 0
    
    # Fetch dynamic stats for dashboard
    try:
        from datetime import datetime
        
        # Get company from login ID
        company_obj = companys.objects.get(LOGIN_id=request.session["lid"])
        
        # Active Jobs - count vacancies for this company
        active_jobs = vacancy.objects.filter(COMPANY=company_obj).count()
        
        # Total Applications - count all candidates for this company's vacancies
        company_vacancies = vacancy.objects.filter(COMPANY=company_obj).values_list('id', flat=True)
        total_applications = candidate.objects.filter(VACANCY_id__in=company_vacancies).count()
        
        # Interviews Conducted - count completed exams
        interviews_conducted = candidate.objects.filter(
            VACANCY_id__in=company_vacancies,
            examstatus="completed"
        ).count()
        
        # Platform Rating - average rating for this company
        ratings = rating.objects.filter(COMPANY=company_obj)
        if ratings.exists():
            avg_rating = ratings.aggregate(Avg('rating'))['rating__avg']
            if avg_rating:
                platform_rating = round(float(avg_rating), 1)
            else:
                platform_rating = 0.0
        else:
            platform_rating = 0.0
        
        # Dashboard Stats
        active_vacancies = vacancy.objects.filter(COMPANY=company_obj).count()
        
        # Shortlisted Candidates - count candidates with "shortlist" in status
        shortlisted_candidates = candidate.objects.filter(
            VACANCY_id__in=company_vacancies,
            status__icontains="shortlist"
        ).count()
        
        # Interviews Today - count candidates scheduled for today
        today_date = datetime.now().strftime('%Y-%m-%d')
        interviews_today = candidate.objects.filter(
            VACANCY_id__in=company_vacancies,
            interview_date=today_date
        ).count()
        
        # Company Rating - average rating for display
        company_rating = platform_rating
        
        context = {
            'active_jobs': active_jobs,
            'total_applications': total_applications,
            'interviews_conducted': interviews_conducted,
            'platform_rating': platform_rating,
            'active_vacancies': active_vacancies,
            'shortlisted_candidates': shortlisted_candidates,
            'interviews_today': interviews_today,
            'company_rating': company_rating
        }
    except Exception as e:
        print(f"Error fetching dashboard stats: {e}")
        context = {
            'active_jobs': 0,
            'total_applications': 0,
            'interviews_conducted': 0,
            'platform_rating': 0.0,
            'active_vacancies': 0,
            'shortlisted_candidates': 0,
            'interviews_today': 0,
            'company_rating': 0.0
        }
    
    return render(request, "company/index.html", context)
@never_cache
def add_vacancy(request):
    if request.session["lid"] == "":
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "Add vacancy"
    return render(request,"company/add_vacancy.html")
@never_cache
def add_vacancy_post(request):
    job=request.POST['textfield']
    fl=request.POST['textfield2']
    Salary=request.POST['textfield4']
    job_description=request.POST['job_description']
    experience=request.POST['textfield6']
    cuttoff=request.POST['textfield7']


    obj=vacancy()
    obj.job_type=job
    obj.fulltime_parttime=fl
    obj.salary=Salary
    obj.description=job_description
    obj.experience=experience
    obj.cuttoff=cuttoff
    obj.COMPANY=companys.objects.get(LOGIN=request.session['lid'])
    obj.save()
    request.session['vid']=obj.id
    return HttpResponse("<script>alert('Added successfully');window.location='/add_vacancy#abc'</script>")
@never_cache
def view_vacancy(request):
    if request.session["lid"] == "":
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "view vacancy"
    res=vacancy.objects.filter(COMPANY__LOGIN=request.session['lid'])
    return render(request,"company/view_vaccancy.html",{"data":res})
@never_cache
def company_view_rating_review(request):
    if request.session["lid"] == "":
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "view vacancy"
    res=rating.objects.filter(COMPANY__LOGIN=request.session['lid'])
    return render(request,"company/view_review_and_rating.html",{"data":res})
@never_cache
def company_view_profile(request):
    if request.session["lid"] == "":
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "view profile"
    res=companys.objects.filter(LOGIN=request.session['lid'])
    return render(request,"company/view_profile.html",{"data":res})
@never_cache
def edit_vacancy(request,id):
    if request.session["lid"] == "":
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "Edit vacancy"
    data=vacancy.objects.get(id=id)
    return render(request,"company/edit_vacancy.html",{"data":data})
@never_cache
def edit_vacancy_post(request,id):
    job_type = request.POST['textfield']
    fl = request.POST['textfield2']
    Salary = request.POST['textfield4']
    experience = request.POST['textfield5']
    descr = request.POST['textfield6']
    cuttoff = request.POST['textfield7']

    vacancy.objects.filter(id=id).update(job_type=job_type,salary=Salary, description=descr,
                                         fulltime_parttime=fl,experience=experience,cuttoff=cuttoff)

    return HttpResponse("<script>alert('Edited successfully');window.location='/view_vacancy#abc'</script>")

def delete_vacancy(request,id):
    vacancy.objects.filter(id=id).delete()
    return  HttpResponse("<script>alert('deleted successfully');window.location='/view_vacancy#abc'</script>")


# =============== QUESTION MANAGEMENT ==============
@never_cache
def update_company_profile(request):
    if not request.session.get('lid'):
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    company = companys.objects.get(LOGIN=request.session['lid'])
    if request.method == 'POST':
        company.company_name = request.POST.get('name', company.company_name)
        company.email = request.POST.get('Email', company.email)
        company.phone = request.POST.get('phone', company.phone)
        company.place = request.POST.get('place', company.place)
        company.license_no = request.POST.get('LicenseNo', company.license_no)
        company.est_year = request.POST.get('Estd.Year', company.est_year)
        company.latitude = request.POST.get('Latitude', company.latitude)
        company.longitude = request.POST.get('Longitude', company.longitude)
        # Handle logo upload
        if 'photo' in request.FILES:
            logo_file = request.FILES['photo']
            fs = FileSystemStorage()
            filename = fs.save(logo_file.name, logo_file)
            company.logo = '/media/'+filename
        company.save()
        return HttpResponse("<script>alert('Profile updated successfully');window.location='/company_view_profile'</script>")
    context = {'company': company}
    return render(request, 'company/updateprofile.html', context)


@never_cache
def add_question(request,id):
    if request.session["lid"] == "":
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "ADD QUESTION"
    return render(request,"company/add-questions.html",{"id":id})
@never_cache
def add_question_post(request,id):
    questions = request.POST['textfield']
    option_1 = request.POST['textfield2']
    option_2 = request.POST['textfield3']
    option_3 = request.POST['textfield4']
    option_4 = request.POST['textfield5']
    answer = request.POST['RadioGroup1']
    data = question.objects.filter(question=questions, VACANCY_id=id)
    if data.exists():
        return HttpResponse('<script>alert("Already added");window.location="/add_question"</script>')
    else:
        if answer == 'A':
            ans = option_1
            print("ans",ans)
        elif answer == 'B':
            ans = option_2
            print("ans", ans)
        elif answer == 'C':
            ans = option_3
            print("ans", ans)
        elif answer == 'D':
            ans = option_4
            print("ans", ans)

        obj = question()
        obj.answers = questions
        obj.option1 = option_1
        obj.option2 = option_2
        obj.option3 = option_3
        obj.option4 = option_4
        obj.answers = ans
        obj.VACANCY_id = id
        obj.question = questions
        obj.save()

        # id = request.session['aid']
        # aid = id
        return HttpResponse("<script>alert('Success');window.location='/add_question/"+str(id)+"#abc'</script>")
@never_cache
def view_questions(request,id):
    if request.session["lid"] == "":
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "view questions"
    data=question.objects.filter(VACANCY_id=id)
    request.session['vid']=id
    return render(request,"company/view_questions.html",{"data":data})

@never_cache
def edit_questions(request,id):
    if request.session["lid"] == "":
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "Edit Question"
    data=question.objects.get(id=id)
    return render(request,"company/edit_question.html",{"data":data})
@never_cache
def edit_questions_post(request,id):
    questions = request.POST['textarea']
    Option_A = request.POST['textfield']
    Option_B = request.POST['textfield2']
    Option_C = request.POST['textfield3']
    Option_D = request.POST['textfield4']
    answer = request.POST['select']

    question.objects.filter(id=id).update(question=questions,option1=Option_A,option2=Option_B,option3=Option_C,option4=Option_D,answers=answer)
    return HttpResponse("<script>alert('edited successfully');window.location='/home'</script>")

@never_cache
def delete_questions(request,id):
    question.objects.filter(id=id).delete()
    vid=request.session['vid']
    return HttpResponse("<script>alert('Deleted successfully');window.location='/view_questions/"+vid+"'</script>")

@never_cache
def add_qualification(request,id):
    if request.session["lid"] == "":
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "ADD QUALIFICATION"
    data1 = qualification.objects.filter()
    for i in data1:
        print("qualification",i.id)
        data = vaccancy_qualification.objects.filter(VACANCY_id=id,QUALIFICATION_id=i.id)
        if data.exists():
            i.status = "added"
            i.vid = data[0].id
        else:
            i.status = "not added"
        print("status",i.status)
    request.session['vid']=id
    return render(request,"company/add_qualification.html",{"id":id,"data":data1})
@never_cache
def add_qualification_form(request,qualification_id,vacancy_id):
    # qualification_name = qualification.objects.get(id=qualification_id).qualification
    obj = vaccancy_qualification()
    obj.QUALIFICATION_id = qualification_id
    obj.VACANCY_id = vacancy_id
    obj.save()
    return HttpResponse("<script>alert('Added successfully');window.location='/add_qualification/"+str(vacancy_id)+"#abc'</script>")
@never_cache
def remove_qualification_(request,id):
    vaccancy_qualification.objects.filter(id=id).delete()
    vid=str(request.session['vid'])
    return HttpResponse("<script>alert('Deleted successfully');window.location='/add_qualification/"+vid+"#abc'</script>")

@never_cache
def company_change_password(request):
    if request.session["lid"] == "":
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "CHANGE PASSWORD"
    return render(request,"company/change_password.html")
@never_cache
def company_change_password_post(request):
    current_password = request.POST['current_password']
    new_password = request.POST['new_password']
    confirm_password = request.POST['confirm_password']
    data = login.objects.filter(password=current_password,id=request.session['lid'])
    if data.exists():
        if new_password == confirm_password:
            login.objects.filter(id=request.session['lid']).update(password=confirm_password)
            return HttpResponse("<script>alert('updated');window.location='/'</script>")
        else:
            return HttpResponse("<script>alert('Not updated');window.location='/company_change_password#abc'</script>")
    else:
        return HttpResponse("<script>alert('Not found');window.location='/company_change_password#abc'</script>")
@never_cache
def schedule_test(request, id):
    if "lid" not in request.session:
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "SCHEDULE TEST"
    return render(request, "company/schedule_test.html", {"id": id})
@never_cache
def schedule_test_post(request, id):
    from datetime import datetime
    exam_date = request.POST['textfield']
    exam_time = request.POST['textfield2']
    exam_timet = request.POST['textfield3']
    candidate.objects.filter(id=id).update(exam_date=exam_date, exam_ftime=exam_time, exam_ttime=exam_timet,
                                           status="shortlisted")
    id = candidate.objects.filter(id=id)[0].VACANCY_id
    request.session['n'] = candidate.objects.filter(VACANCY=id, status="pending").count()

    return HttpResponse("<script>alert('Test Scheduled');window.location='/view_applied_candidate/" + str(
        id) + "#abc'</script>")
@never_cache
def view_schedule_test(request, id):
    if "lid" not in request.session:
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "VIEW SCHEDULE TEST"
    data = candidate.objects.filter(id=id)
    return render(request, "company/view_scheduletest.html", {"data": data})


            ###################################################################3
@never_cache
def candidate_view_company(request):
    if "lid" not in request.session:
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = ""
    data = vacancy.objects.filter(COMPANY__LOGIN__usertype='company')

    for i in data:
        i.avg_rating = rating.objects.filter(COMPANY=i.COMPANY.id).aggregate(Avg('rating'))['rating__avg']
        i.vaccancy_qualification = vaccancy_qualification.objects.filter(VACANCY_id=i.id)
    return render(request, "candidate/view_company.html", {"data": data})

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

# NumpyEncoder for JSON serialization of numpy types
import numpy as np
class NumpyEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        return super(NumpyEncoder, self).default(obj)

def get_requirements(request, vacancy_id):
    if "lid" not in request.session:
        return JsonResponse({'success': False, 'error': 'Session expired'})

    try:
        # Get all qualifications for this vacancy
        qualifications = vaccancy_qualification.objects.filter(VACANCY_id=vacancy_id)

        # Prepare the data
        requirements_data = []
        for qual in qualifications:
            requirements_data.append({
                'qualification_skill': qual.QUALIFICATION.qualification_skill,
                'type': qual.QUALIFICATION.type
            })
        print("requirements_data", requirements_data)

        return JsonResponse({
            'success': True,
            'requirements': requirements_data,
            'count': len(requirements_data)
        })

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})
@never_cache
def candidate_view_vaccancy(request, id):
    if "lid" not in request.session:
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "VIEW VACCANCY"
    data = vacancy.objects.filter(COLLEGE_id=id)
    return render(request, "candidate/view_vaccancy.html", {"data": data})
@never_cache
def upload_resume(request, id):
    if "lid" not in request.session:
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "UPLOAD RESUME"

    # Get vacancy and its requirements
    try:
        vacancy_obj = vacancy.objects.get(id=id)
        requirements = vaccancy_qualification.objects.filter(VACANCY_id=id)
        req_list = [req.QUALIFICATION.qualification_skill for req in requirements]

        context = {
            "id": id,
            "vacancy": vacancy_obj,
            "requirements": requirements,
            "req_list": req_list
        }
        return render(request, "candidate/upload_resume.html", context)
    except Exception as e:
        print(f"Error in upload_resume: {e}")
        return render(request, "candidate/upload_resume.html", {"id": id})


def normalize_text(text):
    """Normalize text for flexible matching:
    - Convert to lowercase
    - Remove extra spaces, punctuation, and numbers
    - Keep only alphanumeric characters and spaces
    """
    text = text.lower().strip()
    # Remove punctuation, special chars, and numbers; keep only letters and spaces
    text = re.sub(r'[^a-z\s]', '', text)
    # Remove multiple spaces
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def extract_text_from_pdf(pdf_file):
    """Extract text from uploaded PDF file.

    Args:
        pdf_file: Django UploadedFile object

    Returns:
        str: Extracted text from PDF
    """
    try:
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text()
        return normalize_text(text)
    except Exception as e:
        print(f"Error extracting PDF text: {e}")
        return ""


def check_requirement_match(resume_text, requirements_list):
    """Check if resume contains required skills/qualifications with flexible matching.
    Handles variations like: 'Master of Computer Application' vs 'masterofcomputerapplication(2016–2019)'
    Returns: (match_count, total_requirements, matched_items, unmatched_items)
    """
    matched = []
    unmatched = []

    for req in requirements_list:
        req_normalized = normalize_text(req)

        # Skip empty requirements
        if not req_normalized:
            continue

        # Check if normalized requirement text exists in resume
        # Split requirement into words and check if all words appear in sequence or nearby
        req_words = req_normalized.split()

        # Try to find all requirement words in the resume
        found_all_words = all(word in resume_text for word in req_words)

        if found_all_words:
            matched.append(req)
        else:
            unmatched.append(req)

    return len(matched), len(requirements_list), matched, unmatched
@never_cache
def upload_resume_post(request, id):
    if "lid" not in request.session:
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")

    resume = request.FILES['fileField']
    fs = FileSystemStorage()
    filename = fs.save(resume.name, resume)
    path = fs.url(filename)

    # Already applied check
    if candidate.objects.filter(
        VACANCY_id=id,
        STUDENT=student.objects.get(LOGIN=request.session['lid'])
    ).exists():
        return HttpResponse(
            "<script>alert('You already applied for this job');window.location='/candidate_view_company#abc'</script>"
        )

    # Extract resume text
    resume_text = extract_text_from_pdf(resume)

    # Get requirements
    req_objs = vaccancy_qualification.objects.filter(VACANCY_id=id)
    req_list = [r.QUALIFICATION.qualification_skill for r in req_objs]

    matched_count, total_reqs, matched, unmatched = check_requirement_match(resume_text, req_list)
    match_percentage = (matched_count / total_reqs * 100) if total_reqs > 0 else 0

    # Vacancy threshold
    vacancy_obj = vacancy.objects.get(id=id)
    # min_percentage = vacancy_obj.minimum_match_percentage

    # # # ❌ Reject if below percentage
    # if match_percentage < min_percentage:
    #     return HttpResponse(
    #         f"<script>alert('Profile match is {match_percentage:.1f}%. "
    #         f"Minimum required is {min_percentage}%. Improve your resume and try again.');"
    #         f"window.location='/view_applied_list#abc'</script>"
    #     )

    # Save application
    obj = candidate()
    obj.STUDENT = student.objects.get(LOGIN=request.session['lid'])
    obj.VACANCY = vacancy_obj
    obj.resume = path
    obj.ranking = match_percentage

    obj.status = "applied"
    obj.apply_date = datetime.date.today()
    obj.apply_time = datetime.datetime.now().strftime("%H:%M:%S")

    obj.exam_date = "pending"
    obj.exam_time = "pending"
    obj.interview_date = "pending"
    obj.interview_time = "pending"
    obj.link = "pending"
    obj.no_of_unknown_person = "0"          #   changed from "pending" to "0
    obj.multiple_person = "0"               #   changed from "pending" to "0

    obj.save()

    matched_str = ", ".join(matched) if matched else "None"
    unmatched_str = ", ".join(unmatched) if unmatched else "None"

    return HttpResponse(
        f"<script>alert('Applied Successfully!\\n\\n"
        f"Matched Skills: {matched_str}\\n"
        f"Missing Skills: {unmatched_str}\\n"
        f"Profile Match: {match_percentage:.1f}%');"
        f"window.location='/view_applied_list#abc'</script>"
    )
@never_cache
def view_applied_list(request):
    if "lid" not in request.session:
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "VIEW APPLIED LIST"
    data = candidate.objects.filter(STUDENT__LOGIN=request.session['lid'])
    for i in data:
        print(i.exam_ftime, i.exam_ttime)
    return render(request, "candidate/view_applied_list.html", {"data": data})

@never_cache
def candidate_profile(request):
    if "lid" not in request.session:
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "VIEW PROFILE"
    data = student.objects.filter(LOGIN=request.session['lid'])
    return render(request, "candidate/view_profile.html", {"data": data})

# def view_shortlisted_list(request):
#     if "lid" not in request.session:
#         return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
#     request.session['head'] = "VIEW SHORTLISTED LIST"
#     data = candidate.objects.filter(STUDENT__LOGIN=request.session['lid'],status__in=['shortlisted','updated'])
#     return render(request,"candidate/view_shortlisted_list.html",{"data":data})

@never_cache
def view_selected_list(request):
    if "lid" not in request.session:
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "VIEW SELECTED LIST"
    data = candidate.objects.filter(STUDENT__LOGIN=request.session['lid'], status="selected")
    return render(request, "candidate/view_selected_list.html", {"data": data})
@never_cache
def candidate_change_password(request):
    if "lid" not in request.session:
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "CHANGE PASSWORD"
    return render(request, "candidate/change_password.html")
@never_cache
def candidate_change_password_post(request):
    current_password = request.POST['textfield']
    new_password = request.POST['textfield2']
    confirm_password = request.POST['textfield3']
    data = login.objects.filter(username=current_password, id=request.session['lid'])
    if data.exists():
        if new_password == confirm_password:
            login.objects.filter(id=request.session['lid']).update(password=confirm_password)
            return HttpResponse("<script>alert('updated');window.location='/'</script>")
        else:
            return HttpResponse(
                "<script>alert('Not updated');window.location='/candidate_change_password#abc'</script>")
    else:
        return HttpResponse("<script>alert('Not found');window.location='/candidate_change_password#abc'</script>")
@never_cache
def send_complaint(request):
    if "lid" not in request.session:
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "SEND COMPLAINT"
    return render(request, "candidate/send_complaint.html")
@never_cache
def send_complaint_post(request):
    import datetime
    complaint = request.POST['textarea']
    obj = complaints()
    obj.complaint_des = complaint
    obj.date = datetime.datetime.now().date()
    obj.reply_date = "pending"
    obj.reply = "pending"
    obj.STUDENT = student.objects.get(LOGIN=request.session['lid'])
    obj.save()
    return HttpResponse("<script>alert('Success');window.location='/view_reply#abc'</script>")
@never_cache
def view_reply(request):
    if "lid" not in request.session:
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "VIEW REPLY"
    data = complaints.objects.filter(STUDENT__LOGIN=request.session['lid'])
    return render(request, "candidate/view_reply.html", {"data": data})
@never_cache
def send_rating_review(request, id):
    if "lid" not in request.session:
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "SEND RATING"
    return render(request, "candidate/send_rating.html", {"id": id})
@never_cache
def send_rating_review_post(request, id):
    import datetime
    ratings = request.POST['star']
    reviews = request.POST['review']
    data = rating.objects.filter(rating=ratings, STUDENT__LOGIN=request.session['lid'])
    if data.exists():
        rating.objects.filter(STUDENT__LOGIN=request.session['lid']).update(rating=ratings,
                                                                            date=datetime.datetime.now().date())
    else:
        obj = rating()
        obj.rating = ratings
        obj.review = reviews
        obj.date = datetime.datetime.now().date()
        obj.COLLEGE_id = id
        obj.STUDENT = student.objects.get(LOGIN=request.session['lid'])
        obj.save()
        return HttpResponse("<script>alert('Success');window.location='/view_selected_list#abc'</script>")


@never_cache
def view_applied_candidate(request, id):
    """View all candidates who applied for a specific vacancy and auto-select qualified ones"""

    # Session validation
    if "lid" not in request.session:
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")

    request.session['head'] = "VIEW APPLIED CANDIDATE"

    # Get all candidates for this vacancy, ordered by ranking
    applied_candidates = candidate.objects.filter(VACANCY_id=id).order_by('-ranking')

    # Process each candidate
    for candidate_obj in applied_candidates:
        # Check if candidate meets cutoff marks
        if int(candidate_obj.total_mark) >= int(candidate_obj.VACANCY.cuttoff):
            candidate_obj.status = "selected"
            candidate_obj.save()

            # Send email notification to selected candidate
            if candidate_obj.status == "selected":
                send_selection_email(candidate_obj)

    return render(request, "company/view_applied_candidate.html", {"data": applied_candidates})


def send_selection_email(candidate_obj):
    """Send selection email notification to candidate"""

    try:
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        import smtplib

        # Email configuration (move these to settings.py)
        sender_email = interview_email  # Configure in settings
        app_password = interview_password  # App Password from Google
        receiver_email = candidate_obj.STUDENT.email

        # Setup SMTP server
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(sender_email, app_password)

        # Create email message
        msg = MIMEMultipart("alternative")
        msg["From"] = sender_email
        msg["To"] = receiver_email
        msg["Subject"] = "Interview Result - Selection Status"

        # HTML email content
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
        </head>
        <body style="margin: 0; padding: 0; font-family: Arial, sans-serif; background-color: #f4f4f4;">
            <table align="center" border="0" cellpadding="0" cellspacing="0" width="100%" style="max-width: 600px; background-color: #ffffff; margin-top: 20px; margin-bottom: 20px; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                <!-- Header -->
                <tr>
                    <td style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px 20px; text-align: center;">
                        <h1 style="color: #ffffff; margin: 0; font-size: 28px;">🎉 Interview Stimulator</h1>
                        <p style="color: #e0e0e0; margin: 10px 0 0 0; font-size: 16px;">Your Interview Results Are Here!</p>
                    </td>
                </tr>

                <!-- Body -->
                <tr>
                    <td style="padding: 30px 25px;">
                        <h2 style="color: #333333; margin-top: 0;">Hello {candidate_obj.STUDENT.first_name},</h2>

                        <p style="color: #555555; line-height: 1.6; font-size: 16px;">
                            Thank you for completing the interview process with us. We appreciate your time and effort.
                        </p>

                        <p style="color: #555555; line-height: 1.6; font-size: 16px;">
                            After careful evaluation of your performance, here is your result:
                        </p>

                        <!-- Result Badge -->
                        <div style="text-align: center; margin: 30px 0;">
                            <div style="background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%); 
                                        color: white; 
                                        padding: 15px 30px; 
                                        border-radius: 50px; 
                                        display: inline-block;
                                        font-size: 24px;
                                        font-weight: bold;
                                        box-shadow: 0 2px 10px rgba(76, 175, 80, 0.3);">
                                ✅ SELECTED
                            </div>
                        </div>

                        <!-- Candidate Details -->
                        <div style="background-color: #f8f9fa; padding: 15px 20px; border-radius: 8px; margin: 20px 0;">
                            <h3 style="color: #333333; margin-top: 0;">Application Summary:</h3>
                            <table style="width: 100%; border-collapse: collapse;">
                                <tr>
                                    <td style="padding: 8px 0; color: #666666;">Total Score:</td>
                                    <td style="padding: 8px 0; color: #333333; font-weight: bold;">{candidate_obj.total_mark} marks</td>
                                </tr>
                                <tr>
                                    <td style="padding: 8px 0; color: #666666;">Cutoff Marks:</td>
                                    <td style="padding: 8px 0; color: #333333; font-weight: bold;">{candidate_obj.VACANCY.cuttoff} marks</td>
                                </tr>
                                <tr>
                                    <td style="padding: 8px 0; color: #666666;">Application Status:</td>
                                    <td style="padding: 8px 0; color: #4CAF50; font-weight: bold;">{candidate_obj.status.upper()}</td>
                                </tr>
                            </table>
                        </div>

                        <p style="color: #555555; line-height: 1.6; font-size: 16px;">
                            <strong>Next Steps:</strong><br>
                            Our HR team will contact you shortly with further instructions regarding the onboarding process.
                            Please keep an eye on your email for additional details.
                        </p>

                        <div style="background-color: #e8f5e9; padding: 15px; border-left: 4px solid #4CAF50; border-radius: 4px; margin: 20px 0;">
                            <p style="margin: 0; color: #2e7d32; font-size: 14px;">
                                📌 <strong>Note:</strong> This is an automated email. Please do not reply directly to this message.
                            </p>
                        </div>
                    </td>
                </tr>

                <!-- Footer -->
                <tr>
                    <td style="background-color: #f8f9fa; padding: 20px; text-align: center; border-top: 1px solid #e0e0e0;">
                        <p style="color: #999999; margin: 0; font-size: 12px;">
                            © 2024 Interview Stimulator System. All rights reserved.<br>
                            This is an automated notification from the Interview Stimulator platform.
                        </p>
                    </td>
                </tr>
            </table>
        </body>
        </html>
        """

        # Attach HTML content
        msg.attach(MIMEText(html_content, "html"))

        # Send email
        server.send_message(msg)
        server.quit()

        print(f"✅ Selection email sent successfully to {receiver_email}")
        return True

    except smtplib.SMTPAuthenticationError:
        print("❌ Email authentication failed. Check your Gmail credentials and App Password.")
    except smtplib.SMTPException as e:
        print(f"❌ SMTP error occurred: {e}")
    except Exception as e:
        print(f"❌ Unexpected error sending email to {candidate_obj.STUDENT.email}: {e}")

    return False

@never_cache
def schedule_interview(request,id):
    if "lid" not in request.session:
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "SCHEDULE INTERVIEW"
    return render(request,"company/schedule_interview.html",{"id":id})


@never_cache
def schedule_interview_post(request, id):
    """Schedule interview for a candidate and send email notification"""

    # Session validation
    if "lid" not in request.session:
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")

    # Get form data
    interview_date = request.POST.get('textfield', '')
    interview_time = request.POST.get('textfield2', '')
    link = request.POST.get('textfield3', '')

    # Validate required fields
    if not all([interview_date, interview_time, link]):
        return HttpResponse("<script>alert('Please fill all interview details');window.history.back();</script>")

    # Get candidate object
    try:
        candidate_obj = candidate.objects.get(id=id)
    except candidate.DoesNotExist:
        return HttpResponse(
            "<script>alert('Candidate not found');window.location='/view_applied_candidate/');</script>")

    # Update interview details
    candidate_obj.interview_date = interview_date
    candidate_obj.interview_time = interview_time
    candidate_obj.link = link
    candidate_obj.status = "interview_scheduled"
    candidate_obj.save()

    # Send interview notification email
    email_sent = send_interview_email(candidate_obj, interview_date, interview_time, link)

    # Get vacancy ID for redirect
    vacancy_id = candidate_obj.VACANCY_id

    # Prepare response message
    if email_sent:
        message = "Interview Scheduled Successfully & Email Notification Sent!"
    else:
        message = "Interview Scheduled but Email notification failed. Please check email configuration."

    return HttpResponse(
        f"<script>alert('{message}');window.location='/view_applied_candidate/{vacancy_id}#abc'</script>")


def send_interview_email(candidate_obj, interview_date, interview_time, interview_link):
    """Send interview schedule email to candidate"""

    try:
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        import smtplib
        from datetime import datetime

        # Email configuration (Move these to settings.py)
        sender_email = interview_email  # Configure in your settings
        app_password = interview_password  # App Password from Google

        receiver_email = candidate_obj.STUDENT.email
        student_name = f"{candidate_obj.STUDENT.first_name} {candidate_obj.STUDENT.last_name}"

        # Format date and time for better display
        try:
            formatted_date = datetime.strptime(interview_date, '%Y-%m-%d').strftime('%B %d, %Y')
        except:
            formatted_date = interview_date

        try:
            formatted_time = datetime.strptime(interview_time, '%H:%M').strftime('%I:%M %p')
        except:
            formatted_time = interview_time

        # Setup SMTP server
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(sender_email, app_password)

        # Create email message
        msg = MIMEMultipart("alternative")
        msg["From"] = sender_email
        msg["To"] = receiver_email
        msg["Subject"] = f"📅 Interview Scheduled - {candidate_obj.VACANCY.job_type} Position"

        # HTML email content
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                @media only screen and (max-width: 600px) {{
                    .container {{ width: 100% !important; }}
                    .content {{ padding: 15px !important; }}
                }}
            </style>
        </head>
        <body style="margin: 0; padding: 0; font-family: 'Segoe UI', Arial, sans-serif; background-color: #f4f7fb; line-height: 1.6;">
            <table align="center" border="0" cellpadding="0" cellspacing="0" width="100%" style="max-width: 600px; background-color: #ffffff; margin: 20px auto; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 12px rgba(0,0,0,0.1);">

                <!-- Header with Gradient -->
                <tr>
                    <td style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 35px 25px; text-align: center;">
                        <div style="font-size: 48px; margin-bottom: 10px;">🎯</div>
                        <h1 style="color: #ffffff; margin: 0; font-size: 28px; font-weight: 600;">Interview Schedule</h1>
                        <p style="color: #e0e0e0; margin: 10px 0 0 0; font-size: 16px;">Your interview has been scheduled</p>
                    </td>
                </tr>

                <!-- Main Content -->
                <tr>
                    <td style="padding: 35px 30px; background-color: #ffffff;">
                        <!-- Greeting -->
                        <h2 style="color: #2d3748; margin-top: 0; font-size: 24px;">Hello {student_name},</h2>

                        <p style="color: #4a5568; font-size: 16px; margin-bottom: 25px;">
                            Great news! Your application for the <strong style="color: #667eea;">{candidate_obj.VACANCY.job_type}</strong> position has progressed to the interview stage.
                            Please find your interview details below:
                        </p>

                        <!-- Interview Details Card -->
                        <div style="background: linear-gradient(135deg, #f8fafc 0%, #edf2f7 100%); border-radius: 12px; padding: 25px; margin: 25px 0; border-left: 4px solid #667eea;">
                            <h3 style="color: #2d3748; margin-top: 0; margin-bottom: 20px; font-size: 18px;">📋 Interview Details</h3>

                            <table style="width: 100%; border-collapse: collapse;">
                                <tr>
                                    <td style="padding: 12px 0; border-bottom: 1px solid #cbd5e0;">
                                        <span style="font-size: 20px;">📅</span>
                                        <strong style="color: #4a5568; margin-left: 10px;">Date:</strong>
                                    </td>
                                    <td style="padding: 12px 0; border-bottom: 1px solid #cbd5e0; color: #2d3748;">
                                        {formatted_date}
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding: 12px 0; border-bottom: 1px solid #cbd5e0;">
                                        <span style="font-size: 20px;">⏰</span>
                                        <strong style="color: #4a5568; margin-left: 10px;">Time:</strong>
                                    </td>
                                    <td style="padding: 12px 0; border-bottom: 1px solid #cbd5e0; color: #2d3748;">
                                        {formatted_time}
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding: 12px 0; border-bottom: 1px solid #cbd5e0;">
                                        <span style="font-size: 20px;">💻</span>
                                        <strong style="color: #4a5568; margin-left: 10px;">Position:</strong>
                                    </td>
                                    <td style="padding: 12px 0; border-bottom: 1px solid #cbd5e0; color: #2d3748;">
                                        {candidate_obj.VACANCY.job_type}
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding: 12px 0;">
                                        <span style="font-size: 20px;">🏢</span>
                                        <strong style="color: #4a5568; margin-left: 10px;">Company:</strong>
                                    </td>
                                    <td style="padding: 12px 0; color: #2d3748;">
                                        {candidate_obj.VACANCY.COMPANY.company_name if hasattr(candidate_obj.VACANCY.COMPANY, 'company_name') else 'Our Organization'}
                                    </td>
                                </tr>
                            </table>
                        </div>

                        <!-- Meeting Link -->
                        <div style="background-color: #e8f4fd; border-radius: 8px; padding: 20px; margin: 25px 0; text-align: center;">
                            <span style="font-size: 24px;">🔗</span>
                            <h3 style="color: #2d3748; margin: 10px 0; font-size: 16px;">Interview Link</h3>
                            <a href="{interview_link}" 
                               style="display: inline-block; 
                                      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                                      color: white; 
                                      padding: 12px 30px; 
                                      text-decoration: none; 
                                      border-radius: 6px;
                                      font-weight: 600;
                                      margin-top: 10px;">
                                Join Interview
                            </a>
                            <p style="color: #718096; font-size: 14px; margin-top: 15px; margin-bottom: 0;">
                                Click the button above to join your interview at the scheduled time
                            </p>
                        </div>

                        <!-- Important Instructions -->
                        <div style="background-color: #fff9e6; border-left: 4px solid #ffc107; padding: 20px; margin: 20px 0; border-radius: 8px;">
                            <h3 style="color: #2d3748; margin-top: 0; font-size: 16px;">📌 Important Instructions:</h3>
                            <ul style="color: #4a5568; margin: 10px 0 0 0; padding-left: 20px;">
                                <li style="margin-bottom: 8px;">Join the interview 5-10 minutes before the scheduled time</li>
                                <li style="margin-bottom: 8px;">Ensure you have a stable internet connection</li>
                                <li style="margin-bottom: 8px;">Test your camera and microphone beforehand</li>
                                <li style="margin-bottom: 8px;">Keep your resume and necessary documents ready</li>
                                <li style="margin-bottom: 8px;">Find a quiet, well-lit space for the interview</li>
                            </ul>
                        </div>

                        <!-- Preparation Tips -->
                        <div style="background: linear-gradient(135deg, #fef5e7 0%, #fffaf0 100%); border-radius: 8px; padding: 20px; margin: 20px 0;">
                            <h3 style="color: #2d3748; margin-top: 0; font-size: 16px;">💡 Preparation Tips:</h3>
                            <p style="color: #4a5568; margin: 0;">
                                • Research about the company and role<br>
                                • Prepare answers for common interview questions<br>
                                • Dress professionally for the interview<br>
                                • Have your questions ready to ask the interviewer
                            </p>
                        </div>

                        <!-- Contact Information -->
                        <div style="background-color: #f8fafc; border-radius: 8px; padding: 15px; margin: 25px 0 0 0; text-align: center;">
                            <p style="color: #718096; font-size: 14px; margin: 0;">
                                <strong>Need help?</strong> Contact our support team at 
                                <a href="mailto:support@interviewstimulator.com" style="color: #667eea; text-decoration: none;">support@interviewstimulator.com</a>
                            </p>
                        </div>

                    </td>
                </tr>

                <!-- Footer -->
                <tr>
                    <td style="background-color: #2d3748; padding: 25px; text-align: center;">
                        <p style="color: #cbd5e0; margin: 0 0 10px 0; font-size: 13px;">
                            This is an automated email from Interview Stimulator System
                        </p>
                        <p style="color: #a0aec0; margin: 0; font-size: 12px;">
                            © 2024 Interview Stimulator. All rights reserved.
                        </p>
                        <p style="color: #a0aec0; margin: 10px 0 0 0; font-size: 11px;">
                            Please do not reply to this email. This is an automated notification.
                        </p>
                    </td>
                </tr>

            </table>
        </body>
        </html>
        """

        # Plain text version for email clients that don't support HTML
        text_content = f"""
        INTERVIEW SCHEDULED

        Hello {student_name},

        Your interview for the {candidate_obj.VACANCY.job_type} position has been scheduled.

        Interview Details:
        ---------------
        Date: {formatted_date}
        Time: {formatted_time}
        Position: {candidate_obj.VACANCY.job_type}

        Interview Link: {interview_link}

        Important Instructions:
        - Join 5-10 minutes before the scheduled time
        - Ensure stable internet connection
        - Test your camera and microphone
        - Keep your resume and documents ready
        - Find a quiet, well-lit space

        Preparation Tips:
        - Research about the company and role
        - Prepare for common interview questions
        - Dress professionally
        - Have your questions ready

        Need help? Contact: support@interviewstimulator.com

        This is an automated email from Interview Stimulator System.
        """

        # Attach both versions
        msg.attach(MIMEText(text_content, "plain"))
        msg.attach(MIMEText(html_content, "html"))

        # Send email
        server.send_message(msg)
        server.quit()

        print(f"✅ Interview email sent successfully to {receiver_email}")
        return True

    except smtplib.SMTPAuthenticationError:
        print("❌ Email authentication failed. Check your Gmail credentials and App Password.")
    except smtplib.SMTPException as e:
        print(f"❌ SMTP error occurred: {e}")
    except Exception as e:
        print(f"❌ Unexpected error sending email to {candidate_obj.STUDENT.email}: {e}")

    return False

@never_cache
def select_candidate(request,id):
    candidate.objects.filter(id=id).update(status='Finalised')
    id =  str(candidate.objects.filter(id=id)[0].VACANCY_id)
    return HttpResponse("<script>alert('Candidate Selected..');window.location='/view_applied_candidate/"+id+"#abc'</script>")

# ------- ATTEND EXAM --------
@never_cache
def view_shortlisted_list(request):
    if "lid" not in request.session:
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "VIEW SHORTLISTED LIST"

    data = candidate.objects.filter(STUDENT__LOGIN=request.session['lid'], status__in=['shortlisted', 'updated'])
    import datetime
    current_date = datetime.datetime.now().strftime("%Y-%m-%d")
    current_time = datetime.datetime.now().strftime("%H-%M")

    print("current_date", current_date)
    print("current_time", current_time)

    data1 = candidate.objects.filter(interview_date=current_date, interview_time=current_time,
                                     STUDENT__LOGIN=request.session['lid'])
    return render(request, "candidate/view_shortlisted_list.html", {"data": data, "data1": data1})

# --  exam attending --
@never_cache
def view_exam_date(request, id):
    if "lid" not in request.session:
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")
    request.session['head'] = "VIEW EXAM DATE"
    request.session['candidate_id'] = id
    import datetime
    current_date = datetime.datetime.now().strftime("%Y-%m-%d")
    current_time_24 = datetime.datetime.now().strftime("%H:%M")
    current_time_12 = datetime.datetime.strptime(current_time_24, "%H:%M").strftime("%I:%M")

    print("current_dateeeeeeeeeee", current_date)
    print("current_time_12222222222", current_time_12)
    data = candidate.objects.get(id=id)
    data1 = candidate.objects.filter(exam_date=current_date)
    request.session['count'] = 0
    return render(request, "candidate/view_exam_date.html",
                  {"data": data, "data1": data1, "current_date": current_date})


import json
from django.http import JsonResponse, HttpResponse
from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_exempt
import json


@csrf_exempt
def view_sample_question(request, id):
    request.session['cand_id']=id
    # Check if it's an AJAX request (Django <3.2 compatibility)
    is_ajax = request.META.get('HTTP_X_REQUESTED_WITH') == 'XMLHttpRequest'
    print('is_ajax:', is_ajax)

    try:
        # Validate session data
        # Get candidate data
        data = candidate.objects.filter(id=request.session['cand_id'])
        if not data.exists():
            if is_ajax:
                return JsonResponse({'error': 'Candidate not found'}, status=404)
            return HttpResponse("Candidate not found", status=404)

        candidate_data = data[0]

        # Prevent re-entry only if the exam is marked completed or the student has answer records for every vacancy question
        vacancy_questions = question.objects.filter(VACANCY=candidate_data.VACANCY)
        total_vacancy_qs = vacancy_questions.count()
        question_ids = vacancy_questions.values_list('id', flat=True)
        existing_results = test_results.objects.filter(
            STUDENT=candidate_data.STUDENT,
            QUESTION_id__in=question_ids
        )
        # block if candidate status says completed or they already answered all questions
        already_done = (
            candidate_data.examstatus == 'completed' or
            (total_vacancy_qs > 0 and existing_results.count() >= total_vacancy_qs)
        )
        if already_done:
            error_msg = "You have already attended this exam. Multiple attempts are not allowed."
            if is_ajax:
                return JsonResponse({'error': error_msg, 'exam_already_attended': True}, status=403)
            return HttpResponse(f"<script>alert('{error_msg}');window.location='/student_home';</script>")

        print(candidate_data, "CD")
        # Get answer sheet for violation counts
        # from .models import answer_sheet
        try:
            ans_sheet = candidate.objects.get(id=request.session['cand_id'])
        except candidate.DoesNotExist:
            # Create answer sheet if it doesn't exist
            ans_sheet = candidate.objects.create(
                id=request.session['cand_id'],
                total_mark='0',
                examstatus='ongoing',
                no_of_unknown_person='0',
                multiple_person='0'
            )

        # Check for exam blocking conditions. Safely parse numeric counters;
        # fields may contain non-numeric values or strings.
        def _safe_int(v, default=0):
            """Safely convert a value to integer, handling CharField storage"""
            if v is None or v == '':
                return default
            try:
                # Handle both int and string types
                val = int(str(v).strip())
                return max(0, val)  # Ensure non-negative
            except (ValueError, TypeError, AttributeError) as e:
                print(f"Warning: Could not parse {v} as integer: {e}")
                return default

        # Extract violation counts with safe parsing
        # Get fresh violation counts from answer_sheet
        no_unknown = _safe_int(ans_sheet.no_of_unknown_person, 0)
        multiple_persons = _safe_int(ans_sheet.multiple_person, 0)

        # Validate counts are non-negative
        if no_unknown < 0:
            no_unknown = 0
            ans_sheet.no_of_unknown_person = 0
            ans_sheet.save()
        if multiple_persons < 0:
            multiple_persons = 0
            ans_sheet.multiple_person = 0
            ans_sheet.save()

        # Count face mismatch violations from database
        try:
            from .models import ProctoringViolation
            face_mismatch_count = ProctoringViolation.objects.filter(
                CANDIDATE=candidate_data,
                violation_type='face_mismatch'
            ).count()
        except Exception as e:
            print(f"Warning: Could not count face mismatch violations: {e}")
            face_mismatch_count = 0

        print(
            f"📊 Exam blocking check - No Face: {no_unknown}, Multiple Faces: {multiple_persons}, Face Mismatch: {face_mismatch_count}")

        # BLOCK EXAM CONDITIONS:
        # Increased thresholds to 4 to account for temporary camera adjustments and brief detection glitches
        # with 3-second proctoring intervals during a 30-60 minute exam
        # 1. Four or more proctoring violations (no_face OR multiple_faces)
        if no_unknown >= 4 or multiple_persons >= 4:
            error_msg = "❌ EXAM BLOCKED! Unauthorized event detected during exam. Your exam has been terminated."
            if is_ajax:
                return JsonResponse({
                    'success': False,
                    'exam_blocked': True,
                    'message': error_msg,
                    'redirect': '/view_applied_exam'
                })
            return HttpResponse(
                f"<script>alert('{error_msg}');window.location='/view_applied_exam';</script>"
            )

        # 2. Three or more face mismatches (to allow for occasional camera angle changes affecting recognition)
        if face_mismatch_count >= 3:
            error_msg = "❌ EXAM BLOCKED! Your face does not match the registered photo. Exam access denied."
            if is_ajax:
                return JsonResponse({
                    'success': False,
                    'exam_blocked': True,
                    'violation_type': 'face_mismatch',
                    'message': error_msg,
                    'redirect': '/student_home'
                })
            return HttpResponse(
                f"<script>alert('{error_msg}');window.location='/view_applied_exam';</script>"
            )

        # Get questions
        # question model is already imported at module level
        # print(request.session['suid'], "SH")
        try:
            request.session['vid'] = candidate.objects.get(id=  request.session['cand_id']).VACANCY.id
            questions = question.objects.filter(VACANCY=request.session['vid']).order_by('id')
            current_total = len(questions)

            # Verify against cached total to detect mid-exam question deletions
            cached_total = request.session.get('total_questions_cached', 0)
            if cached_total > 0 and current_total != cached_total:
                print(f"⚠️  WARNING: Question count mismatch! Cached: {cached_total}, Current: {current_total}")
                # Use cached count for safety to prevent index issues
                total_to_use = cached_total
            else:
                total_to_use = current_total

            request.session['tq'] = total_to_use
            print(f"📚 Questions: {current_total} fetched, using total questions: {total_to_use}")
        except Exception as e:
            print(f"❌ ERROR fetching questions: {e}")
            error_msg = f"Database error fetching exam questions: {str(e)}"
            if is_ajax:
                return JsonResponse({'error': error_msg}, status=500)
            return HttpResponse(f"<script>alert('{error_msg}');window.location='/student_home';</script>")

        # Ensure count is integer, not string - handle both "0" and 0
        count_value = request.session.get('count', '0')
        try:
            if isinstance(count_value, str):
                count_value = int(count_value) if count_value != '0' else 1
            else:
                count_value = int(count_value) if count_value != 0 else 1
            request.session['count'] = count_value
        except (ValueError, TypeError):
            request.session['count'] = 1
            count_value = 1

        # Initialize session count if not exists or is zero
        if count_value <= 0:
            request.session['count'] = 1
            request.session['testid'] = id
            count_value = 1

        current_count = int(request.session.get('count', 1))
        print(f"Session count state: {current_count}")

        print(f"Questions fetched: {len(questions)}")
        print(f"Current count in session: {current_count}")

        # Check if we have questions
        if not questions.exists():
            error_msg = "❌ No questions found for this exam. Please contact the administrator."
            print(error_msg)
            if is_ajax:
                return JsonResponse({'error': error_msg, 'missing_questions': True}, status=404)
            return HttpResponse(f"<script>alert('{error_msg}');window.location='/view_applied_exam';</script>")

        # Check if exam is completed - use session total questions for consistency
        total_questions_session = int(request.session.get('tq', len(questions)))
        if current_count > total_questions_session:
            request.session['count'] = "0"
            print(f"✅ Exam completed: count ({current_count}) > total ({total_questions_session})")
            
            # Update candidate status to completed
            try:
                candidate_data.examstatus = "completed"
                
                # Check if candidate meets cutoff for selection
                try:
                    vacancy_data = candidate_data.VACANCY
                    cutoff_mark = float(vacancy_data.cuttoff or 0)
                    candidate_total = float(candidate_data.total_mark or 0)
                    
                    if candidate_total >= cutoff_mark:
                        candidate_data.status = "selected"
                        print(f"✅ Candidate selected: Score {candidate_total} >= cutoff {cutoff_mark}")
                    else:
                        candidate_data.status = "not_selected"
                        print(f"❌ Candidate not selected: Score {candidate_total} < cutoff {cutoff_mark}")
                except (ValueError, TypeError) as e:
                    print(f"⚠️ Warning: Could not evaluate cutoff: {e}")
                    candidate_data.status = "pending_review"
                
                candidate_data.save()
                print(f"✅ Candidate exam status updated to completed")
            except Exception as e:
                print(f"⚠️ Warning: Could not update candidate exam status: {e}")
            
            # Exam completed
            if is_ajax:
                return JsonResponse({
                    'completed': True,
                    'message': 'Exam completed successfully!',
                    'redirect': '/student_home'
                })
            return HttpResponse(
                "<script>alert('Exam completed!');window.location='/student_home'</script>"
            )

        # Get current question (0-indexed) with bounds check
        try:
            if current_count <= len(questions) and current_count > 0:
                current_question = questions[current_count - 1]
            else:
                raise IndexError(f"Question index {current_count} is out of range for {len(questions)} questions")
        except (IndexError, Exception) as e:
            print(f"❌ ERROR getting current question: {e}")
            # No more questions - end exam
            request.session['count'] = "0"
            if is_ajax:
                return JsonResponse({
                    'completed': True,
                    'message': 'Exam completed successfully!',
                    'redirect': '/student_home'
                })
            return HttpResponse(
                "<script>alert('Exam completed!');window.location='/student_home'</script>"
            )

        # Calculate remaining time
        remaining_seconds = 600  # Default 10 minutes

        try:
            exam_schedule = candidate.objects.get(id=request.session['cand_id'])
            exam_start_time = exam_schedule.exam_ftime
            exam_end_time = exam_schedule.exam_ttime

            if exam_start_time and exam_end_time:
                # Parse times (assuming format HH:MM)
                start_parts = str(exam_start_time).split(':')
                end_parts = str(exam_end_time).split(':')

                if len(start_parts) >= 2 and len(end_parts) >= 2:
                    start_hour = int(start_parts[0])
                    start_minute = int(start_parts[1])
                    end_hour = int(end_parts[0])
                    end_minute = int(end_parts[1])

                    # Get current time
                    now = datetime.datetime.now()
                    current_hour = now.hour
                    current_minute = now.minute

                    # Convert to minutes
                    start_total = start_hour * 60 + start_minute
                    end_total = end_hour * 60 + end_minute
                    current_total = current_hour * 60 + current_minute

                    # Calculate remaining minutes
                    if current_total >= start_total and current_total <= end_total:
                        remaining_minutes = end_total - current_total
                        remaining_seconds = remaining_minutes * 60
                    else:
                        remaining_seconds = 600  # Default if not within exam time
        except candidate.DoesNotExist:
            print(f"⚠️  WARNING: Schedule {request.session['suid']} not found for time calculation")
            exam_schedule = None
            remaining_seconds = 600
        except Exception as e:
            print(f"⚠️  WARNING: Error calculating exam time: {e}")
            exam_schedule = None
            remaining_seconds = 600

        # Prepare context - validate question data exists
        question_dict = {}
        if current_count <= len(questions) and current_count > 0:
            try:
                q = current_question

                # Validate that question has all required fields
                if not q.question or q.question.strip() == '':
                    print(f"⚠️  WARNING: Question {q.id} has empty text")
                if not q.option1 or q.option1.strip() == '':
                    print(f"⚠️  WARNING: Question {q.id} has empty option 1")
                if not q.option2 or q.option2.strip() == '':
                    print(f"⚠️  WARNING: Question {q.id} has empty option 2")
                if not q.option3 or q.option3.strip() == '':
                    print(f"⚠️  WARNING: Question {q.id} has empty option 3")
                if not q.option4 or q.option4.strip() == '':
                    print(f"⚠️  WARNING: Question {q.id} has empty option 4")
                if not q.answers or q.answers.strip() == '':
                    print(f"⚠️  WARNING: Question {q.id} has empty correct answer")

                question_dict = {
                    'id': q.id,
                    'questions': q.question or '[Question Text Missing]',
                    'option_1': q.option1 or '[Option A Missing]',
                    'option_2': q.option2 or '[Option B Missing]',
                    'option_3': q.option3 or '[Option C Missing]',
                    'option_4': q.option4 or '[Option D Missing]',
                    'correct_answer': q.answers or '',
                    'marks': '1',  # Default marks since not in model
                }
                print(
                    f"✅ Question loaded: ID={q.id}, Text={q.question[:50] if len(q.question) > 50 else q.question}..., Correct={q.answers}")
            except AttributeError as e:
                print(f"❌ ERROR: Question object missing attributes: {e}")
                error_msg = "Question data is incomplete. Please contact administrator."
                if is_ajax:
                    return JsonResponse({'error': error_msg}, status=500)
                return HttpResponse(f"<script>alert('{error_msg}');window.location='/student_home';</script>")
        else:
            print(f"❌ ERROR: Invalid question index - current_count={current_count}, total_questions={len(questions)}")
            question_dict = {}

        # Get recent violations for this candidate
        recent_violations = []

        from .models import ProctoringViolation
        recent_violations = ProctoringViolation.objects.filter(
            CANDIDATE=candidate_data
        ).order_by('-timestamp')[:5]

        ar = {
            'data': question_dict,
            'c': current_count,
            'remaining_seconds': remaining_seconds,
            'testid': id,
            'candidate_id': candidate_data.id,
            'candidate_name': f"{candidate_data.STUDENT.first_name} {candidate_data.STUDENT.last_name}",
            'no_of_unknown_person': no_unknown,
            'multiple_person': ProctoringViolation.objects.filter(CANDIDATE=candidate_data.id).count,
            'recent_violations': recent_violations,
            'total_violations': len(recent_violations),
            'exam_start_time': candidate_data.exam_ftime,
            'exam_end_time': candidate_data.exam_ttime,
            'is_ajax': is_ajax,
            'total_questions': len(questions),
            'schedule_id': candidate_data.id,  # Add for debugging
            'question_id': question_dict.get('id', 'MISSING') if question_dict else 'MISSING',  # Add for debugging
        }

        # If AJAX request, return only the question content
        print(f"DEBUG Context: {ar}")
        if is_ajax:
            return render(request, 'candidate/partial_question.html', ar)

        return render(request, 'candidate/attend_exam.html', ar)

    except Exception as e:
        print(f"Error in view_sample_question: {e}")
        if is_ajax:
            return JsonResponse({'error': str(e)}, status=500)
        return HttpResponse(f"Error: {str(e)}", status=500)


@csrf_exempt
def handle_post(request, id):
    selected_option = request.POST.get('answer')
    correct_answer = request.POST.get('selected_answer')
    question_index = request.POST.get('question_index')
    total_questions = request.POST.get('total_questions')

    # Check if it's an AJAX request
    is_ajax = request.META.get('HTTP_X_REQUESTED_WITH') == 'XMLHttpRequest'

    # VALIDATE ANSWER FIRST before incrementing count
    if selected_option is None:
        print(f"❌ ERROR: No answer selected for question {id} - NOT incrementing count")
        if is_ajax:
            return JsonResponse({'error': 'No answer selected'}, status=400)
        return JsonResponse({'error': 'No answer selected'}, status=400)

    if correct_answer is None or correct_answer.strip() == '':
        print(f"❌ ERROR: Missing correct answer for question {id} - NOT incrementing count")
        if is_ajax:
            return JsonResponse({'error': 'Missing correct answer'}, status=400)
        return JsonResponse({'error': 'Missing correct answer'}, status=400)

    # Increment the question count ONLY after answer validation (server-side authoritative)
    try:
        current_count = int(request.session.get('count', 1))
        request.session['count'] = current_count + 1
    except Exception as e:
        print(f"ERROR converting count: {e}")
        request.session['count'] = 2

    request.session.modified = True
    print(f"✅ Answer validated for Q{id}, count incremented to: {request.session['count']}")
    print(f"DEBUG handle_post: answer={selected_option}, correct={correct_answer}, is_ajax={is_ajax}")

    # Mark calculation - compare selected option with correct answer
    # Both should be the same text value (option text, not "Option A")
    mark = 1 if selected_option.strip() == correct_answer.strip() else 0
    print(f"📝 Answer Check: Selected='{selected_option}' vs Correct='{correct_answer}' => Mark={mark}")

    # Save test result
    try:
        # Get the candidate to get the student
        candidate_instance = candidate.objects.get(id=request.session['cand_id'])
        
        # Create test result entry
        obj = test_results()
        obj.status = "completed"
        obj.mark = str(mark)
        obj.date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        obj.STUDENT = candidate_instance.STUDENT
        obj.QUESTION_id = id
        obj.save()
        print(f"✅ Answer saved: Question={id}, Mark={mark}")
    except Exception as e:
        print(f"Error saving test result: {e}")
        if is_ajax:
            return JsonResponse({'error': str(e)}, status=500)
        return HttpResponse("Error occurred while saving test results.", status=500)

    # Update exam results
    try:
        candidate_instance = candidate.objects.get(id=request.session['cand_id'])

        # Get or create exam record


        candidate_instance.total_mark = int(candidate_instance.total_mark or 0) + mark
        candidate_instance.save()

        # Update total marks
        total_marks = candidate_instance.total_mark
        print(f"📊 Exam record updated: Total marks={total_marks}")

    except Exception as e:
        print(f"Error processing exam results: {e}")
        if is_ajax:
            return JsonResponse({'error': str(e)}, status=500)
        return HttpResponse("Error occurred while processing exam results.", status=500)

    # Determine total questions (prefer server session value)
    try:
        total_questions_int = int(total_questions) if total_questions is not None else int(request.session.get('tq', 0))
    except Exception:
        try:
            total_questions_int = int(request.session.get('tq', 0))
        except Exception:
            total_questions_int = 0

    # Use server-side count (updated above) to determine completion
    current_server_count = int(request.session.get('count', 1))

    print(
        f"DEBUG completion check: question_index={question_index}, total_questions={total_questions_int}, server_count={current_server_count}")

    # Check if exam is completed (server_count greater than total means we've finished)
    if total_questions_int > 0 and current_server_count > total_questions_int:
        request.session['count'] = "0"  # Reset for next exam
        if is_ajax:
            return JsonResponse({
                'completed': True,
                'message': 'Exam completed successfully!',
                'redirect': '/student_home'
            })
        return HttpResponse(
            "<script>alert('Exam completed!');window.location='/student_home'</script>"
        )

    # For AJAX requests, return success response
    if is_ajax:
        return JsonResponse({
            'success': True,
            'message': 'Answer submitted successfully!',
            'current_count': request.session['count']
        })

        # For non-AJAX, redirect normally
        # return redirect(f"/view_sample_question/{request.session.get('testid')}")


def forgotpassword(request):
    return render(request, "forgotpassword.html")

def forgotpasswordbuttonclick(request):
    email = request.POST['textfield']
    if login.objects.filter(username=email).exists():
        try:
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart

            # ✅ Gmail credentials (use App Password, not real password)
            sender_email = interview_email
            receiver_email = email  # change to actual recipient
            app_password = interview_password  # App Password from Google
            pwd = str(random.randint(1100, 9999))
            print(pwd)  # Example password to send
            request.session['otp'] = pwd
            request.session['email'] = email

            # Setup SMTP
            server = smtplib.SMTP("smtp.gmail.com", 587)
            server.starttls()
            server.login(sender_email, app_password)

            # Create the email
            msg = MIMEMultipart("alternative")
            msg["From"] = sender_email
            msg["To"] = receiver_email
            msg["Subject"] = "Your OTP"

            # Plain text (backup)
            # text = f"""
            # Hello,

            # Your password for Smart Donation Website is: {pwd}

            # Please keep it safe and do not share it with anyone.
            # """

            # HTML (attractive)
            html = f"""
            <html>
            <body style="font-family: Arial, sans-serif; color: #333;">
                <h2 style="color:#2c7be5;">Interview Stimulator</h2>
                <p>Hello,</p>
                <p>Your OTP is:</p>
                <p style="padding:10px; background:#f4f4f4; 
                        border:1px solid #ddd; 
                        display:inline-block;
                        font-size:18px;
                        font-weight:bold;
                        color:#2c7be5;">
                {pwd}
                </p>
                <p>Please keep it safe and do not share it with anyone.</p>
                <hr>
                <small style="color:gray;">This is an automated email from Interview Stimulator System.</small>
            </body>
            </html>
            """

            # Attach both versions
            # msg.attach(MIMEText(text, "plain"))
            msg.attach(MIMEText(html, "html"))

            # Send email
            server.send_message(msg)
            print("✅ Email sent successfully!")

            # Close connection
            server.quit()
        except Exception as e:
            print("❌ Error sending email:", e)
        return HttpResponse("<script>window.location='/otp'</script>")
    else:
        return HttpResponse("<script>alert('Email not found');window.location='/forgotpassword'</script>")

def otp(request):
    print("session otp", request.session['otp'])

    return render(request, "otp.html")

def otpbuttonclick(request):
    otp = request.POST["textfield"]
    if otp == str(request.session['otp']):
        return HttpResponse("<script>window.location='/forgotpswdpswed'</script>")
    else:
        return HttpResponse("<script>alert('incorrect otp');window.location='/otp'</script>")

def forgotpswdpswed(request):
    return render(request, "forgotpswdpswed.html")

def forgotpswdpswedbuttonclick(request):
    np = request.POST["password"]
    login.objects.filter(username=request.session['email']).update(password=np)
    return HttpResponse("<script>alert('password has been changed');window.location='/' </script>")

@never_cache
def mockinterview(request):
    if request.session.get("lid", "") == "":
        return HttpResponse("<script>alert('Session Expired');window.location='/'</script>")

    return render(request, "mockinterview.html")

@csrf_exempt
def deepface_health(request):
    """Check if DeepFace is installed and ready"""
    try:
        from deepface import DeepFace
        return JsonResponse({'success': True, 'message': 'DeepFace is installed and ready'})
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'DeepFace not available: {str(e)}',
            'hint': 'Install with: pip install deepface'
        }, status=503)


@csrf_exempt
def face_analyze(request):
    """Receive an image file (multipart form `image`) and run DeepFace analysis.
    Returns JSON with DeepFace analysis or an error message.
    """
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'POST required'}, status=405)

    image_file = request.FILES.get('image') if request.FILES else None
    if image_file is None:
        return JsonResponse({'success': False, 'error': 'No image provided'}, status=400)

    # Extract session_id from POST/GET data, or generate one if not provided
    session_id = request.POST.get('session_id') or request.GET.get('session_id')
    if not session_id:
        # Generate a default session_id from timestamp if none provided
        import uuid
        session_id = str(uuid.uuid4())

    import os
    import datetime
    from django.conf import settings
    from django.core.files.storage import FileSystemStorage

    captures_dir = os.path.join(settings.MEDIA_ROOT or '.', 'captures')
    os.makedirs(captures_dir, exist_ok=True)

    fs = FileSystemStorage(location=captures_dir)

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = fs.save(f"capture_{timestamp}.png", image_file)

    file_path = fs.path(filename)

    try:
        from deepface import DeepFace
    except Exception as e:
        logger.error(f"DeepFace import error: {e}")
        print(f"DeepFace import error: {e}")
        return JsonResponse({'success': False, 'error': 'DeepFace not installed. Install with `pip install deepface`.'},
                            status=500)

    try:
        # analyze for common attributes
        analysis = DeepFace.analyze(img_path=file_path, actions=['emotion'], enforce_detection=False)
        print(f"DeepFace analysis result: {analysis}")
        logger.info(f"DeepFace analysis completed")

        # Extract emotion data from analysis
        if analysis and len(analysis) > 0:
            result = analysis[0]
            print(result,"Reeeeeeeeeee")
            # Check for face region or bounding box (DeepFace returns 'region' or 'face' key if face detected)
            face_detected = False
            if 'region' in result and result['region']:
                # region is a dict with x, y, w, h
                reg = result['region']
                if isinstance(reg, dict) and reg.get('x', 0) > 0 and reg.get('y', 0) > 0:
                    face_detected = True
            elif 'face' in result and result['face']:
                face_detected = True
            print(face_detected,"FD")
            emotion = str(result.get('dominant_emotion', 'neutral'))
            emotions_raw = result.get('emotion', {})
            emotion_confidence = float(emotions_raw.get(emotion, 0.0)) if emotion in emotions_raw else 0.0

            # If no face detected, treat as no face found
            if not face_detected:
                print(f"❌ No face detected in image (DeepFace returned: {emotion}, conf={emotion_confidence})")
                logger.info(f"❌ No face detected in image (DeepFace returned: {emotion}, conf={emotion_confidence})")
                return JsonResponse({
                    'success': False,
                    'dominant_emotion': 'No face detected in image',
                    'emotions': {},
                    'message': 'No face detected in image',
                    'alert': 'No face found! Please ensure your face is visible to the camera.'
                }, encoder=NumpyEncoder, status=200)

            print(f"✅ Emotion Analysis: dominant={emotion}, confidence={emotion_confidence}, session_id={session_id}")
            logger.info(f"✅ Emotion Analysis: dominant={emotion}, confidence={emotion_confidence}")

            # Always save or update EmotionSession with emotion and confidence
            EmotionSession.objects.update_or_create(
                session_id=session_id,
                defaults={
                    'dominant_emotion': emotion,
                    'emotion_confidence': emotion_confidence
                }
            )

            # Convert emotions to native Python types for JSON serialization
            emotions = {}
            for emotion_name, emotion_score in emotions_raw.items():
                try:
                    emotions[str(emotion_name)] = float(emotion_score)
                except (TypeError, ValueError):
                    emotions[str(emotion_name)] = 0.0

            # Create response with only JSON-serializable data
            response_data = {
                'success': True,
                'dominant_emotion': emotion,
                'emotion_confidence': emotion_confidence,
                'emotions': emotions
            }

            return JsonResponse(response_data, encoder=NumpyEncoder)
        else:
            # Return a special flag for no face detected
            return JsonResponse({
                'success': False,
                'dominant_emotion': 'No face detected in image',
                'emotions': {},
                'message': 'No face detected in image',
                'alert': 'No face found! Please ensure your face is visible to the camera.'
            }, encoder=NumpyEncoder, status=200)

    except TypeError as te:
        logger.error(f"JSON serialization error in face analysis: {te}", exc_info=True)
        # Return a safe response without problematic fields
        return JsonResponse({
            'success': True,
            'dominant_emotion': 'neutral',
            'emotions': {},
            'warning': 'Analysis completed but could not serialize all data'
        })
    except Exception as e:
        logger.error(f"DeepFace analysis error: {type(e).__name__}: {e}", exc_info=True)
        return JsonResponse({
            'success': False,
            'error': f'Analysis failed: {type(e).__name__}'
        }, status=500)

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from django.db import IntegrityError
import uuid
from .models import InterviewSession, QuestionAnswer, SessionAnalytics, EmotionSession, InterviewQA
from .serializers import InterviewSessionSerializer, QuestionAnswerSerializer, SessionAnalyticsSerializer
from .gemini_service import GeminiQuestionService
import logging

logger = logging.getLogger(__name__)


class StartSessionView(APIView):
    def post(self, request):
        try:
            # Parse incoming payload (role/level/persona optional)
            data = request.data if hasattr(request, 'data') else json.loads(request.body or '{}')
            role = (data.get('role') or 'unknown')
            level = (data.get('level') or 'mid')
            persona = (data.get('persona') or 'general')
            # Robust parsing of requested question count
            try:
                count = int(data.get('count', 5))
            except Exception:
                count = 5
            count = max(1, min(count, 10))  # constrain to 1..10

            # Generate a unique session id
            session_id = str(uuid.uuid4())
            print()
            logger.debug("Starting session request: id=%s role=%s level=%s persona=%s count=%s", session_id, role,
                         level, persona, count)

            # Use get_or_create to avoid race conditions and handle DB constraints more gracefully
            session, created = InterviewSession.objects.get_or_create(
                session_id=session_id,
                defaults={
                    'started_at': timezone.now(),
                    'role': role,
                    'level': level,
                    'persona': persona,
                    'question_count': count
                }
            )

            return Response({
                'status': 'success',
                'session_id': session.session_id,
                'started_at': session.started_at,
                'role': session.role,
                'level': session.level,
                'persona': session.persona,
                'question_count': session.question_count,
                'message': 'Interview session started successfully'
            }, status=(status.HTTP_201_CREATED if created else status.HTTP_200_OK))

        except IntegrityError as ie:
            # Database-level unique constraint exists (likely from old migrations)
            logger.exception("IntegrityError starting session: possible unique constraint on role/level/persona")
            return Response({
                'status': 'error',
                'message': 'Database constraint error when creating session',
                'detail': str(ie),
                'hint': 'There appears to be a unique index on one of the session fields (role/level/persona). Run the provided migration to remove unique indexes and then run `python manage.py migrate`.'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        except Exception as e:
            logger.exception("Error starting session")
            return Response({
                'status': 'error',
                'message': 'Failed to start session',
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class GenerateQuestionsView(APIView):
    def post(self, request):
        try:
            role = request.data.get('role', 'developer')
            level = request.data.get('level', 'mid')
            session_id = request.data.get('session_id')

            # Prefer explicit count from request; otherwise try using stored session count; fall back to 5
            raw_count = request.data.get('count', None)
            if raw_count in (None, ''):
                count = 5
                if session_id:
                    try:
                        session_obj = InterviewSession.objects.get(session_id=session_id)
                        count = getattr(session_obj, 'question_count', 5)
                    except InterviewSession.DoesNotExist:
                        count = 5
            else:
                try:
                    count = int(raw_count)
                except Exception:
                    count = 5
            count = max(1, min(count, 10))

            # If a session id was provided, persist the last used count for future calls
            if session_id:
                try:
                    sess = InterviewSession.objects.get(session_id=session_id)
                    if sess.question_count != count:
                        sess.question_count = count
                        sess.save(update_fields=['question_count'])
                except InterviewSession.DoesNotExist:
                    pass

            # Generate questions using Gemini
            gemini_service = GeminiQuestionService()
            questions = gemini_service.generate_questions(role, level, count)

            return Response({
                'status': 'success',
                'questions': questions,
                'count': len(questions)
            })

        except Exception as e:
            logger.error(f"Error generating questions: {e}")
            return Response({
                'status': 'error',
                'message': 'Failed to generate questions'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class SubmitQAView(APIView):
    def post(self, request):
        try:
            data = request.data if hasattr(request, 'data') else json.loads(request.body or '{}')
            logger.debug('SubmitQAView received data: %s', data)

            session_id = data.get('session_id')
            question = data.get('question')
            answer = data.get('answer')

            # Validate fields and return helpful message
            missing = []
            if not question:
                missing.append('question')
            if not answer:
                missing.append('answer')

            if missing:
                return Response({
                    'status': 'error',
                    'message': 'Missing required fields',
                    'missing_fields': missing
                }, status=status.HTTP_400_BAD_REQUEST)

            # If session is missing or a local session id, skip DB save and only evaluate locally
            is_local_session = not session_id or (isinstance(session_id, str) and session_id.startswith('local_'))

            session = None
            if not is_local_session:
                try:
                    session = InterviewSession.objects.get(session_id=session_id)
                except InterviewSession.DoesNotExist:
                    return Response({
                        'status': 'error',
                        'message': 'Session not found'
                    }, status=status.HTTP_404_NOT_FOUND)

            # Evaluate answer using Gemini (or fallback)
            gemini_service = GeminiQuestionService()
            evaluation = gemini_service.evaluate_answer(question, answer)

            # Save QA only if we have a real session
            qa_id = None
            qa = None
            if session:
                qa = QuestionAnswer.objects.create(
                    session=session,
                    question=question,
                    answer=answer,
                    question_type=data.get('question_type', 'general'),
                    category=data.get('category', 'General'),
                    confidence_score=evaluation.get('confidence'),
                    clarity_score=evaluation.get('clarity'),
                    ai_feedback=evaluation.get('feedback')
                )
                qa_id = qa.id

                # Optional audio/phoneme/viseme metadata (frontend may include these)
                asr_confidence = data.get('asr_confidence', None)
                phoneme_durations = data.get('phoneme_durations', None)
                viseme_sequence = data.get('viseme_sequence', None)
                confidence_history = data.get('confidence_history', None)
                audio_levels = data.get('audio_levels', None)
                speaking_duration = data.get('speaking_duration', None)

                # Optional audio metrics from enhanced_data or audio_metrics
                audio_metrics = data.get('audio_metrics', {})
                if audio_metrics:
                    if not confidence_history:
                        confidence_history = audio_metrics.get('confidenceHistory')
                    if not audio_levels:
                        audio_levels = audio_metrics.get('audioLevels')
                    if not speaking_duration:
                        speaking_duration = audio_metrics.get('speakingDuration')

                # Optional emotion data from face analysis
                emotion_data = data.get('emotion_data', None)
                dominant_emotion = data.get('dominant_emotion', None)

                # Compute grammar suggestions and grammar score
                try:
                    from .audio_analysis import (
                        grammar_suggestions_and_score,
                        compute_shiver_penalty,
                        lip_movement_score,
                        compute_normalized_confidence,
                        compute_asr_confidence_from_history,
                        compute_pause_penalty,
                        compute_hesitation_penalty,
                        compute_stuck_penalty,
                        compute_emotion_confidence,
                        compute_combined_emotion_confidence
                    )

                    suggestions, gscore = grammar_suggestions_and_score(answer)

                    # If asr_confidence not provided, estimate it from history/audio
                    if asr_confidence in (None, '', 0):
                        try:
                            est = compute_asr_confidence_from_history(confidence_history=confidence_history,
                                                                      audio_levels=audio_levels)
                            if est is not None:
                                asr_confidence = est
                        except Exception:
                            pass

                    shiver = compute_shiver_penalty(phoneme_durations=phoneme_durations,
                                                    confidence_history=confidence_history)
                    lip_score = lip_movement_score(viseme_sequence)

                    # Compute COMBINED emotion confidence from both face AND audio
                    emotion_result = compute_combined_emotion_confidence(
                        face_emotion_data=emotion_data,
                        face_dominant_emotion=dominant_emotion,
                        phoneme_durations=phoneme_durations,
                        confidence_history=confidence_history,
                        audio_levels=audio_levels,
                        speaking_duration=data.get('speaking_duration')
                    )

                    emotion_conf = emotion_result['combined_emotion_confidence']
                    audio_emotion_conf = emotion_result['audio_emotion_confidence']

                    # Save derived fields
                    qa.grammar_suggestions = json.dumps(suggestions)
                    qa.grammar_score = gscore
                    qa.shiver_penalty = shiver
                    qa.lip_movement_score = lip_score
                    qa.emotion_data = json.dumps(emotion_data) if emotion_data else None
                    qa.dominant_emotion = dominant_emotion
                    qa.emotion_confidence = emotion_result['face_emotion_confidence']
                    qa.audio_emotion_confidence = audio_emotion_conf
                    qa.combined_emotion_confidence = emotion_conf

                    # Extract frontend-enhanced audio metrics if provided
                    enhanced = data.get('enhanced_data') or {}
                    audio_analysis = enhanced.get('audioAnalysis') if isinstance(enhanced, dict) else None

                    pause_penalty = 0.0
                    hesitation_penalty = 0.0
                    stuck_penalty = 0.0

                    try:
                        if audio_analysis:
                            pause_hist = audio_analysis.get('pauseHistory')
                            filler_count = audio_analysis.get('fillerWordCount', 0) or 0
                            wpm = audio_analysis.get('wordsPerMinute')

                            pause_penalty = compute_pause_penalty(pause_hist)
                            hesitation_penalty = compute_hesitation_penalty(filler_word_count=filler_count,
                                                                            words_per_minute=wpm)

                        # compute repeated pairs from answer text as a fallback for stuck detection
                        words = [w.strip(',.!?;:').lower() for w in (answer or '').split()]
                        repeated_pairs = sum(1 for i in range(len(words) - 1) if words[i] == words[i + 1])
                        restart_attempts = (
                                           enhanced.get('restartAttempts') if isinstance(enhanced, dict) else None) or 0
                        stuck_penalty = compute_stuck_penalty(restart_attempts=restart_attempts,
                                                              repeated_words=repeated_pairs)
                    except Exception:
                        logger.exception('Error computing additional audio penalties')

                    # Compute a normalized confidence (0..1) including all penalties and emotion
                    normalized = compute_normalized_confidence(asr_confidence=asr_confidence,
                                                               model_confidence=evaluation.get('confidence'),
                                                               clarity_score=evaluation.get('clarity'),
                                                               grammar_score=gscore,
                                                               shiver_penalty=shiver,
                                                               lip_score=lip_score,
                                                               pause_penalty=pause_penalty,
                                                               hesitation_penalty=hesitation_penalty,
                                                               stuck_penalty=stuck_penalty,
                                                               emotion_data=emotion_data,
                                                               dominant_emotion=dominant_emotion)

                    # Attach a brief audio analysis summary to ai_feedback for visibility
                    try:
                        details = {'pause_penalty': pause_penalty, 'hesitation_penalty': hesitation_penalty,
                                   'stuck_penalty': stuck_penalty, 'shiver_penalty': shiver}
                        if qa.ai_feedback:
                            try:
                                fb = json.loads(qa.ai_feedback)
                                fb['_audio_analysis'] = details
                                qa.ai_feedback = json.dumps(fb)
                            except Exception:
                                qa.ai_feedback = json.dumps({'feedback': qa.ai_feedback, '_audio_analysis': details})
                        else:
                            qa.ai_feedback = json.dumps({'_audio_analysis': details})
                    except Exception:
                        logger.exception('Could not attach audio analysis details to ai_feedback')

                    qa.normalized_confidence = normalized
                    qa.save(
                        update_fields=['grammar_suggestions', 'grammar_score', 'shiver_penalty', 'lip_movement_score',
                                       'normalized_confidence', 'ai_feedback', 'emotion_data', 'dominant_emotion',
                                       'emotion_confidence', 'audio_emotion_confidence', 'combined_emotion_confidence'])
                except Exception as e:
                    logger.exception('Error during post-evaluation audio/grammar analysis: %s', e)

                # Save/update EmotionSession with aggregated emotion data
                try:
                    if session_id:
                        # Get or create emotion session
                        emotion_session, created = EmotionSession.objects.get_or_create(
                            session_id=session_id
                        )

                        # Aggregate emotions from all QAs in this session
                        all_qas = QuestionAnswer.objects.filter(session=session)
                        logger.info(f"Aggregating emotions for {len(all_qas)} QAs in session {session_id}")

                        # Prepare aggregation structures
                        emotions_list = []
                        emotions_dict = {}
                        dominant_emotion_counts = {}

                        for qa in all_qas:
                            logger.debug(
                                f"QA {qa.id}: emotion_data={qa.emotion_data}, dominant={qa.dominant_emotion}, conf={qa.combined_emotion_confidence}")
                            if qa.emotion_data:
                                try:
                                    qa_emotions = json.loads(qa.emotion_data)
                                    emotions_list.append(qa_emotions)
                                except Exception:
                                    pass

                            # Always track dominant emotion, regardless of whether raw emotion_data exists
                            if qa.dominant_emotion:
                                if qa.dominant_emotion not in dominant_emotion_counts:
                                    dominant_emotion_counts[qa.dominant_emotion] = {'count': 0, 'confidences': []}
                                dominant_emotion_counts[qa.dominant_emotion]['count'] += 1
                                conf = qa.combined_emotion_confidence or qa.emotion_confidence or 0.5
                                dominant_emotion_counts[qa.dominant_emotion]['confidences'].append(conf)
                                if qa.dominant_emotion not in emotions_dict:
                                    emotions_dict[qa.dominant_emotion] = []
                                emotions_dict[qa.dominant_emotion].append(conf)

                        logger.info(
                            f"emotions_dict: {emotions_dict}, dominant_emotion_counts: {dominant_emotion_counts}")

                        # Determine dominant emotion: prefer counts + avg confidence
                        dominant = None
                        if dominant_emotion_counts:
                            sorted_emotions = sorted(
                                dominant_emotion_counts.items(),
                                key=lambda x: (
                                    x[1]['count'],
                                    (sum(x[1]['confidences']) / len(x[1]['confidences'])) if x[1][
                                        'confidences'] else 0.5
                                ),
                                reverse=True
                            )
                            dominant = sorted_emotions[0][0]
                            dominant_confs = dominant_emotion_counts[dominant]['confidences']
                            emotion_session.combined_emotion_confidence = sum(dominant_confs) / len(
                                dominant_confs) if dominant_confs else 0.5
                            emotion_session.dominant_emotion = dominant
                            logger.info(
                                f"Set dominant emotion: {dominant}, confidence: {emotion_session.combined_emotion_confidence}")
                        elif emotions_dict:
                            avg_emotions = {k: sum(v) / len(v) for k, v in emotions_dict.items()}
                            dominant = max(avg_emotions, key=avg_emotions.get)
                            emotion_session.dominant_emotion = dominant
                            emotion_session.combined_emotion_confidence = avg_emotions.get(dominant, 0.0)
                            logger.info(
                                f"Fallback - Set dominant emotion: {dominant}, confidence: {emotion_session.combined_emotion_confidence}")

                        # Aggregate all emotion confidence scores
                        face_emotions = [qa.emotion_confidence for qa in all_qas if qa.emotion_confidence is not None]
                        audio_emotions = [qa.audio_emotion_confidence for qa in all_qas if
                                          qa.audio_emotion_confidence is not None]
                        combined_emotions = [qa.combined_emotion_confidence for qa in all_qas if
                                             qa.combined_emotion_confidence is not None]

                        if face_emotions:
                            emotion_session.avg_face_emotion_confidence = sum(face_emotions) / len(face_emotions)
                        if audio_emotions:
                            emotion_session.avg_audio_emotion_confidence = sum(audio_emotions) / len(audio_emotions)
                        if combined_emotions:
                            emotion_session.avg_emotion_confidence = sum(combined_emotions) / len(combined_emotions)

                        # Store emotion timeline
                        emotion_timeline = []
                        for qa in all_qas:
                            if qa.dominant_emotion:
                                emotion_timeline.append({
                                    'question_id': qa.id,
                                    'dominant_emotion': qa.dominant_emotion,
                                    'confidence': float(
                                        qa.combined_emotion_confidence) if qa.combined_emotion_confidence else 0.0,
                                    'timestamp': qa.timestamp.isoformat() if qa.timestamp else None
                                })

                        emotion_session.emotion_timeline = json.dumps(emotion_timeline)
                        emotion_session.emotion_data = json.dumps(emotions_dict)

                        # Calculate emotion variance and stability
                        if combined_emotions and len(combined_emotions) > 1:
                            avg = sum(combined_emotions) / len(combined_emotions)
                            variance = sum((x - avg) ** 2 for x in combined_emotions) / len(combined_emotions)
                            emotion_session.emotion_variance = variance
                            stability = 1.0 - min(variance, 1.0)  # Higher stability = less variance
                            emotion_session.emotion_stability = stability

                        emotion_session.save()
                        logger.info(
                            f"✓ Updated EmotionSession for session_id: {session_id} with {len(all_qas)} QAs. Created={created}")
                except Exception as e:
                    logger.exception(f"✗ Error saving EmotionSession for {session_id}: {e}")

            return Response({
                'status': 'success',
                'evaluation': evaluation,
                'qa_id': qa_id,
                'normalized_confidence': qa.normalized_confidence if qa_id and qa else None,
                'grammar_score': qa.grammar_score if qa_id and qa else None
            })

        except Exception as e:
            logger.error(f"Error submitting QA: {e}")
            return Response({
                'status': 'error',
                'message': 'Failed to submit QA'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class SessionAnalyticsView(APIView):
    def get(self, request, session_id):
        try:
            session = InterviewSession.objects.get(session_id=session_id)
            qas = session.qas.all()

            if qas.count() == 0:
                return Response({
                    'status': 'success',
                    'qa_count': 0,
                    'avg_confidence': 0,
                    'avg_clarity': 0,
                    'avg_emotion_confidence': 0,
                    'avg_normalized_confidence': 0
                })

            # Calculate analytics including emotion
            total_confidence = sum(qa.confidence_score or 0 for qa in qas)
            total_clarity = sum(qa.clarity_score or 0 for qa in qas)
            total_emotion_confidence = sum(qa.emotion_confidence or 0 for qa in qas)
            total_normalized_confidence = sum(qa.normalized_confidence or 0 for qa in qas)

            analytics_data = {
                'qa_count': qas.count(),
                'avg_confidence': round(total_confidence / qas.count(), 2),
                'avg_clarity': round(total_clarity / qas.count(), 2),
                'avg_emotion_confidence': round(total_emotion_confidence / qas.count(), 2),
                'avg_normalized_confidence': round(total_normalized_confidence / qas.count(), 2),
                'questions': QuestionAnswerSerializer(qas, many=True).data
            }

            # Create or update analytics record
            analytics, created = SessionAnalytics.objects.update_or_create(
                session=session,
                defaults={
                    'total_questions': qas.count(),
                    'avg_confidence': analytics_data['avg_confidence'],
                    'avg_clarity': analytics_data['avg_clarity'],
                    'total_duration': session.duration or 0
                }
            )

            return Response({
                'status': 'success',
                **analytics_data
            })

        except InterviewSession.DoesNotExist:
            return Response({
                'status': 'error',
                'message': 'Session not found'
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(f"Error getting analytics: {e}")
            return Response({
                'status': 'error',
                'message': 'Failed to get analytics'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class EndSessionView(APIView):
    def post(self, request, session_id):
        try:
            session = InterviewSession.objects.get(session_id=session_id)
            session.end_time = timezone.now()
            session.save()

            return Response({
                'status': 'success',
                'message': 'Session ended successfully',
                'duration': session.duration
            })

        except InterviewSession.DoesNotExist:
            return Response({
                'status': 'error',
                'message': 'Session not found'
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(f"Error ending session: {e}")
            return Response({
                'status': 'error',
                'message': 'Failed to end session'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ActiveRolesView(APIView):
    """Return a preview of active roles and their sessions.
    GET /api/sessions/active_roles/
    """
    permission_classes = [AllowAny]

    def get(self, request):
        try:
            active = InterviewSession.objects.filter(ended_at__isnull=True)
            role_map = {}
            for s in active:
                r = (s.role or 'unknown')
                if r not in role_map:
                    role_map[r] = {'role': r, 'count': 0, 'sessions': []}
                role_map[r]['count'] += 1
                role_map[r]['sessions'].append({'session_id': s.session_id, 'started_at': s.started_at.isoformat(),
                                                'question_count': s.question_count, 'level': s.level,
                                                'persona': s.persona})

            roles = list(role_map.values())
            return Response({'status': 'success', 'roles': roles})
        except Exception as e:
            logger.exception('Error fetching active roles: %s', e)
            return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class StopAllSessionsView(APIView):
    """Stop (end) all active sessions and return the summary of affected roles.
    POST /api/sessions/stop_all/
    """
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            now = timezone.now()
            active = list(InterviewSession.objects.filter(ended_at__isnull=True))
            if not active:
                return Response({'status': 'success', 'roles': []})

            # Mark ended_at for each active session
            for s in active:
                s.ended_at = now
            InterviewSession.objects.bulk_update(active, ['ended_at'])

            # Build role summary
            role_map = {}
            for s in active:
                r = (s.role or 'unknown')
                if r not in role_map:
                    role_map[r] = {'role': r, 'count': 0}
                role_map[r]['count'] += 1

            roles = list(role_map.values())
            return Response({'status': 'success', 'roles': roles})
        except Exception as e:
            logger.exception('Error stopping all sessions: %s', e)
            return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class HealthCheckView(APIView):
    def get(self, request):
        return Response({
            'status': 'healthy',
            'service': 'Interview Simulator API',
            'version': '1.0.0'
        })


class SaveEmotionSessionView(APIView):
    """Save emotion data for a session
    POST /api/emotions/save/
    """
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            data = request.data if hasattr(request, 'data') else json.loads(request.body or '{}')
            session_id = data.get('session_id')

            if not session_id:
                return Response({
                    'status': 'error',
                    'message': 'session_id is required'
                }, status=status.HTTP_400_BAD_REQUEST)

            # Get or create emotion session
            emotion_session, created = EmotionSession.objects.get_or_create(
                session_id=session_id
            )

            # Update emotion data
            emotion_session.dominant_emotion = data.get('dominant_emotion')
            emotion_session.avg_emotion_confidence = data.get('avg_emotion_confidence')
            emotion_session.avg_face_emotion_confidence = data.get('avg_face_emotion_confidence')
            emotion_session.avg_audio_emotion_confidence = data.get('avg_audio_emotion_confidence')
            emotion_session.combined_emotion_confidence = data.get('combined_emotion_confidence')
            emotion_session.emotion_data = json.dumps(data.get('emotion_data', {}))
            emotion_session.emotion_timeline = json.dumps(data.get('emotion_timeline', []))
            emotion_session.emotion_variance = data.get('emotion_variance')
            emotion_session.emotion_stability = data.get('emotion_stability')
            emotion_session.save()

            return Response({
                'status': 'success',
                'message': 'Emotion session saved successfully',
                'session_id': session_id,
                'created': created
            }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

        except Exception as e:
            logger.exception('Error saving emotion session')
            return Response({
                'status': 'error',
                'message': 'Failed to save emotion session',
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class GetEmotionSessionView(APIView):
    """Retrieve emotion data for a session
    GET /api/emotions/session/<session_id>/
    """
    permission_classes = [AllowAny]

    def get(self, request, session_id):
        try:
            emotion_session = EmotionSession.objects.get(session_id=session_id)

            # Parse JSON fields
            emotion_data = {}
            emotion_timeline = []
            try:
                if emotion_session.emotion_data:
                    emotion_data = json.loads(emotion_session.emotion_data)
            except Exception:
                pass

            try:
                if emotion_session.emotion_timeline:
                    emotion_timeline = json.loads(emotion_session.emotion_timeline)
            except Exception:
                pass

            return Response({
                'status': 'success',
                'emotion_session': {
                    'session_id': emotion_session.session_id,
                    'dominant_emotion': emotion_session.dominant_emotion,
                    'avg_emotion_confidence': emotion_session.avg_emotion_confidence,
                    'avg_face_emotion_confidence': emotion_session.avg_face_emotion_confidence,
                    'avg_audio_emotion_confidence': emotion_session.avg_audio_emotion_confidence,
                    'combined_emotion_confidence': emotion_session.combined_emotion_confidence,
                    'emotion_data': emotion_data,
                    'emotion_timeline': emotion_timeline,
                    'emotion_variance': emotion_session.emotion_variance,
                    'emotion_stability': emotion_session.emotion_stability,
                    'created_at': emotion_session.created_at,
                    'updated_at': emotion_session.updated_at
                }
            }, status=status.HTTP_200_OK)

        except EmotionSession.DoesNotExist:
            return Response({
                'status': 'error',
                'message': 'Emotion session not found'
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.exception('Error retrieving emotion session')
            return Response({
                'status': 'error',
                'message': 'Failed to retrieve emotion session',
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class GetAllEmotionsView(APIView):
    """Get all emotion sessions
    GET /api/emotions/all/
    """
    permission_classes = [AllowAny]

    def get(self, request):
        try:
            emotion_sessions = EmotionSession.objects.all()

            sessions_list = []
            for emotion_session in emotion_sessions:
                sessions_list.append({
                    'session_id': emotion_session.session_id,
                    'dominant_emotion': emotion_session.dominant_emotion,
                    'avg_emotion_confidence': emotion_session.avg_emotion_confidence,
                    'combined_emotion_confidence': emotion_session.combined_emotion_confidence,
                    'created_at': emotion_session.created_at
                })

            return Response({
                'status': 'success',
                'count': len(sessions_list),
                'emotion_sessions': sessions_list
            }, status=status.HTTP_200_OK)

        except Exception as e:
            logger.exception('Error retrieving emotion sessions')
            return Response({
                'status': 'error',
                'message': 'Failed to retrieve emotion sessions',
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DeleteEmotionSessionView(APIView):
    """Delete emotion session
    DELETE /api/emotions/session/<session_id>/
    """
    permission_classes = [AllowAny]

    def delete(self, request, session_id):
        try:
            emotion_session = EmotionSession.objects.get(session_id=session_id)
            emotion_session.delete()

            return Response({
                'status': 'success',
                'message': 'Emotion session deleted successfully'
            }, status=status.HTTP_204_NO_CONTENT)

        except EmotionSession.DoesNotExist:
            return Response({
                'status': 'error',
                'message': 'Emotion session not found'
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.exception('Error deleting emotion session')
            return Response({
                'status': 'error',
                'message': 'Failed to delete emotion session',
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class TriggerEmotionAggregationView(APIView):
    """Manually trigger emotion aggregation for a session
    POST /api/emotions/aggregate/<session_id>/
    """
    permission_classes = [AllowAny]

    def post(self, request, session_id):
        try:
            session = InterviewSession.objects.get(session_id=session_id)

            # Get or create emotion session
            emotion_session, created = EmotionSession.objects.get_or_create(
                session_id=session_id
            )

            # Aggregate emotions from all QAs in this session
            all_qas = QuestionAnswer.objects.filter(session=session)
            logger.info(f"MANUAL AGGREGATION: {len(all_qas)} QAs for session {session_id}")

            # Calculate average emotions
            emotions_dict = {}
            dominant_emotion_counts = {}

            for qa in all_qas:
                logger.info(
                    f"  QA {qa.id}: emotion={qa.dominant_emotion}, conf={qa.combined_emotion_confidence}, data_len={len(qa.emotion_data) if qa.emotion_data else 0}")
                # collect raw emotion data if present
                if qa.emotion_data:
                    try:
                        _ = json.loads(qa.emotion_data)
                    except Exception:
                        pass

                # track dominant emotions and confidences
                if qa.dominant_emotion:
                    if qa.dominant_emotion not in dominant_emotion_counts:
                        dominant_emotion_counts[qa.dominant_emotion] = {'count': 0, 'confidences': []}
                    dominant_emotion_counts[qa.dominant_emotion]['count'] += 1
                    conf = qa.combined_emotion_confidence or qa.emotion_confidence or 0.5
                    dominant_emotion_counts[qa.dominant_emotion]['confidences'].append(conf)
                    emotions_dict.setdefault(qa.dominant_emotion, []).append(conf)

            logger.info(f"emotions_dict: {emotions_dict}, dominant_emotion_counts: {dominant_emotion_counts}")

            # Calculate dominant emotion (most frequent + highest avg confidence)
            dominant = None
            if dominant_emotion_counts:
                sorted_emotions = sorted(
                    dominant_emotion_counts.items(),
                    key=lambda x: (
                        x[1]['count'],
                        (sum(x[1]['confidences']) / len(x[1]['confidences'])) if x[1]['confidences'] else 0.5
                    ),
                    reverse=True
                )
                dominant = sorted_emotions[0][0]
                dominant_confs = dominant_emotion_counts[dominant]['confidences']
                emotion_session.combined_emotion_confidence = sum(dominant_confs) / len(
                    dominant_confs) if dominant_confs else 0.5
                emotion_session.dominant_emotion = dominant
                logger.info(f"Set dominant: {dominant}, conf={emotion_session.combined_emotion_confidence}")
            elif emotions_dict:
                avg_emotions = {k: sum(v) / len(v) for k, v in emotions_dict.items()}
                dominant = max(avg_emotions, key=avg_emotions.get)
                emotion_session.dominant_emotion = dominant
                emotion_session.combined_emotion_confidence = avg_emotions.get(dominant, 0.0)
                logger.info(f"Fallback - Set dominant: {dominant}, conf={emotion_session.combined_emotion_confidence}")
            # Aggregate all emotion confidence scores
            face_emotions = [qa.emotion_confidence for qa in all_qas if qa.emotion_confidence]
            audio_emotions = [qa.audio_emotion_confidence for qa in all_qas if qa.audio_emotion_confidence]
            combined_emotions = [qa.combined_emotion_confidence for qa in all_qas if qa.combined_emotion_confidence]

            if face_emotions:
                emotion_session.avg_face_emotion_confidence = sum(face_emotions) / len(face_emotions)
            if audio_emotions:
                emotion_session.avg_audio_emotion_confidence = sum(audio_emotions) / len(audio_emotions)
            if combined_emotions:
                emotion_session.avg_emotion_confidence = sum(combined_emotions) / len(combined_emotions)

            # Store emotion timeline
            emotion_timeline = []
            for qa in all_qas:
                if qa.dominant_emotion:
                    emotion_timeline.append({
                        'question_id': qa.id,
                        'dominant_emotion': qa.dominant_emotion,
                        'confidence': float(qa.combined_emotion_confidence) if qa.combined_emotion_confidence else 0.0,
                        'timestamp': qa.timestamp.isoformat() if qa.timestamp else None
                    })

            emotion_session.emotion_timeline = json.dumps(emotion_timeline)
            emotion_session.emotion_data = json.dumps(emotions_dict)

            # Calculate emotion variance and stability
            if combined_emotions and len(combined_emotions) > 1:
                avg = sum(combined_emotions) / len(combined_emotions)
                variance = sum((x - avg) ** 2 for x in combined_emotions) / len(combined_emotions)
                emotion_session.emotion_variance = variance
                stability = 1.0 - min(variance, 1.0)
                emotion_session.emotion_stability = stability

            emotion_session.save()
            logger.info(f"✓ MANUAL AGGREGATION COMPLETE for {session_id}")

            return Response({
                'status': 'success',
                'message': 'Emotion aggregation completed',
                'emotion_session': {
                    'session_id': emotion_session.session_id,
                    'dominant_emotion': emotion_session.dominant_emotion,
                    'avg_emotion_confidence': emotion_session.avg_emotion_confidence,
                    'qa_count': len(all_qas)
                }
            }, status=status.HTTP_200_OK)

        except InterviewSession.DoesNotExist:
            return Response({
                'status': 'error',
                'message': 'Session not found'
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.exception(f"Error in TriggerEmotionAggregationView: {e}")
            return Response({
                'status': 'error',
                'message': 'Failed to aggregate emotions',
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



# ============================================================================================================================================


import json
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render, redirect
from django.utils import timezone
from .models import candidate, ProctoringViolation
import base64

# Lazy initialization of face detector - initialized on first use
face_detector = None


def get_face_detector():
    """Lazy load face detector to avoid TensorFlow initialization at startup.

    Returns the `SimpleFaceDetector` instance (initializes on first use).
    This is a pure utility function and should not be decorated as a view.
    """
    global face_detector
    if face_detector is None:
        from .face_recognition_utils import SimpleFaceDetector
        face_detector = SimpleFaceDetector()
    return face_detector


def get_face_detector_view(request):
    """HTTP view wrapper around `get_face_detector` for the URL endpoint.

    This keeps the internal utility `get_face_detector()` free of view
    semantics so other code can call it without passing a `request`.
    """
    try:
        detector = get_face_detector()
        return JsonResponse({
            "status": "initialized",
            "message": "Face detector initialized",
            "timestamp": datetime.datetime.now().isoformat()
        }, status=200)
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=503)


@csrf_exempt
def proctoring_health_check(request):
    """Health check endpoint for proctoring system - verifies backend is responsive"""
    if request.method == 'GET':
        try:
            # Try to import face_recognition to verify dependencies
            import face_recognition

            # Try to get the face detector - this will initialize if needed
            detector = get_face_detector()

            return JsonResponse({
                "status": "healthy",
                "message": "Proctoring backend is operational",
                "services": {
                    "face_recognition": "available",
                    "detector": "initialized",
                    "timestamp": datetime.datetime.now().isoformat()
                }
            }, status=200)

        except ImportError as e:
            logger.error(f"Missing dependency for proctoring: {e}")
            return JsonResponse({
                "status": "unhealthy",
                "message": "Required library not installed",
                "error": str(e),
                "services": {
                    "face_recognition": "missing"
                }
            }, status=503)

        except Exception as e:
            logger.error(f"Proctoring health check failed: {e}")
            return JsonResponse({
                "status": "unhealthy",
                "message": str(e),
                "error": type(e).__name__
            }, status=503)

    return JsonResponse({
        "status": "error",
        "message": "Only GET method allowed"
    }, status=405)


@csrf_exempt
def detect_faces_api(request):
    """API endpoint for face detection"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            image_data = data.get('image_data')

            if not image_data:
                return JsonResponse({"success": False, "message": "No image data provided"})

            detector = get_face_detector()
            result = detector.detect_faces(image_data)
            return JsonResponse(result)

        except Exception as e:
            return JsonResponse({"success": False, "message": str(e)})

    return JsonResponse({"success": False, "message": "Only POST method allowed"})


@csrf_exempt
def check_proctoring_api(request):
    """API endpoint for proctoring check with real face verification and violation detection"""
    if request.method == 'POST':
        try:
            # Safely parse JSON body with error handling for broken pipes
            try:
                # Log raw body for debugging (safe in dev only)
                raw_body = request.body.decode('utf-8', errors='replace') if request.body else ''
                print(f"[check_proctoring_api] Raw request body (truncated 1024): {raw_body[:1024]}")

                data = json.loads(request.body)
            except json.JSONDecodeError as e:
                print(f"❌ JSON parsing error: {e}")
                return JsonResponse({
                    "success": False,
                    "message": "Invalid JSON data",
                    "raw_body": raw_body
                }, status=400)
            except Exception as e:
                print(f"❌ Request body error (possible client disconnect): {e}")
                return JsonResponse({
                    "success": False,
                    "message": "Request processing error",
                    "error": str(e)
                }, status=400)

            # Validate required fields
            # Defensive handling: if JSON isn't a dict, fail clearly
            if not isinstance(data, dict):
                return JsonResponse({"success": False, "message": "JSON payload must be an object"}, status=400)

            image_data = (data.get('image_data') or '').strip()
            candidate_id = data.get('candidate_id')
            violation_type = data.get('violation_type', None)  # Client-side violation type
            violation_message = data.get('violation_message', 'No details provided')  # Client-side violation message

            # Check if this is a violation-only request (no image for proctoring check)
            is_violation_only = not image_data and violation_type is not None

            # Check image size to prevent processing large payloads
            if not image_data and not is_violation_only:
                print(
                    f"[check_proctoring_api] Missing image_data and not a violation-only request. Received keys: {list(data.keys())}")
                return JsonResponse({
                    "success": False,
                    "message": "Image data is required for proctoring check",
                    "received_keys": list(data.keys())
                }, status=400)

            if not candidate_id or candidate_id == 0:
                print(
                    f"[check_proctoring_api] Missing or invalid candidate_id (0). Received payload keys: {list(data.keys())}")
                return JsonResponse({
                    "success": False,
                    "message": "Valid Candidate ID is required",
                    "received_keys": list(data.keys()),
                    "raw_body_preview": raw_body[:512]
                }, status=400)

            # Limit image data size (max 2MB base64)
            if len(image_data) > 2 * 1024 * 1024:  # 2MB limit
                print(f"⚠️ Image data too large: {len(image_data)} bytes")
                return JsonResponse({
                    "success": False,
                    "message": "Image data is too large. Please check your camera settings."
                }, status=413)

            try:
                cand = candidate.objects.get(id=candidate_id)
            except candidate.DoesNotExist:
                return JsonResponse({
                    "success": False,
                    "message": "Candidate not found"
                }, status=404)

            # Get or create answer sheet for this candidate
            try:
                ans_sheet = candidate.objects.filter(id=cand.id,).latest('id')
            except candidate.DoesNotExist:
                # Create answer sheet if it doesn't exist
                ans_sheet = candidate.objects.create(
                    CANDIDATE=cand,
                    total_mark='0',
                    examstatus='ongoing',
                    no_of_unknown_person='0',
                    multiple_person='0'
                )

            detector = get_face_detector()

            # ==============================================================
            # STEP 0: SAVE CLIENT-SIDE VIOLATIONS (tab_hidden, window_switch, etc)
            # ==============================================================
            if violation_type:
                try:
                    ProctoringViolation.objects.create(
                    CANDIDATE=cand,
                        violation_type=violation_type,
                        details=violation_message,
                        timestamp=datetime.datetime.now()
                    )
                    print(f"🚨 Security Violation Recorded: {violation_type} - {violation_message}")
                except Exception as e:
                    print(f"Error recording {violation_type} violation: {e}")

            # If this is violation-only request, return early (no image data)
            if is_violation_only:
                return JsonResponse({
                    "success": True,
                    "violation_recorded": True,
                    "violation_type": violation_type,
                    "message": f"Security violation {violation_type} recorded successfully"
                })

            # ==============================================================
            # STEP 1: FACE VERIFICATION - Compare current face with registered photo
            # ==============================================================
            global _face_encoding_count, _max_concurrent_encodings

            face_comparison = None
            skip_face_check = False

            # Check if we're at capacity for concurrent face encodings
            with _face_encoding_lock:
                if _face_encoding_count >= _max_concurrent_encodings:
                    print(
                        f"⚠️ Face encoding queue full ({_face_encoding_count}/{_max_concurrent_encodings}). Skipping face check to prevent server overload.")
                    skip_face_check = True
                else:
                    _face_encoding_count += 1

            try:
                if not skip_face_check:
                    logger.info(
                        f"[API] Starting face comparison for candidate {candidate_id} ({_face_encoding_count}/{_max_concurrent_encodings} concurrent)")
                    print(f"[API] Starting face comparison for candidate {candidate_id}")

                    try:
                        face_comparison = detector._compare_with_registered(candidate_id, image_data)
                        logger.info(f"[API] Face comparison completed for candidate {candidate_id}")
                        print(f"[API] Face comparison completed for candidate {candidate_id}")
                    except Exception as fc_error:
                        logger.error(f"[API] Face comparison threw exception: {type(fc_error).__name__}: {fc_error}",
                                     exc_info=True)
                        print(f"[API] Face comparison threw exception: {fc_error}")
                        # Fallback - don't block on face comparison errors
                        face_comparison = {
                            'match': False,
                            'score': 0.0,
                            'method': 'face_comparison_error'
                        }
                else:
                    # Skip face check - return neutral result
                    face_comparison = {
                        'match': True,  # Don't penalize for skipped check
                        'score': 0.5,
                        'method': 'skipped_overload'
                    }
            finally:
                # Always decrement the counter when done
                with _face_encoding_lock:
                    if not skip_face_check and _face_encoding_count > 0:
                        _face_encoding_count -= 1

            face_match = face_comparison.get('match', False)
            comparison_method = face_comparison.get('method', 'none')
            match_score = face_comparison.get('score', 0.0)

            print(f"🔍 Face comparison result: Match={face_match}, Method={comparison_method}, Score={match_score:.3f}")

            # Track face mismatch violations - but don't block on first mismatch
            # Only create a violation record to accumulate count
            if not face_match:
                # Log face mismatch as warning, not blocking condition
                # Will check accumulated count later to block exam
                try:
                    ProctoringViolation.objects.create(
                        CANDIDATE=ans_sheet,
                        violation_type='face_mismatch',
                        details=f'Face does not match registered photo (Method: {comparison_method}, Match Score: {match_score:.3f})',
                        timestamp=datetime.datetime.now()
                    )
                except Exception as e:
                    print(f"Error creating face mismatch violation: {e}")
            else:
                # Face matched successfully
                print(f"✅ Face verification passed for candidate {candidate_id}")

            # ==============================================================
            # STEP 2: CHECK PROCTORING VIOLATIONS - Face detection, head movement, multiple persons
            # ==============================================================
            result = detector.check_proctoring(image_data, candidate_id)

            if not result.get("success"):
                return JsonResponse({
                    "success": False,
                    "message": f"Proctoring check failed: {result.get('message')}"
                })

            violations = result.get("violations", [])
            exam_blocked = False
            blocking_violation = None

            # ==============================================================
            # STEP 3: PROCESS VIOLATIONS AND SAVE TO DATABASE
            # ==============================================================
            for violation in violations:
                violation_type = violation['type']

                # Save screenshot
                screenshot_path = detector.save_screenshot(
                    image_data,
                    candidate_id,
                    violation_type
                )

                # Create violation record
                try:
                    ProctoringViolation.objects.create(
                        CANDIDATE=ans_sheet,
                        violation_type=violation_type,
                        details=violation.get('message', ''),
                        screenshot=screenshot_path,
                        timestamp=datetime.datetime.now()
                    )
                except Exception as e:
                    print(f"Error creating violation record: {e}")

                # ==============================================================
                # STEP 4: DETERMINE BLOCKING CONDITIONS
                # ==============================================================

                # Multiple faces - block on second occurrence (consistent with view_sample_question)
                if violation_type == 'multiple_faces':
                    try:
                        ans_sheets = candidate.objects.get(CANDIDATE=cand,)

                        # Check if we already incremented this counter in the last 5 seconds
                        # to prevent duplicate counting from rapid successive frames
                        recent_multiple_face_violation = ProctoringViolation.objects.filter(
                            ans_sheet=ans_sheets,
                            violation_type='multiple_faces',
                            timestamp__gte=datetime.datetime.now() - timedelta(seconds=5)
                        ).count()

                        # Only increment if this is the first violation or it's been more than 5 seconds
                        if recent_multiple_face_violation <= 1:  # Current one is just created above
                            current_count = int(ans_sheet.multiple_person) if ans_sheet.multiple_person and str(
                                ans_sheet.multiple_person).isdigit() else 0
                            current_count += 1
                            ans_sheet.multiple_person = current_count  # Store as integer, not string
                            ans_sheet.save()

                            print(f"📊 Multiple faces count incremented: {current_count} for candidate {candidate_id}")
                        else:
                            print(f"⏭️ Skipping duplicate multiple_faces increment (detected within 5 seconds)")

                        # Block only on second or more violations
                        current_count = int(ans_sheet.multiple_person) if ans_sheet.multiple_person and str(
                            ans_sheet.multiple_person).isdigit() else 0
                        if current_count >= 2:
                            exam_blocked = True
                            blocking_violation = {
                                "type": "multiple_faces",
                                "count": current_count,
                                "message": f"❌ EXAM BLOCKED! Multiple unauthorized persons detected {current_count} times. Exam access denied."
                            }
                    except Exception as e:
                        print(f"Error processing multiple_faces violation: {e}")

                # No face detected - block on second occurrence
                elif violation_type == 'no_face':
                    try:
                        # Check if we already incremented this counter in the last 5 seconds
                        # to prevent duplicate counting from rapid successive frames


                        ans_sheets = candidate.objects.get(id=cand.id)
                        recent_no_face_violation = ProctoringViolation.objects.filter(
                            CANDIDATE=cand.id,
                            violation_type='no_face',
                            timestamp__gte=datetime.datetime.now() - timedelta(seconds=5)
                        ).count()

                        # Only increment if this is the first violation or it's been more than 5 seconds
                        if recent_no_face_violation <= 1:  # Current one is just created above
                            current_count = int(
                                ans_sheet.no_of_unknown_person) if ans_sheet.no_of_unknown_person and str(
                                ans_sheet.no_of_unknown_person).isdigit() else 0
                            current_count += 1
                            ans_sheet.no_of_unknown_person = current_count  # Store as integer, not string
                            ans_sheet.save()

                            print(f"📊 No face count incremented: {current_count} for candidate {candidate_id}")
                        else:
                            print(f"⏭️ Skipping duplicate no_face increment (detected within 5 seconds)")

                        # Block on second or more violations
                        current_count = int(ans_sheet.no_of_unknown_person) if ans_sheet.no_of_unknown_person and str(
                            ans_sheet.no_of_unknown_person).isdigit() else 0
                        if current_count >= 2:
                            exam_blocked = True
                            blocking_violation = {
                                "type": "no_face",
                                "count": current_count,
                                "message": f"❌ EXAM BLOCKED! No face detected {current_count} times. Exam access denied."
                            }
                    except Exception as e:
                        print(f"Error processing no_face violation: {e}")

                # Head movement violations - track, debounce duplicates, and block on threshold
                elif violation_type == 'head_movement':
                    try:
                        print(f"⚠️ Head movement detected for candidate {candidate_id}")

                        # Ensure we have the answer_sheet instance for this candidate+schedule
                        ans_sheets = candidate.objects.get(id=cand.id,)

                        # Short debounce window to avoid duplicate counting from rapid frames
                        recent_head_move_short = ProctoringViolation.objects.filter(
                            CANDIDATE=cand.id,                            violation_type='head_movement',
                            timestamp__gte=datetime.datetime.now() - timedelta(seconds=5)
                        ).count()

                        if recent_head_move_short > 1:
                            # Skip duplicate processing for near-identical frames
                            print(f"⏭️ Skipping duplicate head_movement event (within 5s) for {candidate_id}")
                        else:
                            # Count head movements within a reasonable window (e.g., 3 minutes)
                            recent_window_minutes = 3
                            recent_head_move_count = ProctoringViolation.objects.filter(
                                CANDIDATE=cand.id,
                                violation_type='head_movement',
                                timestamp__gte=datetime.datetime.now() - timedelta(minutes=recent_window_minutes)
                            ).count()

                            print(
                                f"📊 Head movement count in last {recent_window_minutes} minutes: {recent_head_move_count} for candidate {candidate_id}")

                            # Thresholds: allow occasional movement, block if repeated frequently
                            HEAD_MOVE_BLOCK_THRESHOLD = 10  # block if 5+ events in the window

                            if recent_head_move_count >= HEAD_MOVE_BLOCK_THRESHOLD:
                                exam_blocked = True
                                blocking_violation = {
                                    "type": "head_movement",
                                    "count": recent_head_move_count,
                                    "message": f"❌ EXAM BLOCKED! Repeated head movement detected ({recent_head_move_count} times). Exam access denied."
                                }
                            else:
                                # Not blocking yet; just a warning entry for audit trail
                                print(
                                    f"⚠️ Head movement warning recorded ({recent_head_move_count}/{HEAD_MOVE_BLOCK_THRESHOLD}) for candidate {candidate_id}")
                    except Exception as e:
                        print(f"Error processing head_movement violation: {e}")

            # ==============================================================
            # STEP 5: RETURN RESPONSE - Include current violation counts
            # ==============================================================
            # Get current violation counts from answer_sheet
            try:
                current_no_face_count = int(ans_sheet.no_of_unknown_person) if ans_sheet.no_of_unknown_person and str(
                    ans_sheet.no_of_unknown_person).strip().isdigit() else 0
                current_multi_face_count = int(ans_sheet.multiple_person) if ans_sheet.multiple_person and str(
                    ans_sheet.multiple_person).strip().isdigit() else 0
            except (ValueError, TypeError, AttributeError):
                current_no_face_count = 0
                current_multi_face_count = 0

            if exam_blocked and blocking_violation:
                return JsonResponse({
                    "success": False,
                    "exam_blocked": True,
                    "violation_type": blocking_violation['type'],
                    "violation_count": blocking_violation.get('count', 0),
                    "no_face_count": current_no_face_count,
                    "multi_face_count": current_multi_face_count,
                    "message": blocking_violation['message']
                })

            # Return success with violation details and current counts
            # Include face verification info but don't block the exam
            ans_sheets = candidate.objects.get(id=cand.id,)

            face_mismatch_count = ProctoringViolation.objects.filter(
                CANDIDATE=ans_sheets,
                violation_type='face_mismatch'
            ).count()

            return JsonResponse({
                "success": True,
                "face_verified": face_match,
                "face_match_score": match_score,
                "comparison_method": comparison_method,
                "face_mismatch_count": face_mismatch_count,
                "violations_detected": len(violations),
                "violations": violations if violations else [],
                "heads_detected": result.get('heads_detected', 1),
                "no_face_count": current_no_face_count,
                "multi_face_count": current_multi_face_count,
                "client_violation_recorded": violation_type is not None,
                "client_violation_type": violation_type,
                "message": f"Proctoring check complete. Face verified: {face_match}. {len(violations)} potential issue(s) detected." if violations else f"Proctoring check passed. Face verified: {face_match}."
            })

        except candidate.DoesNotExist:
            return JsonResponse({
                "success": False,
                "message": "Candidate not found"
            })
        except (BrokenPipeError, ConnectionResetError) as e:
            # Client disconnected - don't log as error, just silently fail
            print(f"⚠️ Client disconnected during proctoring check: {type(e).__name__}")
            return JsonResponse({
                "success": False,
                "message": "Connection lost. Please refresh and try again."
            }, status=500)
        except Exception as e:
            # Log unexpected errors with full context
            import traceback
            error_msg = str(e)
            error_type = type(e).__name__
            tb = traceback.format_exc()

            logger.error(f"❌ Error in check_proctoring_api: {error_type}: {error_msg}", extra={
                'error_type': error_type,
                'error_msg': error_msg,
                'candidate_id': candidate_id if 'candidate_id' in locals() else 'unknown',
                'traceback': tb
            })
            print(f"❌ Error in check_proctoring_api: {error_type}: {error_msg}")
            print(f"Traceback: {tb}")

            return JsonResponse({
                "success": False,
                "message": "Proctoring check failed. Backend service encountered an error."
            }, status=500)

    return JsonResponse({
        "success": False,
        "message": "Only POST method allowed"
    }, status=405)


from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import base64
import os
from django.conf import settings
from .models import ProctoringViolation, candidate, student, exam
from django.contrib.auth.decorators import login_required, login_required, login_required, login_required


@login_required
def get_violation_stats(request):
    """Get violation statistics for dashboard"""
    try:
        student_obj = request.user.student_set.first()
        if not student_obj:
            return JsonResponse({'status': 'error', 'message': 'Student not found'})

        # Get candidate for current user
        cand_obj = candidate.objects.filter(STUDENT=student_obj).first()
        if not cand_obj:
            return JsonResponse({'status': 'error', 'message': 'No exam found'})

        # Get violations for this candidate
        violations = ProctoringViolation.objects.filter(ans_sheet__CANDIDATE=cand_obj)

        violation_summary = {
            'total_violations': violations.count(),
            'face_mismatch': violations.filter(violation_type='face_mismatch').count(),
            'multiple_faces': violations.filter(violation_type='multiple_faces').count(),
            'no_face': violations.filter(violation_type='no_face').count(),
            'head_movement': violations.filter(violation_type='head_movement').count(),
        }

        return JsonResponse({
            'status': 'success',
            'stats': violation_summary,
            'candidate_name': f"{cand_obj.STUDENT.first_name} {cand_obj.STUDENT.last_name}",
            'exam_status': cand_obj.status
        })

    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})


@login_required
def get_proctoring_summary(request, candidate_id=None):
    """Get detailed proctoring summary for admin"""
    try:
        if candidate_id:
            cand_obj = candidate.objects.get(id=candidate_id)
        else:
            # Get from request if student
            student_obj = request.user.student_set.first()
            if student_obj:
                cand_obj = candidate.objects.filter(STUDENT=student_obj).first()
            else:
                return JsonResponse({'status': 'error', 'message': 'Candidate not found'})

        if not cand_obj:
            return JsonResponse({'status': 'error', 'message': 'Candidate not found'})

        # Get all violations for this candidate
        violations = ProctoringViolation.objects.filter(ans_sheet__CANDIDATE=cand_obj).order_by('-timestamp')

        violation_list = []
        for violation in violations:
            violation_list.append({
                'id': violation.id,
                'type': violation.violation_type,
                'timestamp': violation.timestamp.isoformat(),
                'details': violation.details,
                'screenshot': violation.screenshot.url if violation.screenshot else None
            })

        # Calculate statistics
        total_violations = len(violation_list)

        # Group by type
        violations_by_type = {}
        for violation in violation_list:
            violation_type = violation['type']
            violations_by_type[violation_type] = violations_by_type.get(violation_type, 0) + 1

        return JsonResponse({
            'status': 'success',
            'candidate': {
                'id': cand_obj.id,
                'name': f"{cand_obj.STUDENT.first_name} {cand_obj.STUDENT.last_name}",
                'exam': cand_obj.EXAM.id if cand_obj.EXAM else None,
                'status': cand_obj.status
            },
            'violations': violation_list,
            'statistics': {
                'total': total_violations,
                'by_type': violations_by_type
            }
        })

    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})
@login_required(login_url='/')
@never_cache
def exam_terminated(request):
    """Display exam terminated page when exam is blocked due to violations."""
    violation_count = request.GET.get('violations', 'multiple')
    return render(request, 'candidate/exam_terminated.html', {
        'violation_count': violation_count,
        'message': '❌ EXAM BLOCKED! You have exceeded the maximum number of violations allowed. Your exam access has been denied.'
    })
