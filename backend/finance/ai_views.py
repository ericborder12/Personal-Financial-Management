import logging

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.throttling import ScopedRateThrottle
from rest_framework import status

from .ai_service import (
    AIConfigurationError,
    AIUpstreamError,
    AIValidationError,
    call_cloudflare_ai,
)

logger = logging.getLogger(__name__)


class AIQAView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ai_qa"

    def post(self, request):
        messages = request.data.get("messages")
        if not messages or not isinstance(messages, list):
            return Response(
                {"detail": "Vui lòng cung cấp danh sách tin nhắn ('messages')."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            reply = call_cloudflare_ai(messages, request.user)
            return Response({"reply": reply, "status": "success"})
        except AIValidationError as e:
            return Response(
                {"detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except AIConfigurationError as e:
            return Response(
                {"detail": str(e), "configured": False},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        except AIUpstreamError as e:
            return Response(
                {"detail": str(e), "upstream_error": True},
                status=status.HTTP_502_BAD_GATEWAY,
            )
        except Exception:
            logger.exception("Unhandled error in AIQAView")
            return Response(
                {"detail": "Đã xảy ra lỗi hệ thống khi xử lý yêu cầu AI."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
