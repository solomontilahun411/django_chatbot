
import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from .models import ChatMessage


@ensure_csrf_cookie
def chat_home(request):
    chat_messages = list(
        ChatMessage.objects.order_by("-created_at")[:50]
    )

    chat_messages.reverse()

    return render(
        request,
        "chatbot/index.html",
        {"chat_messages": chat_messages}
    )


def get_bot_reply(message):
    text = message.lower().strip()

    if any(word in text for word in ["hello", "hi", "hey", "ሰላም"]):
        return "Hello! ሰላም! How can I help you?"

    elif "python" in text:
        return "Python is a popular programming language."

    elif "django" in text:
        return "Django is a Python web framework."

    elif "html" in text:
        return "HTML structures web pages."

    elif "css" in text:
        return "CSS styles web pages."

    elif "javascript" in text:
        return "JavaScript adds interactivity to websites."

    elif "help" in text or "እርዳታ" in text:
        return "I can help with Python, Django, HTML, CSS, and JavaScript."

    else:
        return "I don't know that answer yet. Please ask about Python, Django, HTML, CSS, or JavaScript."


@require_POST
def chat_api(request):
    try:
        data = json.loads(request.body)
        message = data.get("message", "")

        if not isinstance(message, str):
            return JsonResponse(
                {"reply": "Message must be text."},
                status=400
            )

        message = message.strip()

    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse(
            {"reply": "Invalid message."},
            status=400
        )

    if not message:
        return JsonResponse(
            {"reply": "Please enter a message."},
            status=400
        )

    reply = get_bot_reply(message)

    ChatMessage.objects.create(
        user_message=message,
        bot_response=reply
    )

    return JsonResponse({
        "reply": reply,
        "bot_response": reply
    })
