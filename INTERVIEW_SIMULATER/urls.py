"""INTERVIEW_SIMULATER URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/2.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path

from INTERVIEW_NAVIGATOR import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    path('',views.mainhome),
    path('logout',views.logout),
    path('register_company',views.register_company),
    path('register_company_post',views.register_company_post),
    path('register_student',views.register_student),
    path('register_student_post',views.register_student_post),
    path('changepassword',views.changepassword),
    path('changepasswordpost',views.changepasswordpost),
    path('review/<id>',views.review),
    path('sendreply',views.sendreply),
    path('viewandverifycompany',views.viewandverifycompany),
    path('viewverifiedcompany',views.viewverifiedcompany),
    path('log',views.log),
    path('logpost',views.logpost),
    path('adminhome',views.adminhome),
    path('admin_dashboard',views.adminhome),
    path('approve_company/<id>',views.approve_company),
    path('reject_company/<id>',views.reject_company),
    path('view_candidate', views.view_candidate),
    path('viewcomplaint',views.viewcomplaint),
    path('company_view_rating_review',views.company_view_rating_review),
    path('sendreply/<id>',views.sendreply),
    path('sendreplypost/<id>',views.sendreplypost),
    path('admin_add_qualification',views.admin_add_qualification),
    path('admin_add_qualification_post',views.admin_add_qualification_post),
    path('remove_qualification/<id>',views.remove_qualification),
    path('remove_qualification/<id>',views.remove_qualification),


    #################       company
    path('home', views.home),
    path('add_vacancy', views.add_vacancy),
    path('add_vacancy_post', views.add_vacancy_post),
    path('view_vacancy', views.view_vacancy),
    path('edit_vacancy/<id>', views.edit_vacancy),
    path('edit_vacancy_post/<id>', views.edit_vacancy_post),
    path('delete_vacancy/<id>', views.delete_vacancy),
    path('add_question/<id>', views.add_question),
    path('add_question_post/<id>',views.add_question_post),
    path('view_questions/<id>', views.view_questions),
    path('edit_questions/<id>', views.edit_questions),
    path('edit_questions_post/<id>', views.edit_questions_post),
    path('delete_questions/<id>', views.delete_questions),
    path('add_qualification/<id>', views.add_qualification),
    path('add_qualification_form/<qualification_id>/<vacancy_id>', views.add_qualification_form),
    path('remove_qualification_/<id>', views.remove_qualification_),
    path('company_change_password', views.company_change_password),
    path('company_change_password_post', views.company_change_password_post),
    path('view_applied_candidate/<id>', views.view_applied_candidate),
    path('schedule_test/<id>', views.schedule_test),
    path('schedule_test_post/<id>', views.schedule_test_post),
    path('schedule_interview/<id>', views.schedule_interview),
    path('schedule_interview_post/<id>', views.schedule_interview_post),
    path('select_candidate/<id>', views.select_candidate),
    path('company_view_profile', views.company_view_profile),
    path('update_company_profile', views.update_company_profile),
    path('company_update_profile', views.update_company_profile),
    path('candidate_profile', views.candidate_profile),
    path('candidate_update_profile', views.update_candidate_profile),
    path('update_candidate_profile', views.update_candidate_profile),


    path('forgotpassword',views.forgotpassword),
    path('forgotpasswordbuttonclick',views.forgotpasswordbuttonclick),
    path('otp',views.otp),
    path('otpbuttonclick',views.otpbuttonclick),
    path('forgotpswdpswed',views.forgotpswdpswed),
    path('forgotpswdpswedbuttonclick',views.forgotpswdpswedbuttonclick),
    path('student_home',views.student_home),
    path('view_applied_exam',views.student_home),
    path('register_student',views.register_student),
    path('register_student_post',views.register_student_post),

    path('candidate_view_company', views.candidate_view_company),
    path('candidate_view_vaccancy/<id>', views.candidate_view_vaccancy),
    path('upload_resume/<id>', views.upload_resume),
    path('upload_resume_post/<id>', views.upload_resume_post),
    path('view_applied_list', views.view_applied_list),
    path('view_shortlisted_list', views.view_shortlisted_list),
    path('view_selected_list', views.view_selected_list),
    path('candidate_change_password', views.candidate_change_password),
    path('candidate_change_password_post', views.candidate_change_password_post),
    path('send_complaint', views.send_complaint),
    path('send_complaint_post', views.send_complaint_post),
    path('view_reply', views.view_reply),
    path('send_rating_review/<id>', views.send_rating_review),
    path('send_rating_review_post/<id>', views.send_rating_review_post),
    path('view_exam_date/<id>', views.view_exam_date),
    path('view_sample_question/<id>', views.view_sample_question),
    path('handle_post/<id>', views.handle_post),
    path('get_requirements/<vacancy_id>/', views.get_requirements),
    path('admin_add_skill_post',views.admin_add_skill_post),

    path('get_face_detector', views.get_face_detector_view),
    path('detect_faces_api', views.detect_faces_api),
    path('check_proctoring_api', views.check_proctoring_api),
    path('proctoring_health_check', views.proctoring_health_check),
    path('view_sample_question/<id>', views.view_sample_question),
    path('handle_post/<id>', views.handle_post),
    path('get_violations_api', views.get_violation_stats),
    path('exam-terminated/', views.exam_terminated),



    path('mockinterview', views.mockinterview),
    path('api/start_session/', views.StartSessionView.as_view(), name='start_session'),
    path('api/generate_questions/', views.GenerateQuestionsView.as_view(), name='generate_questions'),
    path('api/submit_qa/', views.SubmitQAView.as_view(), name='submit_qa'),
    path('api/session/<str:session_id>/analytics/', views.SessionAnalyticsView.as_view(), name='session_analytics'),
    path('api/end_session/<str:session_id>/', views.EndSessionView.as_view(), name='end_session'),
    path('api/sessions/active_roles/', views.ActiveRolesView.as_view(), name='active_roles'),
    path('api/sessions/stop_all/', views.StopAllSessionsView.as_view(), name='stop_all_sessions'),
    path('api/health/', views.HealthCheckView.as_view(), name='health_check'),
    path('api/deepface_health/', views.deepface_health, name='deepface_health'),
    path('api/face_analyze/', views.face_analyze, name='face_analyze'),
    path('api/emotions/save/', views.SaveEmotionSessionView.as_view(), name='save_emotion_session'),
    path('api/emotions/session/<str:session_id>/', views.GetEmotionSessionView.as_view(), name='get_emotion_session'),
    path('api/emotions/all/', views.GetAllEmotionsView.as_view(), name='get_all_emotions'),
    path('api/emotions/session/<str:session_id>/delete/', views.DeleteEmotionSessionView.as_view(),
         name='delete_emotion_session'),
    path('api/emotions/aggregate/<str:session_id>/', views.TriggerEmotionAggregationView.as_view(),
         name='trigger_emotion_aggregation'),
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)