import os
import sys

import grpc

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "generated"))

import user_pb2
import user_pb2_grpc


def main():
    with grpc.insecure_channel("localhost:50052") as channel:
        client = user_pb2_grpc.UserServiceStub(channel)

        user = client.CreateUser(
            user_pb2.CreateUserRequest(name="John Doe", email="john@exa.com")
        )

        print("Created user: ", user)

        fetched_user = client.GetUser(user_pb2.GetUserRequest(id=user.id))

        print("Fetched user: ", fetched_user)


if __name__ == "__main__":
    main()
