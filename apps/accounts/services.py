import random
import redis 
import time
from django.conf import settings

redis_client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)

OTP_TTL = 300

def generate_otp():
    return f"{random.randint(100000, 999999)}"

def otp_key(email):
    return f"otp:{email}"

def email_rate_key(email):
    return f"otp:rate:email:{email}"

email_key_rate = email_rate_key

def ip_rate_key(ip):
    return f"otp:rate:ip:{ip}"

def failed_key(email):
    return f"otp:failed:{email}"

def incr_with_ttl(key, ttl):
    pipe = redis_client.pipeline()
    pipe.incr(key, 1)
    pipe.expire(key, ttl)
    count, _ = pipe.execute()
    return count

def get_ttl(key):
    return redis_client.ttl(key)