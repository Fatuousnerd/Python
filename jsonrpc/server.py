import json
import sys
import uuid

users = {}


def send(message: dict):
    """Write one JSON-RPC response to stdout"""
    sys.stdout.write(json.dumps(message) + "\n")
    sys.stdout.flush()


def dispatch(method: str, params: dict):
    match method:
        case "user.get":
            user_id = params.get("id")

            if not user_id:
                raise ValueError("Missing user id")

            user = users.get(user_id)

            if user is None:
                raise LookupError(f"User not found: {user_id}")

            return user

        case "user.create":
            name = params.get("name")
            email = params.get("email")

            if not name or not email:
                raise ValueError("Name and eail are required")

            user_id = str(uuid.uuid4())

            user = {"id": user_id, "name": name, "email": email}

            users[user_id] = user

            return user

        case "system.health":
            return {"status": "healthy"}
        case _:
            raise NotImplementedError(f"Unknown method: {method}")


def handle_req(req: dict):
    req_id = req.get("id")

    if req.get("jsonrpc") != "2.0":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32600, "message": "Invalide Req"},
        }
    method = req.get("method")

    if not isinstance(method, str):
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32600, "message": "Invalid Req"},
        }

    params = req.get("params") or {}

    if not isinstance(params, dict):
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32602, "message": "Invalid Params"},
        }

    try:
        result = dispatch(method, params)

        if "id" not in req:
            return None
        return {"jsonrpc": "2.0", "id": req_id, "result": result}
    except Exception as error:
        if isinstance(error, NotImplementedError):
            code = -32601
        elif isinstance(error, (ValueError, LookupError)):
            code = -32000
        else:
            code = -32603
        message = str(error)

    if "id" not in req:
        return None

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": code, "message": message},
    }


def main():
    print("Python JSON-RPC runtime started", file=sys.stderr)

    for line in sys.stdin:
        try:
            request = json.loads(line)
            response = handle_req(request)

            if response is not None:
                send(response)
        except json.JSONDecodeError:
            send(
                {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": "Parse error"},
                }
            )


if __name__ == "__main__":
    main()
