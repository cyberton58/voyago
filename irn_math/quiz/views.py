import json
from datetime import timedelta
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from .bank import questions
from .models import QuizRun, SavedAttempt

def home(request):
    return render(request, "quiz/home.html")

def start(request):
    if request.method != "POST":
        return redirect("home")
    first = request.POST.get("first_name", "").strip()
    last = request.POST.get("last_name", "").strip()
    try:
        variant = int(request.POST.get("variant", "1"))
    except ValueError:
        return HttpResponseBadRequest("Variant noto‘g‘ri")
    if not first or not last or len(first)>60 or len(last)>60 or variant not in range(1,6):
        return HttpResponseBadRequest("Ism, familiya va variantni tekshiring")
    run=QuizRun.objects.create(first_name=first, last_name=last, variant=variant)
    return redirect("quiz", run_id=run.id)

def quiz(request, run_id):
    run=get_object_or_404(QuizRun, pk=run_id, completed=False)
    remaining=max(0,int((run.started_at+timedelta(minutes=90)-timezone.now()).total_seconds()))
    if not remaining:
        run.completed=True; run.completed_at=timezone.now(); run.elapsed_seconds=5400; run.save()
        return redirect("leaderboard")
    return render(request,"quiz/test.html",{"run":run,"questions":questions(run.variant),"remaining":remaining})

def submit(request, run_id):
    if request.method != "POST":
        return redirect("home")
    run=get_object_or_404(QuizRun,pk=run_id,completed=False)
    now=timezone.now()
    if now > run.started_at + timedelta(minutes=90):
        run.completed=True; run.completed_at=now; run.elapsed_seconds=90*60; run.save()
        return redirect("leaderboard")
    bank=questions(run.variant)
    try:
        answers=json.loads(request.POST.get("answers","{}"))
        if not isinstance(answers,dict): raise ValueError
    except (ValueError,TypeError):
        return HttpResponseBadRequest("Javoblar formati noto‘g‘ri")
    score=sum(1 for q in bank if str(answers.get(str(q["number"]),""))==q["answer"])
    run.score=score
    run.elapsed_seconds=min(90*60,max(0,int((now-run.started_at).total_seconds())))
    run.completed_at=now; run.completed=True; run.save()
    SavedAttempt.objects.create(run=run,answers=answers)
    return redirect("leaderboard")

def leaderboard(request):
    rows=QuizRun.objects.filter(completed=True).order_by("-score","elapsed_seconds","completed_at")[:50]
    return render(request,"quiz/leaderboard.html",{"rows":rows})
