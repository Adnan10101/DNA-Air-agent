from concurrent import futures
import grpc
import agent_pb2_grpc
import agent_pb2
import secrets
from nacl.public import PublicKey, SealedBox
import subprocess
import string


def gen_password(pass_len: int = 24):
    alpha = string.ascii_letters + string.digits
    return "".join(secrets.choice(alpha) for _ in range(pass_len))

def set_rustdesk_password(password: str):
    subprocess.run(
        ["/usr/bin/rustdesk", "--password", password],
        check=True,
        timeout=10,
    )

class AgentService(agent_pb2_grpc.AgentServicer):
    def StartSession(self, request, context):
        if len(request.client_pubkey) != 32:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, "client_pubkey must be 32 bytes")

        password = gen_password()
        sealed = SealedBox(PublicKey(request.client_pubkey)).encrypt(password.encode())
        
        try:
            set_rustdesk_password(password) 
        except Exception as e:
            print("Error: ", e)
            context.abort(grpc.StatusCode.INTERNAL, "could not set password")
        
        
        return agent_pb2.StartSessionReply(sealed_pass = sealed)

    def EndSession(self, request, context):
        return agent_pb2.EndSessionReply("Session ended: ",request.message)