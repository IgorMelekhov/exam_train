import json
from django.http import JsonResponse
from django.core.signing import TimestampSigner
from django.middleware.csrf import get_token
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_str, force_bytes
from django.contrib.auth.hashers import make_password, check_password

from django.views.decorators.csrf import ensure_csrf_cookie

from api.models import User

signer = TimestampSigner(salt='extra_salt')

def is_auth(request):
    auth_header = request.headers.get('Authorization')
    if not auth_header:
        return None
    try:
        prefix, token = auth_header.split()
        if prefix != 'Bearer':
            return None
        decoded = force_str(urlsafe_base64_decode(token))
        email = signer.unsign(decoded, max_age=2142315)
        user = User.objects.filter(email=email).first() 
        return user
    except:
        return None
    

@ensure_csrf_cookie 
def get_csrf(request): 
    return JsonResponse({'X-CSRFToken': get_token(request)})


def register(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Метод запрещен'}, status=405)
    
    if is_auth(request):
        return JsonResponse({'error': 'Уже авторизован'}, status=403)
    
    try:
        data = json.loads(request.body)
    except:
        return JsonResponse({'error': 'Невалидный JSON'}, status=400)
    errors = {}
    username = data.get('username', '')
    email = data.get('email', '')
    password = data.get('password', '')
    
    if not username: errors['username'] = 'Имя пользователя обязательно'
    if not email: errors['email'] = 'Email обязателен'
    if not password: errors['password'] = 'Пароль обязателен'
    else:
        if not any(c.isdigit() for c in password): errors['password'] = 'Нужна цифра'
        if not any(c.islower() for c in password): errors['password'] = 'Нужна маленькая буква'
        if not any(c.isupper() for c in password): errors['password'] = 'Нужна большая буква'
        
    if User.objects.filter(email=email).exists():
        errors['email'] = 'Email уже существует'
        
    if errors:
        return JsonResponse({'errors': errors}, status=400)

    hashed_password = make_password(password)
    user = User.objects.create(username=username, email=email, password=hashed_password)
    token = urlsafe_base64_encode(force_bytes(signer.sign(user.email)))
    
    return JsonResponse({
        'message': 'Пользователь создан',
        'token': token
    }, status=201)


def login(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Метод не разрешен'}, status=405)
    if is_auth(request):
        return JsonResponse({'error': 'Уже авторизованы'}, status=403)
    
    try:
        data = json.loads(request.body)
    except:
        return JsonResponse({'error': 'Невалидный JSON'}, status=400)
    
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return JsonResponse({'error': 'Email и пароль обязательны'}, status=400)
    
    user = User.objects.filter(email=email).first()
    
    if not user or not check_password(password, user.password):
        return JsonResponse({'error': 'Неверный email или пароль'}, status=401)
        
    token = urlsafe_base64_encode(force_bytes(signer.sign(user.email)))
    
    return JsonResponse({
        'message': 'Успешный вход',
        'token': token
    })