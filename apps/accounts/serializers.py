from rest_framework import serializers

class OTPRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()

class OTPVerifySerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField(min_length=6, max_length=6)


class OTPRequestResponseSerializer(serializers.Serializer):
    expires_in = serializers.IntegerField()
    # A link pointing to the verification endpoint (localhost for local dev)
    verification_url = serializers.URLField()


class OTPVerifyResponseSerializer(serializers.Serializer):
    access = serializers.CharField()
    refresh = serializers.CharField()