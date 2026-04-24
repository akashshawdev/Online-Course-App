from django.urls import path
from . import views

app_name = 'onlinecourse'

urlpatterns = [
    # Home / course list
    path(route='', view=views.index, name='index'),

    # Auth
    path(route='registration/', view=views.registration_request, name='registration'),
    path(route='login/', view=views.login_request, name='login'),
    path(route='logout/', view=views.logout_request, name='logout'),

    # Course actions
    path(route='<int:course_id>/enroll/', view=views.enroll, name='enroll'),
    path(route='<int:course_id>/', view=views.course_details, name='course_details'),

    # Exam: submit answers and view results
    path(route='<int:course_id>/submit/', view=views.submit, name='submit'),
    path(
        route='<int:course_id>/submission/<int:submission_id>/result/',
        view=views.show_exam_result,
        name='show_exam_result'
    ),
]
