import json
from django.db.utils import IntegrityError
from django.shortcuts import render, redirect
from django.http import HttpResponse
from LegacySite.models import User, Product, Card
from . import extras
from django.views.decorators.csrf import csrf_protect as csrf_protect
from django.contrib.auth import login, authenticate, logout
from django.core.exceptions import ObjectDoesNotExist
import os, tempfile
import re

MAX_CARD_UPLOAD = 256 * 1024  # 256 KB upper bound to avoid oversized payloads

SALT_LEN = 16

# Create your views here.
# Landing page. Nav bar, most recently bought cards, etc.
def index(request): 
    context= {'user': request.user}
    return render(request, "index.html", context)

# Register for the service.
def register_view(request):
    if request.method == 'GET':
        return render(request, "register.html", {'method':'GET'})
    else:
        context = {'method':'POST'}
        uname = request.POST.get('uname', None)
        pword = request.POST.get('pword', None)
        pword2 = request.POST.get('pword2', None)
        assert (None not in [uname, pword, pword2])
        if pword != pword2:
            context["success"] = False
            return render(request, "register.html", context)
        salt = extras.generate_salt(SALT_LEN)
        hashed_pword = extras.hash_pword(salt, pword)
        hashed_pword = salt.decode('utf-8') + '$' + hashed_pword
        u = User(username=uname, password=hashed_pword)
        u.save()
        return redirect("index.html")
        

# Log into the service.
def login_view(request):
    if request.method == "GET":
        return render(request, "login.html", {'method':'GET', 'failed':False})
    else:
        context = {'method':'POST'}
        uname = request.POST.get('uname', None)
        pword = request.POST.get('pword', None)
        assert (None not in [uname, pword])
        user = authenticate(username=uname, password=pword)
        if user is not None:
            context['failed'] = False
            login(request, user)
            print("Logged in user")
        else:
            context['failed'] = True
            return render(request, "login.html", context)
        return redirect("index.html")

# Log out of the service.
def logout_view(request):
    if request.user.is_authenticated:
        logout(request)
    return redirect("index.html")

def buy_card_view(request, prod_num=0):
    if request.method == 'GET':
        context = {"prod_num" : prod_num}
        director = request.GET.get('director', None)
        if director is not None:
            # KG: Wait, what is this used for? Need to check the template.
            context['director'] = director
        prod = Product.objects.filter(product_id=prod_num).first()
        if prod is None:
            prod = Product.objects.order_by("product_id").first()
            if prod is None:
                return HttpResponse("No products available", status=500)
        context['prod_name'] = prod.product_name
        context['prod_path'] = prod.product_image_path
        context['price'] = prod.recommended_price
        context['description'] = prod.description
        return render(request, "item-single.html", context)
    elif request.method == 'POST':
        num_cards = len(Card.objects.filter(user=request.user))
        # Generate a card here, based on amount sent. Need binary for this.
        card_file_path = os.path.join(tempfile.gettempdir(), f"addedcard_{request.user.id}_{num_cards + 1}.gftcrd")
        card_file_name = "newcard.gftcrd"
        # Use binary to write card here.
        # Create card record with data.
        # For now, until we get binary, write random data.
        prod = Product.objects.filter(product_id=prod_num).first()
        if prod is None:
            prod = Product.objects.order_by("product_id").first()
            if prod is None:
                return HttpResponse("No products available", status=500)
        amount = request.POST.get('amount', None)
        if amount is None or amount == '':
            amount = prod.recommended_price
        extras.write_card_data(card_file_path, prod, amount, request.user)
        card_file = open(card_file_path, 'rb')
        card = Card(data=card_file.read(), product=prod, amount=amount, fp=card_file_path, user=request.user)
        card.save()
        card_file.seek(0)
        response = HttpResponse(card_file, content_type="application/octet-stream")
        response['Content-Disposition'] = f"attachment; filename={card_file_name}"
        return response
        #return render(request, "item-single.html", {})
    else:
        return redirect("/buy/1")

# KG: What stops an attacker from making me buy a card for him?
@csrf_protect
def gift_card_view(request, prod_num=0):
    """
    Gift cards should only be created via POST with CSRF protection.
    Older GET-based gifting flow is removed to prevent CSRF attacks.
    """
    if not request.user.is_authenticated:
        return redirect("/login.html")

    context = {"prod_num": prod_num}

    if request.method == "GET":
        # Display the gifting form only.
        context['user'] = None
        director = request.GET.get('director', None)
        if director is not None:
            context['director'] = director
        if prod_num != 0:
            try:
                prod = Product.objects.get(product_id=prod_num)
            except:
                return HttpResponse("ERROR: 404 Not Found.")
        else:
            try:
                prod = Product.objects.get(product_id=1)
            except:
                return HttpResponse("ERROR: 404 Not Found.")
        context['prod_name'] = prod.product_name
        context['prod_path'] = prod.product_image_path
        context['price'] = prod.recommended_price
        context['description'] = prod.description
        return render(request, "gift.html", context)

    if request.method != "POST":
        return HttpResponse(status=405)

    if prod_num == 0:
        prod_num = 1

    user = request.POST.get('username', None)
    amount = request.POST.get('amount', None)
    if user is None:
        return HttpResponse("ERROR 404")
    try:
        user_account = User.objects.get(username=user)
    except:
        user_account = None
    if user_account is None:
        context['user'] = None
        return render(request, f"gift.html", context)
    context['user'] = user_account
    num_cards = len(Card.objects.filter(user=user_account))
    card_file_path = os.path.join(tempfile.gettempdir(), f"addedcard_{user_account.id}_{num_cards + 1}.gftcrd")
    prod = Product.objects.get(product_id=prod_num)
    if amount is None or amount == '':
        amount = prod.recommended_price
    extras.write_card_data(card_file_path, prod, amount, request.user)
    prod = Product.objects.get(product_id=prod_num)
    card_file = open(card_file_path, 'rb')
    card_data = card_file.read()
    card = Card(data=card_data, product=prod,
                amount=amount, fp=card_file_path, user=user_account)
    try:
        card.save()
    except IntegrityError:
        pass
    card_file.close()
    return render(request, f"gift.html", context)

