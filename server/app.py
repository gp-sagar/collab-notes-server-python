# server/app.py
import time, grpc, sys, os
from concurrent import futures
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "proto"))

import collab_pb2
import collab_pb2_grpc



class PingService(collab_pb2_grpc.PingServiceServicer):
    def Ping(self, request, context):
        print(f"Request Comming for Ping")
        # Unary: reply once
        now_ms = int(time.time() * 1000)
        reply = collab_pb2.PingReply(
            msg=f"pong: {request.msg}",
            timestamp_ms=now_ms
        )
        return reply

    def Ticker(self, request, context):
        print(f"Request Comming for Ticket")
        # Server-streaming: send N ticks
        count = request.count if request.count and request.count > 0 else 3
        interval_ms = request.interval_ms if request.interval_ms and request.interval_ms > 0 else 500
        tag = request.tag or "tick"

        for i in range(count):
            now_ms = int(time.time() * 1000)
            yield collab_pb2.PingReply(
                msg=f"{tag} #{i+1}",
                timestamp_ms=now_ms
            )
            time.sleep(interval_ms / 1000.0)


def serve(host="0.0.0.0", port=50051):
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=2))
    collab_pb2_grpc.add_PingServiceServicer_to_server(PingService(), server)
    server.add_insecure_port(f"{host}:{port}")
    print(f"[server] listening on {host}:{port}")
    server.start()
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        print("\n[server] shutting down...")
        server.stop(grace=None)


if __name__ == "__main__":
    serve()
