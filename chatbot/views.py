
import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST


@ensure_csrf_cookie
def chat_home(request):
    return render(request, "chatbot/index.html")


def get_bot_reply(message):
    text = message.lower().strip()

    # Greetings
    if any(word in text for word in ["hello", "hi", "hey", "ሰላም"]):
        return (
            "Hello! ሰላም! How can I help you? "
            "እንዴት ልርዳህ?"
        )

    # Python questions
    elif "python" in text:
        return (
            "Python is a popular programming language. "
            "Python ታዋቂ የፕሮግራሚንግ ቋንቋ ነው።"
        )

    # Django questions
    elif "django" in text:
        return (
            "Django is a Python web framework used to build websites. "
            "Django ድረ-ገጾችን ለመገንባት የሚያገለግል "
            "የPython framework ነው።"
        )

    # HTML questions
    elif "html" in text:
        return (
            "HTML structures web pages. "
            "HTML የድረ-ገጽን መዋቅር ይፈጥራል።"
        )

    # CSS questions
    elif "css" in text:
        return (
            "CSS styles web pages. "
            "CSS የድረ-ገጽን ውበትና አቀማመጥ ይቆጣጠራል።"
        )

    # JavaScript questions
    elif "javascript" in text:
        return (
            "JavaScript adds interactivity to websites. "
            "JavaScript ድረ-ገጾችን ተግባቢ ያደርጋል።"
        )

    # Help requests
    elif "help" in text or "እርዳታ" in text:
        return (
            "I can answer basic questions about Python, Django, "
            "HTML, CSS, and JavaScript. "
            "ስለ Python, Django, HTML, CSS እና JavaScript "
            "መሠረታዊ ጥያቄዎችን መመለስ እችላለሁ።"
        )

    # Unknown questions
    else:
        return (
            "I don't know that answer yet. Please ask about Python, "
            "Django, HTML, CSS, or JavaScript. "
            "ይህን ጥያቄ ገና መመለስ አልችልም። "
            "ስለ Python ወይም Django ጠይቀኝ።"
        )


@require_POST
def chat_api(request):
    try:
        data = json.loads(request.body)
        message = data.get("message", "")

        if not isinstance(message, str):
            return JsonResponse(
                {"reply": "Message must be text."},
                status=400,
            )

        message = message.strip()

    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse(
            {"reply": "Invalid message."},
            status=400,
        )

    if not message:
        return JsonResponse(
            {"reply": "Please enter a message. / እባክህ መልዕክት ጻፍ።"},
            status=400,
        )

    reply = get_bot_reply(message)

    return JsonResponse({"reply": reply})
