import json
import subprocess
import tempfile
from binascii import hexlify
from hashlib import sha256
from django.conf import settings
from os import urandom
import sys, os

SEED = settings.RANDOM_SEED

LEGACY_ROOT = os.path.dirname(os.path.abspath(__file__))

if sys.platform == 'win32':
    CARD_PARSER = os.path.join(LEGACY_ROOT, '..', 'bins', 'giftcardreader_win.exe')
elif sys.platform == 'linux':
    CARD_PARSER = os.path.join(LEGACY_ROOT, '..', 'bins', 'giftcardreader_linux')
elif sys.platform == 'darwin':
    CARD_PARSER = os.path.join(LEGACY_ROOT, '..', 'bins', 'giftcardreader_mac')
else:
    raise Exception("Unsupported platform: {}".format(sys.platform))

# KG: Something seems fishy here. Why are we seeding here?
def generate_salt(length, debug=True):
    import random
    random.seed(SEED)
    return hexlify(random.randint(0, 2**length-1).to_bytes(length, byteorder='big'))

def hash_pword(salt, pword):
    assert(salt is not None and pword is not None)
    hasher = sha256()
    hasher.update(salt)
    hasher.update(pword.encode('utf-8'))
    return hasher.hexdigest()

def parse_salt_and_password(user):
    return user.password.split('$')

def check_password(user, password): 
    salt, password_record = parse_salt_and_password(user)
    verify = hash_pword(salt.encode('utf-8'), password)
    if verify == password_record:
        return True
    return False

def get_fake_signature(card_file_data):
    return urandom(16).hex()

def write_card_data(card_file_path, product, price, customer):
    data_dict = {}
    data_dict['merchant_id'] = product.product_name
    data_dict['customer_id'] = customer.username
    data_dict['total_value'] = price
    record = {'record_type':'amount_change', "amount_added":2000,}
    # TODO: replace this with a real signature
    record['signature'] = get_fake_signature(json.dumps(record))
    data_dict['records'] = [record,]
    with open(card_file_path, 'w') as card_file:
        card_file.write(json.dumps(data_dict))

def _sanitize_json_bytes(raw_bytes):
    """Best-effort escaping of non-UTF8/control chars from parser output."""
    text = raw_bytes.decode('latin-1', errors='ignore')
    sanitized = []
    in_str = False
    escape = False
    for ch in text:
        if not in_str:
            sanitized.append(ch)
            if ch == '"':
                in_str = True
                escape = False
            continue

        if escape:
            sanitized.append(ch)
            escape = False
            continue

        if ch == '\\':
            sanitized.append('\\\\')
            escape = True
            continue
        if ch == '"':
            sanitized.append(ch)
            in_str = False
            continue
        if ch == '\n':
            sanitized.append('\\n')
            continue
        if ch == '\r':
            sanitized.append('\\r')
            continue
        if ch == '\t':
            sanitized.append('\\t')
            continue

        code = ord(ch)
        if code < 0x20 or code > 0x7E:
            sanitized.append('\\\\u%04x' % code)
        else:
            sanitized.append(ch)
    return ''.join(sanitized)

def parse_card_data(card_file_data, card_path_name):
    """
    Safely parse uploaded card data. Accepts JSON directly; otherwise uses the
    platform parser without shell invocation and sanitizes output to ensure it
    is valid JSON. Returns bytes on success, or None on failure.
    """
    try:
        json.loads(card_file_data)
        return card_file_data
    except (json.JSONDecodeError, UnicodeDecodeError, TypeError):
        pass

    # Persist the upload to a temp file for the native parser.
    with tempfile.NamedTemporaryFile(delete=False) as in_tmp:
        in_tmp.write(card_file_data)
        in_path = in_tmp.name
    out_tmp = tempfile.NamedTemporaryFile(delete=False)
    out_tmp.close()

    try:
        # Run the parser without a shell to avoid command injection.
        result = subprocess.run(
            [CARD_PARSER, "2", in_path],
            stdout=open(out_tmp.name, "wb"),
            stderr=subprocess.DEVNULL,
            check=False,
        )
        if result.returncode != 0:
            return None

        with open(out_tmp.name, "rb") as tmp_file:
            parsed = tmp_file.read()

        # First attempt: raw parser output should already be JSON.
        try:
            json.loads(parsed)
            return parsed
        except Exception:
            sanitized = _sanitize_json_bytes(parsed)
            try:
                json.loads(sanitized)
                return sanitized.encode('utf-8')
            except Exception:
                return None
    except Exception:
        return None
    finally:
        for path in (in_path, out_tmp.name):
            try:
                os.unlink(path)
            except OSError:
                pass
