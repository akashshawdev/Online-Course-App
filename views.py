from django.shortcuts import render, get_object_or_404
from django.http import HttpResponseRedirect
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from .models import Course, Enrollment, Question, Choice, Submission


def registration_request(request):
    context = {}
    if request.method == 'GET':
        return render(request, 'onlinecourse/user_registration_bootstrap.html', context)
    elif request.method == 'POST':
        username = request.POST['username']
        password = request.POST['psw']
        first_name = request.POST['firstname']
        last_name = request.POST['lastname']
        from django.contrib.auth.models import User
        user_exist = False
        try:
            User.objects.get(username=username)
            user_exist = True
        except Exception:
            pass
        if not user_exist:
            user = User.objects.create_user(
                username=username,
                first_name=first_name,
                last_name=last_name,
                password=password,
            )
            from django.contrib.auth import login
            login(request, user)
            return HttpResponseRedirect(reverse(index))
        else:
            context['message'] = "User already exists."
            return render(request, 'onlinecourse/user_registration_bootstrap.html', context)


def login_request(request):
    context = {}
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['psw']
        from django.contrib.auth import authenticate, login
        user = authenticate(username=username, password=password)
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse(index))
        else:
            context['message'] = "Invalid username or password."
            return render(request, 'onlinecourse/user_login_bootstrap.html', context)
    else:
        return render(request, 'onlinecourse/user_login_bootstrap.html', context)


def logout_request(request):
    from django.contrib.auth import logout
    logout(request)
    return HttpResponseRedirect(reverse(index))


def index(request):
    courses = Course.objects.all()
    context = {
        "course_list": courses,
    }
    return render(request, 'onlinecourse/course_list_bootstrap.html', context)


def enroll(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    user = request.user

    is_enrolled = Enrollment.objects.filter(user=user, course=course).exists()
    if not is_enrolled and user.is_authenticated:
        Enrollment.objects.create(user=user, course=course, mode='honor')
        course.total_enrollment += 1
        course.save()

    return HttpResponseRedirect(reverse('onlinecourse:course_details', args=(course.id,)))


@login_required
def course_details(request, course_id):
    context = {}
    course = get_object_or_404(Course, pk=course_id)
    context['course'] = course
    try:
        Enrollment.objects.get(user=request.user, course=course)
        context['is_enrolled'] = True
    except Exception:
        context['is_enrolled'] = False
    return render(request, 'onlinecourse/course_details_bootstrap.html', context)


@login_required
def submit(request, course_id):
    """
    Submit exam: create a Submission, record all selected choices.
    """
    user = request.user
    course = get_object_or_404(Course, pk=course_id)

    # Get the enrollment for this user and course
    enrollment = Enrollment.objects.get(user=user, course=course)

    # Create a new submission linked to the enrollment
    submission = Submission.objects.create(enrollment=enrollment)

    # Collect all selected choice IDs from the POST data
    submitted_answers = []
    for key, values in request.POST.items():
        if key.startswith('choice'):
            for value in request.POST.getlist(key):
                submitted_answers.append(int(value))

    # Add the selected choices to the submission
    selected_choices = Choice.objects.filter(id__in=submitted_answers)
    submission.choices.set(selected_choices)
    submission.save()

    return HttpResponseRedirect(
        reverse('onlinecourse:show_exam_result', args=(course_id, submission.id))
    )


@login_required
def show_exam_result(request, course_id, submission_id):
    """
    Display exam results: calculate total score and pass/fail status.
    """
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(Submission, pk=submission_id)

    # Get all selected choice IDs for this submission
    selected_ids = submission.choices.values_list('id', flat=True)

    # Get all questions for this course
    questions = Question.objects.filter(course=course)

    # Calculate total score
    total_score = 0
    for question in questions:
        if question.is_get_score(selected_ids):
            total_score += question.grade

    # Total possible score
    total_possible = sum(q.grade for q in questions)

    context = {
        'course': course,
        'submission': submission,
        'selected_ids': selected_ids,
        'questions': questions,
        'total_score': total_score,
        'total_possible': total_possible,
        'passed': total_score >= total_possible * 0.8,  # 80% to pass
    }

    return render(request, 'onlinecourse/exam_result_bootstrap.html', context)
