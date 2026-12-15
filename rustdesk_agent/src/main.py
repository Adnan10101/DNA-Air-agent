from concurrent import futures
import subprocess
import grpc
import agent_pb2_grpc
import agent_pb2
import secrets
from nacl.public import PublicKey, SealedBox
from agent import AgentService
import hmac
import os


# hardcoded, will change
agent_ip = "127.0.0.1"
port = "9001"

def serve():
    server = grpc.server(
        futures.ThreadPoolExecutor(max_workers=3),
        #interceptors = [AuthInterceptor()],
    )
    agent_pb2_grpc.add_AgentServicer_to_server(AgentService(), server)
    server.add_insecure_port(f"{agent_ip}:{port}")
    server.start()
    print(f"Listening on {agent_ip}:{port}")
    server.wait_for_termination()

if __name__ == "__main__":
    serve()