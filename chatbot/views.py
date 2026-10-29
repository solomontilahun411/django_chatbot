
import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import ensure_csrf_cookie


@ensure_csrf_cookie
def chat_home(request):
    return render(request, "chatbot/index.html")


@require_POST
def chat_api(request):
    try:
        data = json.loads(request.body)
        message = data.get("message", "").strip()
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse(
            {"reply": "Invalid message. / የተሳሳተ መልዕክት።"},
            status=400,
        )

    if not message:
        return JsonResponse(
            {"reply": "Please enter a message. / እባክህ መልዕክት ጻፍ።"},
            status=400,
        )

    text = message.lower()

    if "ሰላም" in text or "hello" in text or "hi" in text:
        reply = "ሰላም! Hello! How can I help you?"
    elif "django" in text:
        reply = (
            "Django is a Python web framework. "
            "Django በPython የተሠራ web framework ነው።"
        )
    elif "python" in text:
        reply = (
            "Python is a programming language. "
            "Python የፕሮግራሚንግ ቋንቋ ነው።"
        )
    else:
        reply = (
            "I am EthioBot. I don't know that answer yet. "
            "እባክህ በሌላ መንገድ ጠይቀኝ።"
        )

    return JsonResponse({"reply": reply})
