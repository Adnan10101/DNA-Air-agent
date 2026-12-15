from concurrent import futures

import grpc
import agent_pb2_grpc
import agent_pb2
import secrets
from nacl.public import PublicKey, SealedBox

import hmac
import os

API_TOKEN = os.environ.get("GRPC_TOKEN","")

class AuthInterceptor(grpc.ServerInterceptor):
    def intercept_service(self, continuation, handler_call_details):
        handler = continuation(handler_call_details)
        if handler is None or handler.unary_unary is None:
            return handler
        inner = handler.unary_unary

        def checked(request, context):
            meta = dict(context.invocation_metadata())
            token = meta.get("authorization", "")
            if not API_TOKEN or not hmac.compare_digest(token, f"Bearer {API_TOKEN}"):
                context.abort(grpc.StatusCode.UNAUTHENTICATED, "bad or missing token")
            return inner(request, context)

        return grpc.unary_unary_rpc_method_handler(
            checked,
            request_deserializer=handler.request_deserializer,
            response_serializer=handler.response_serializer,
        )