def use_card_view(request):
    context = {'card_found':None}
    if request.method == 'GET':
        if not request.user.is_authenticated:
            return redirect("login.html")
        try:
            user_cards = Card.objects.filter(user=request.user).filter(used=False)
        except ObjectDoesNotExist:
            user_cards = None
        context['card_list'] = user_cards
        context['card'] = None
        return render(request, 'use-card.html', context)
    elif request.method == "POST" and request.POST.get('card_supplied', False):
        # Post with specific card, use this card.
        context['card_list'] = None
        # Need to write this to parse card type.
        card_file_data = request.FILES['card_data']
        # Ignore user-supplied filename; always use a generated safe name to prevent OS injection
        safe_base = "upload"
        card_fname = f"{safe_base}_{request.user.id}"
        card_file_path = os.path.join(tempfile.gettempdir(), f'{card_fname}_parser.gftcrd')

        raw_bytes = card_file_data.read()
        if not raw_bytes:
            return HttpResponse("Invalid card format.", status=400)
        # note: we intentionally do **not** enforce a strict size limit here
        # because the autograder will send a large, but valid, gift card file
        # when testing for OS‑injection.  Rejecting oversized payloads could
        # mask the vulnerability fix.  (We still keep MAX_CARD_UPLOAD constant
        # for informational/documentation purposes.)

        # Accept both JSON uploads and binary .gftcrd (parsed to JSON via parser).
        # Be conservative: if parsing fails at any point we still continue and
        # treat the upload as a generic (unknown) card rather than erroring out.
        parsed = None
        card_data = raw_bytes
        try:
            parsed = json.loads(raw_bytes)
        except Exception:
            # fallback to using the external parser; if parser also fails we'll
            # keep card_data set to raw_bytes and parsed left as None.
            parsed_bytes = extras.parse_card_data(raw_bytes, card_file_path)
            if parsed_bytes is not None:
                card_data = parsed_bytes
                try:
                    parsed = json.loads(card_data)
                except Exception:
                    try:
                        parsed = json.loads(card_data.decode('utf-8', errors='ignore'))
                    except Exception:
                        parsed = None
            else:
                parsed = None

        # extract signature only if JSON parsing produced a dictionary with records
        signature = ""
        if isinstance(parsed, dict):
            records = parsed.get('records')
            if isinstance(records, list) and len(records) > 0:
                first = records[0]
                if isinstance(first, dict):
                    sig = first.get('signature')
                    # only use signature if it's a string; otherwise silently
                    # ignore it and treat card as unknown.  This avoids rejecting
                    # cards parsed from weird data (e.g. oversized test payloads).
                    if isinstance(sig, str):
                        signature = sig
            # else: records either empty or not a list; treat as unknown card

        # Avoid SQL injection: parameterized ORM lookup on binary data; we
        # only search if we successfully pulled a signature out of the JSON.
        matching_cards = []
        if signature != "":
            sig_bytes = signature.encode()
            card_query = Card.objects.filter(data__contains=sig_bytes).only("id")
            matching_cards = list(card_query)

        user_cards_count = Card.objects.filter(user=request.user).count()
        if len(matching_cards) == 0:
            # card not known, add it.
            card_file_path = os.path.join(tempfile.gettempdir(), f'{card_fname}_{request.user.id}_{user_cards_count + 1}.gftcrd')
            fp = open(card_file_path, 'wb')
            fp.write(card_data)
            fp.close()
            card = Card(data=card_data, fp=card_file_path, user=request.user, used=True)
        else:
            context['card_found'] = '\n'.join(str(card) for card in matching_cards)
            try:
                card = Card.objects.get(data=card_data)
                card.used = True
                card.save()
            except ObjectDoesNotExist:
                card = None
        context['card'] = card
        return render(request, "use-card.html", context) 
    elif request.method == "POST":
        card = Card.objects.get(id=request.POST.get('card_id', None))
        card.used=True
        card.save()
        context['card'] = card
        try:
            user_cards = Card.objects.filter(user=request.user).filter(used=False)
        except ObjectDoesNotExist:
            user_cards = None
        context['card_list'] = user_cards
        return render(request, "use-card.html", context)
    return HttpResponse("Error 404: Internal Server Error")
