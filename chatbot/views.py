from django.core.mail import message
import requests
import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST, require_GET
from django.db.models import Q
from django.utils import timezone

from .models import ChatMessage, Conversation

def get_ollama_response(user_message):
    url = "http://localhost:11434/api/chat"

    data = {
        "model": "llama3.2:1b",
        "messages": [
            {
                "role": "user",
                "content": user_message
            }
        ],
        "stream": True,
        "keep_alive": "10m"
    }

    response = requests.post(
        url,
        json=data,
        stream=True,
        timeout=120
    )

    response.raise_for_status()

    for line in response.iter_lines():
        if line:
            result = json.loads(line)
            content = result.get("message", {}).get("content", "")

            if content:
                yield content

def get_user_conversations(request):
    if request.user.is_authenticated:
        return Conversation.objects.filter(user=request.user)

    if not request.session.session_key:
        request.session.save()

    return Conversation.objects.filter(
        user__isnull=True,
        session_key=request.session.session_key
    )


def create_conversation(request, title="New Chat"):
    if request.user.is_authenticated:
        return Conversation.objects.create(
            user=request.user,
            title=title
        )

    if not request.session.session_key:
        request.session.save()

    return Conversation.objects.create(
        session_key=request.session.session_key,
        title=title
    )


@ensure_csrf_cookie
def chat_home(request):
    conversations = get_user_conversations(request).order_by("-updated_at")
    conversation_list = list(conversations)

    active_conversation = None
    conversation_id = request.GET.get("conversation")

    if conversation_id:
        active_conversation = conversations.filter(
            id=conversation_id
        ).first()

    if active_conversation is None and conversation_list:
        active_conversation = conversation_list[0]

    chat_messages = []

    if active_conversation:
        chat_messages = active_conversation.messages.order_by("created_at")

    return render(
        request,
        "chatbot/index.html",
        {
            "conversations": conversation_list,
            "active_conversation": active_conversation,
            "chat_messages": chat_messages
        }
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
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"reply": "Invalid message."}, status=400)

    if not isinstance(message, str):
        return JsonResponse({"reply": "Message must be text."}, status=400)

    message = message.strip()

    if not message:
        return JsonResponse({"reply": "Please enter a message."}, status=400)

    conversation_id = data.get("conversation_id")

    if conversation_id:
        conversation = get_user_conversations(request).filter(
            id=conversation_id
        ).first()

        if conversation is None:
            return JsonResponse({"reply": "Conversation not found."}, status=404)
    else:
        conversation = create_conversation(request, message[:50])

    if conversation.title == "New Chat":
        conversation.title = message[:50]

    try:
        reply = get_ollama_response(message)
    except requests.RequestException:
        return JsonResponse(
            {"reply": "AI server is unavailable. Please try again."},
            status=503
        )
    except (KeyError, TypeError, ValueError):
        return JsonResponse(
            {"reply": "AI returned an invalid response."},
            status=502
        )
    ChatMessage.objects.create(
        conversation=conversation,
        user_message=message,
        bot_response=reply
    )

    conversation.updated_at = timezone.now()
    conversation.save(update_fields=["title", "updated_at"])

    return JsonResponse({
        "reply": reply,
        "bot_response": reply,
        "conversation_id": conversation.id,
        "title": conversation.title
    })


@require_POST
def new_chat_api(request):
    conversation = create_conversation(request)

    return JsonResponse({
        "id": conversation.id,
        "title": conversation.title
    })


@require_GET
def history_api(request):
    conversations = get_user_conversations(request).order_by("-updated_at")

    query = request.GET.get("q", "").strip()

    if query:
        conversations = conversations.filter(
            Q(title__icontains=query)
            | Q(messages__user_message__icontains=query)
            | Q(messages__bot_response__icontains=query)
        ).distinct()

    results = [
        {
            "id": item.id,
            "title": item.title,
            "updated_at": item.updated_at.isoformat()
        }
        for item in conversations
    ]

    return JsonResponse({"conversations": results})


@require_GET
def open_conversation_api(request, conversation_id):
    conversation = get_user_conversations(request).filter(
        id=conversation_id
    ).first()

    if conversation is None:
        return JsonResponse({"error": "Conversation not found."}, status=404)

    messages = [
        {
            "user_message": item.user_message,
            "bot_response": item.bot_response
        }
        for item in conversation.messages.order_by("created_at")
    ]

    return JsonResponse({
        "id": conversation.id,
        "title": conversation.title,
        "messages": messages
    })


@require_POST
def delete_conversation_api(request, conversation_id):
    conversation = get_user_conversations(request).filter(
        id=conversation_id
    ).first()

    if conversation is None:
        return JsonResponse({"error": "Conversation not found."}, status=404)

    conversation.delete()

    return JsonResponse({"success": True})
