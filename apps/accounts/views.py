from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken

from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample

from .serializers import *
from .services import *
from .tasks import send_otp_email, write_audit_log

class OTPRequestView(APIView):
    @extend_schema(
        request=OTPRequestSerializer,
        responses={
            202: OpenApiResponse(response=OTPRequestResponseSerializer),
        },
        examples=[
            OpenApiExample(
                "OTP requested",
                value={"expires_in": OTP_TTL},
                response_only=True,
                status_codes=["202"],
            )
        ],
    )
    def post(self, request):
        serializer = OTPRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        ip = request.META.get("REMOTE_ADDR")

        if incr_with_ttl(email_rate_key(email), 600) > 3:
            return Response(
                {"message": "Too many OTP requests for email"},
                status=429,
            )

        if incr_with_ttl(ip_rate_key(ip), 3600) > 10:
            return Response(
                {"message": "Too many OTP requests from IP"},
                status=429,
            )

        otp = generate_otp()
        redis_client.setex(otp_key(email), OTP_TTL, otp)

        send_otp_email.delay(email, otp)
        write_audit_log.delay("OTP_REQUESTED", email, ip)

        return Response(
            {
                "message": "OTP sent successfully",
                "expires_in": OTP_TTL,
            },
            status=status.HTTP_202_ACCEPTED,
        )


class OTPVerifyView(APIView):
    @extend_schema(
        request=OTPVerifySerializer,
        responses={200: OpenApiResponse(response=OTPVerifyResponseSerializer)},
    )
    def post(self, request):
        serializer = OTPVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        otp = serializer.validated_data["otp"]
        ip = request.META.get("REMOTE_ADDR")

        if redis_client.exists(failed_key(email)):
            if redis_client.get(failed_key(email)) and int(redis_client.get(failed_key(email))) >= 5:
                return Response(
                    {"message": "Account locked", "unlock_time": get_ttl(failed_key(email))},
                    status=423,
                )

        stored = redis_client.get(otp_key(email))
        if stored != otp:
            incr_with_ttl(failed_key(email), 900)
            write_audit_log.delay("OTP_FAILED", email, ip)
            return Response({"message": "Invalid OTP"}, status=400)

        redis_client.delete(otp_key(email))
        redis_client.delete(failed_key(email))

        user, _ = User.objects.get_or_create(username=email, email=email)

        refresh = RefreshToken.for_user(user)

        write_audit_log.delay("OTP_VERIFIED", email, ip)

        return Response(
            {
                "message": "OTP verified successfully",
                "access": str(refresh.access_token),
                "refresh": str(refresh),
            }
        )
