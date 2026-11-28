import os
import sys
import uuid
from concurrent import futures

import grpc

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "generated"))

import user_pb2
import user_pb2_grpc


users = {}


class UserService(user_pb2_grpc.UserServiceServicer):
    def GetUser(self, request, context):
        user = users.get(request.id)

        if user is None:
            context.abort(grpc.StatusCode.NOT_FOUND), f"User not found: {request.id}"

        return user_pb2.User(
            id=user["id"],
            name=user["name"],
            email=user["email"],
        )

    def CreateUser(self, request, context):
        if not request.name or not request.email:
            context.abort(
                grpc.StatusCode.INVALID_ARGUMENT, "Name and email are required"
            )

        user_id = str(uuid.uuid4())

        user = {
            "id": user_id,
            "name": request.name,
            "email": request.email,
        }

        users[user_id] = user

        return user_pb2.User(
            id=user["id"],
            name=user["name"],
            email=user["email"],
        )


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))

    user_pb2_grpc.add_UserServiceServicer_to_server(UserService(), server)

    server.add_insecure_port("[::]:50052")

    server.start()

    print("gRPC server listening on port 50052")

    server.wait_for_termination()

if __name__ == "__main__":
    serve()
